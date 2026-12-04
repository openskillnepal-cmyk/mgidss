import hashlib
import re
from datetime import date, datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    AIExecutionLog,
    AuditLog,
    DataSource,
    EvidenceGeography,
    EvidenceRecord,
    GeographicEntity,
    ImportedDocument,
    ProjectSource,
    ResearchProject,
    ResearchProjectGeography,
    ResearchQuestion,
    ResearchRun,
    ResearchRunError,
    ResearchRunSource,
    ResearchTopic,
    User,
)
from app.research.ai_provider import get_ai_provider
from app.research.search_provider import (
    BaseSearchProvider,
    PublicWebSearchProvider,
    RSSFeedSearchProvider,
    SearchLead,
    fetch_url_text,
)


def _content_hash(text: str) -> str:
    return hashlib.sha256(" ".join(text.strip().lower().split()).encode("utf-8")).hexdigest()


def _assess_confidence(
    source_type: str,
    in_window: bool,
    geo_match: bool,
    has_pub_date: bool,
    corroborated: bool,
) -> tuple[str, str]:
    """Explainable deterministic confidence rubric (never arbitrary AI percentages)."""
    reasons: list[str] = []
    score = 0

    if source_type in ("official_government", "municipal_record", "statistics"):
        score += 2
        reasons.append("official/institutional source")
    elif source_type in ("academic", "institutional_database"):
        score += 2
        reasons.append("academic/institutional source")
    else:
        score += 1
        reasons.append(f"{source_type} source")

    if in_window:
        score += 2
        reasons.append("within 12-month preferred period")
    elif has_pub_date:
        reasons.append("older than 12-month preferred period (historical)")
    else:
        reasons.append("missing publication date")

    if geo_match:
        score += 1
        reasons.append("matches project geography")
    else:
        reasons.append("geographic mismatch")

    if corroborated:
        score += 1
        reasons.append("corroborated")

    if not has_pub_date and not geo_match:
        return "Insufficient evidence", "; ".join(reasons)
    if score >= 5:
        return "High", "; ".join(reasons)
    if score >= 3:
        return "Moderate", "; ".join(reasons)
    return "Low", "; ".join(reasons)


def _extract_numeric_tokens(text: str) -> set[str]:
    return set(re.findall(r"\b\d+(?:\.\d+)?%?", text))


def execute_research_run(
    db: Session,
    project_id: UUID,
    user: User,
    enable_web_search: bool = False,
    rss_feed_urls: list[str] | None = None,
    max_results_per_query: int = 5,
    providers_override: list[BaseSearchProvider] | None = None,
    fetch_urls: bool = False,
) -> ResearchRun:
    """Execute the 17-step Current-Data Research Agent workflow synchronously/deterministically."""
    project = db.scalar(select(ResearchProject).where(ResearchProject.id == project_id))
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    now = datetime.now(timezone.utc)
    exec_date = now.date()
    pref_start = project.evidence_period_start
    pref_end = project.evidence_period_end

    # 1. Read project geographies, questions, topics
    geo_rows = list(
        db.execute(
            select(GeographicEntity)
            .join(
                ResearchProjectGeography,
                ResearchProjectGeography.geographic_entity_id == GeographicEntity.id,
            )
            .where(ResearchProjectGeography.project_id == project.id)
        )
        .scalars()
        .all()
    )
    geo_names = [g.name for g in geo_rows]
    geo_ids = [g.id for g in geo_rows]

    questions = list(
        db.scalars(
            select(ResearchQuestion).where(ResearchQuestion.project_id == project.id)
        ).all()
    )
    topics = list(
        db.scalars(select(ResearchTopic).where(ResearchTopic.project_id == project.id)).all()
    )

    # 2-3. Build search plan
    queries: list[str] = []
    geo_prefix = " ".join(geo_names[:2]) if geo_names else ""
    for q in questions:
        queries.append(f"{geo_prefix} {q.question_text}".strip())
    for t in topics:
        queries.append(f"{geo_prefix} {t.name}".strip())
    if not queries:
        queries.append(f"{geo_prefix} {project.title}".strip())

    search_plan = {
        "project_title": project.title,
        "geographies": geo_names,
        "preferred_period_start": pref_start.isoformat(),
        "preferred_period_end": pref_end.isoformat(),
        "queries": queries[:10],
    }

    run = ResearchRun(
        project_id=project.id,
        status="Running",
        execution_date=exec_date,
        preferred_period_start=pref_start,
        preferred_period_end=pref_end,
        search_plan_json=search_plan,
        progress_stage="Searching",
        progress_percent=25,
        initiated_by=user.id,
        started_at=now,
    )
    db.add(run)
    db.flush()

    limitations: list[str] = []
    if not geo_names:
        limitations.append("No geographic area linked to project; geographic relevance cannot be verified.")

    leads: list[SearchLead] = []

    # 4. Collect from already-registered project sources & uploaded documents
    project_sources = list(
        db.scalars(
            select(DataSource)
            .join(ProjectSource, ProjectSource.source_id == DataSource.id)
            .where(ProjectSource.project_id == project.id)
        ).all()
    )
    for src in project_sources:
        leads.append(
            SearchLead(
                title=src.name,
                url=src.source_url,
                snippet=src.description or src.document_reference or src.name,
                publisher=src.publisher,
                source_type=src.source_type,
                publication_date=src.publication_date,
                data_period_start=src.data_period_start,
                data_period_end=src.data_period_end,
                provider_name="registered_sources",
                metadata={"existing_source_id": str(src.id)},
            )
        )

    project_docs = list(
        db.scalars(
            select(ImportedDocument).where(
                ImportedDocument.project_id == project.id,
                ImportedDocument.status == "Processed",
            )
        ).all()
    )
    for doc in project_docs:
        if doc.extracted_text:
            leads.append(
                SearchLead(
                    title=doc.filename,
                    url=None,
                    snippet=doc.extracted_text[:1200],
                    source_type="municipal_record",
                    publication_date=doc.created_at.date(),
                    provider_name="imported_documents",
                    raw_content=doc.extracted_text,
                    metadata={"document_id": str(doc.id)},
                )
            )

    # 5. Query external/configured search providers
    providers: list[BaseSearchProvider] = []
    if providers_override is not None:
        providers = providers_override
    else:
        if rss_feed_urls:
            providers.append(RSSFeedSearchProvider(feed_urls=rss_feed_urls))
        if enable_web_search:
            providers.append(PublicWebSearchProvider())

    for provider in providers:
        for query in search_plan["queries"][:5]:
            outcome = provider.search(query, max_results=max_results_per_query)
            leads.extend(outcome.leads)
            for err_msg in outcome.errors:
                db.add(
                    ResearchRunError(
                        run_id=run.id,
                        stage="search",
                        provider_name=provider.provider_name,
                        error_message=err_msg,
                    )
                )
                limitations.append(err_msg)

    # 6. Process leads: date filtering, geo relevance, deduplication, extraction
    run.progress_stage = "Extracting"
    run.progress_percent = 60

    seen_urls: set[str] = set()
    seen_hashes: set[str] = {
        h
        for h in db.scalars(
            select(EvidenceRecord.content_hash).where(
                EvidenceRecord.project_id == project.id,
                EvidenceRecord.content_hash.is_not(None),
            )
        ).all()
        if h
    }

    discovered = 0
    in_window_count = 0
    outdated_count = 0
    extracted_count = 0
    extracted_numeric_samples: list[tuple[str, set[str]]] = []

    for lead in leads:
        discovered += 1
        text_body = lead.raw_content or lead.snippet or lead.title
        pub_date = lead.publication_date

        if fetch_urls and lead.url and not lead.raw_content:
            fetched_text, meta_date, fetch_err = fetch_url_text(lead.url)
            if fetch_err:
                db.add(
                    ResearchRunError(
                        run_id=run.id,
                        stage="retrieval",
                        provider_name=lead.provider_name,
                        target_url=lead.url,
                        error_message=fetch_err,
                    )
                )
                limitations.append(fetch_err)
                db.add(
                    ResearchRunSource(
                        run_id=run.id,
                        title=lead.title[:300],
                        url=lead.url,
                        provider_name=lead.provider_name,
                        source_type=lead.source_type,
                        publication_date=pub_date,
                        retrieval_status="Failed",
                        notes=fetch_err,
                    )
                )
                continue
            if fetched_text:
                text_body = fetched_text
            if not pub_date and meta_date:
                pub_date = meta_date

        # 12-month window check
        effective_date = lead.data_period_end or pub_date
        in_window = bool(effective_date and pref_start <= effective_date <= pref_end)
        is_outdated = bool(effective_date and effective_date < pref_start)
        if in_window:
            in_window_count += 1
        elif is_outdated:
            outdated_count += 1

        # Geographic relevance check
        haystack = f"{lead.title} {text_body}".lower()
        geo_match = True
        if geo_names:
            geo_match = any(name.lower() in haystack for name in geo_names)

        # Deduplication
        c_hash = _content_hash(text_body[:1500])
        is_dup = (bool(lead.url) and lead.url in seen_urls) or (c_hash in seen_hashes)
        if lead.url:
            seen_urls.add(lead.url)

        # Ensure DataSource record exists for external leads
        source_id: UUID | None = None
        if lead.metadata.get("existing_source_id"):
            source_id = UUID(lead.metadata["existing_source_id"])
        elif not is_dup:
            new_src = DataSource(
                name=lead.title[:300],
                publisher=lead.publisher,
                source_type=lead.source_type,
                source_url=lead.url,
                publication_date=pub_date,
                data_period_start=lead.data_period_start,
                data_period_end=lead.data_period_end,
                access_date=exec_date,
                collection_date=exec_date,
                permission_status="Pending Review",
                permits_redistribution=False,
                verification_status="Unverified" if pub_date else "Incomplete Metadata",
                created_by=user.id,
            )
            db.add(new_src)
            db.flush()
            db.add(ProjectSource(project_id=project.id, source_id=new_src.id))
            source_id = new_src.id

        db.add(
            ResearchRunSource(
                run_id=run.id,
                source_id=source_id,
                title=lead.title[:300],
                url=lead.url,
                provider_name=lead.provider_name,
                source_type=lead.source_type,
                publication_date=pub_date,
                data_period_start=lead.data_period_start,
                data_period_end=lead.data_period_end,
                in_preferred_window=in_window,
                is_historical_or_outdated=is_outdated,
                is_duplicate=is_dup,
                geographic_match=geo_match,
                retrieval_status="Skipped" if is_dup else "Retrieved",
                notes="Duplicate lead skipped" if is_dup else None,
            )
        )

        if is_dup or not text_body.strip():
            continue

        seen_hashes.add(c_hash)
        conf_level, conf_reason = _assess_confidence(
            source_type=lead.source_type,
            in_window=in_window,
            geo_match=geo_match,
            has_pub_date=pub_date is not None,
            corroborated=False,
        )

        ev_type = "Historical evidence" if is_outdated else (
            "Officially reported statistic"
            if lead.source_type in ("official_government", "municipal_record", "statistics")
            else "Media report"
        )
        ev_notes: list[str] = []
        if is_outdated:
            ev_notes.append(f"Historical/outdated source (prior to {pref_start.isoformat()}).")
        if not pub_date:
            ev_notes.append("Source publication date missing.")
        if not geo_match:
            ev_notes.append("Potential geographic mismatch with project scope.")

        nums = _extract_numeric_tokens(text_body[:500])
        if nums:
            for prev_title, prev_nums in extracted_numeric_samples:
                if prev_nums and nums != prev_nums:
                    conflict_note = (
                        f"Potential conflicting figures between '{lead.title}' and '{prev_title}'."
                    )
                    if conflict_note not in limitations:
                        limitations.append(conflict_note)
                    ev_notes.append(conflict_note)
                    break
            extracted_numeric_samples.append((lead.title, nums))

        doc_id = UUID(lead.metadata["document_id"]) if lead.metadata.get("document_id") else None
        ev = EvidenceRecord(
            project_id=project.id,
            source_id=source_id,
            document_id=doc_id,
            title=lead.title[:300],
            evidence_type=ev_type,
            extracted_content=text_body[:3000],
            supporting_reference=lead.url or lead.title,
            publication_date=pub_date,
            data_period_start=lead.data_period_start,
            data_period_end=lead.data_period_end,
            collection_method=f"Research Agent ({lead.provider_name})",
            verification_status="Unverified",
            review_status="Pending",
            confidence_level=conf_level,
            confidence_justification=conf_reason,
            limitations_notes="; ".join(ev_notes) if ev_notes else None,
            content_hash=c_hash,
            created_by=user.id,
        )
        db.add(ev)
        db.flush()
        if geo_match:
            for gid in geo_ids:
                db.add(EvidenceGeography(evidence_id=ev.id, geographic_entity_id=gid))
        extracted_count += 1

    # 7. Log AI provider check / fallback execution
    ai_provider = get_ai_provider()
    ai_resp = ai_provider.generate(
        f"Summarize research coverage for {project.title} ({discovered} sources, {extracted_count} evidence)."
    )
    db.add(
        AIExecutionLog(
            run_id=run.id,
            project_id=project.id,
            provider_name=ai_resp.provider,
            model_name=ai_resp.model_name,
            prompt_version="m4-v1",
            task_type="research_run_summary",
            input_references={"queries": search_plan["queries"]},
            output_references={"evidence_extracted_count": extracted_count},
            status="Fallback" if ai_resp.used_fallback else "Succeeded",
            error_message=ai_resp.error,
        )
    )

    if discovered == 0:
        limitations.append("No accessible sources were discovered for the configured queries.")
    if in_window_count == 0 and discovered > 0:
        limitations.append(
            f"No sources fell within the 12-month preferred period ({pref_start.isoformat()} to {pref_end.isoformat()})."
        )
    if outdated_count > 0:
        limitations.append(f"{outdated_count} source(s) were outside the 12-month window and labelled historical.")

    run.status = "Completed"
    run.progress_stage = "Completed"
    run.progress_percent = 100
    run.sources_discovered_count = discovered
    run.sources_in_window_count = in_window_count
    run.sources_outdated_count = outdated_count
    run.evidence_extracted_count = extracted_count
    run.limitations_json = limitations
    run.completed_at = datetime.now(timezone.utc)

    db.add(
        AuditLog(
            user_id=user.id,
            action="research_run.completed",
            resource_type="research_run",
            resource_id=str(run.id),
            details={
                "project_id": str(project.id),
                "sources_discovered": discovered,
                "evidence_extracted": extracted_count,
            },
        )
    )
    db.commit()
    db.refresh(run)
    return run
