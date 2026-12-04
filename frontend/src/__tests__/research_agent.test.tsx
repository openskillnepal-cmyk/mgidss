import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { ResearchAgentView } from "@/features/research/ResearchAgentView";
import type {
  AIProviderStatus,
  EvidenceRecord,
  ResearchProjectSummary,
  ResearchRun,
} from "@/types/api";

describe("ResearchAgentView", () => {
  it("renders AI status, research run limitations, and evidence approval queue", () => {
    const projects: ResearchProjectSummary[] = [
      {
        id: "p1",
        title: "Tansen Water Study",
        description: null,
        status: "Researching",
        research_date: "2026-12-04",
        evidence_period_start: "2025-12-04",
        evidence_period_end: "2026-12-04",
        is_custom_evidence_period: false,
        research_methodology: null,
        target_audience: null,
        intended_publication_type: null,
        is_comparative: false,
        created_by: null,
        created_at: "2026-12-04T06:00:00Z",
        updated_at: "2026-12-04T06:00:00Z",
      },
    ];
    const runs: ResearchRun[] = [
      {
        id: "run-12345678",
        project_id: "p1",
        status: "Completed",
        execution_date: "2026-12-04",
        preferred_period_start: "2025-12-04",
        preferred_period_end: "2026-12-04",
        search_plan_json: null,
        progress_stage: "Completed",
        progress_percent: 100,
        sources_discovered_count: 3,
        sources_in_window_count: 2,
        sources_outdated_count: 1,
        evidence_extracted_count: 2,
        limitations_json: ["1 source(s) were outside the 12-month window and labelled historical."],
        started_at: null,
        completed_at: null,
        created_at: "2026-12-04T06:00:00Z",
        updated_at: "2026-12-04T06:00:00Z",
      },
    ];
    const evidence: EvidenceRecord[] = [
      {
        id: "ev-1",
        project_id: "p1",
        source_id: null,
        document_id: null,
        dataset_id: null,
        title: "Ward 4 Water Coverage",
        description: null,
        evidence_type: "Officially reported statistic",
        extracted_content: "Coverage reached 78%.",
        supporting_reference: null,
        publication_date: "2026-11-01",
        data_period_start: null,
        data_period_end: null,
        collection_method: "Research Agent",
        verification_status: "Unverified",
        review_status: "Pending",
        confidence_level: "High",
        confidence_justification: "official/institutional source; within 12-month preferred period",
        limitations_notes: null,
        content_hash: "h1",
        is_potential_duplicate: false,
        geographic_entity_ids: [],
        created_at: "2026-12-04T06:00:00Z",
        updated_at: "2026-12-04T06:00:00Z",
      },
    ];
    const aiStatus: AIProviderStatus = {
      configured_provider: "none",
      ollama_available: false,
      fallback_active: true,
    };

    render(
      <ResearchAgentView
        projects={projects}
        runs={runs}
        evidence={evidence}
        aiStatus={aiStatus}
        onRefresh={vi.fn(async () => {})}
      />
    );

    expect(screen.getByText("Current-Data Research Agent")).toBeInTheDocument();
    expect(screen.getByText(/Deterministic fallback active/i)).toBeInTheDocument();
    expect(
      screen.getByText("1 source(s) were outside the 12-month window and labelled historical.")
    ).toBeInTheDocument();
    expect(screen.getByText("Ward 4 Water Coverage")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /approve/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /reject/i })).toBeInTheDocument();
  });
});
