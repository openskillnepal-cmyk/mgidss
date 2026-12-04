"use client";

import React, { useState } from "react";
import { AlertTriangle, CheckCircle2, Play, XCircle } from "lucide-react";
import { api } from "@/lib/api";
import type {
  AIProviderStatus,
  EvidenceRecord,
  ResearchProjectSummary,
  ResearchRun,
  ResearchRunError,
  ResearchRunSource,
} from "@/types/api";

interface ResearchAgentViewProps {
  projects: ResearchProjectSummary[];
  runs: ResearchRun[];
  evidence: EvidenceRecord[];
  aiStatus: AIProviderStatus | null;
  onRefresh: () => Promise<void>;
}

export function ResearchAgentView({
  projects,
  runs,
  evidence,
  aiStatus,
  onRefresh,
}: ResearchAgentViewProps) {
  const [selectedProjectId, setSelectedProjectId] = useState(projects[0]?.id || "");
  const [enableWebSearch, setEnableWebSearch] = useState(false);
  const [rssInput, setRssInput] = useState("");
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [inspectedRunId, setInspectedRunId] = useState<string | null>(null);
  const [runSources, setRunSources] = useState<ResearchRunSource[]>([]);
  const [runErrors, setRunErrors] = useState<ResearchRunError[]>([]);

  async function handleStartRun(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedProjectId) return;
    setError(null);
    setRunning(true);
    try {
      const rssList = rssInput
        .split(/[\n,]/)
        .map((s) => s.trim())
        .filter(Boolean);
      const run = await api.startResearchRun({
        project_id: selectedProjectId,
        enable_web_search: enableWebSearch,
        rss_feed_urls: rssList,
      });
      await onRefresh();
      await inspectRun(run.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Research run failed.");
    } finally {
      setRunning(false);
    }
  }

  async function inspectRun(runId: string) {
    setInspectedRunId(runId);
    try {
      const [sources, errs] = await Promise.all([
        api.getResearchRunSources(runId),
        api.getResearchRunErrors(runId),
      ]);
      setRunSources(sources);
      setRunErrors(errs);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load run details.");
    }
  }

  const pendingEvidence = evidence.filter(
    (ev) => !selectedProjectId || ev.project_id === selectedProjectId
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Current-Data Research Agent
          </h1>
          <p className="text-sm text-slate-600">
            Execute 12-month prioritized evidence collection, track source provenance &amp; limitations, and review findings.
          </p>
        </div>
        {aiStatus && (
          <div className="rounded-md border border-slate-200 bg-white px-3 py-1.5 text-xs text-slate-700">
            AI Provider: <strong>{aiStatus.configured_provider}</strong>{" "}
            {aiStatus.ollama_available ? "(Ollama online)" : "(Deterministic fallback active)"}
          </div>
        )}
      </div>

      {error && (
        <div role="alert" className="rounded-md border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-700">
          {error}
        </div>
      )}

      <form onSubmit={handleStartRun} className="space-y-4 rounded-lg border border-slate-200 bg-white p-5">
        <h2 className="text-sm font-semibold text-slate-900">Start Research Run</h2>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label htmlFor="run-project" className="mb-1 block text-xs font-medium text-slate-700">
              Research Project *
            </label>
            <select
              id="run-project"
              required
              value={selectedProjectId}
              onChange={(e) => setSelectedProjectId(e.target.value)}
              className="w-full rounded border border-slate-300 px-3 py-1.5 text-sm"
            >
              <option value="">Select project...</option>
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title} ({p.evidence_period_start} &rarr; {p.evidence_period_end})
                </option>
              ))}
            </select>
          </div>
          <div>
            <label htmlFor="rss-feeds" className="mb-1 block text-xs font-medium text-slate-700">
              Optional Public RSS/Atom Feed URLs (comma-separated)
            </label>
            <input
              id="rss-feeds"
              placeholder="https://example.gov/feed.xml"
              value={rssInput}
              onChange={(e) => setRssInput(e.target.value)}
              className="w-full rounded border border-slate-300 px-3 py-1.5 text-sm"
            />
          </div>
        </div>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-700">
            <input
              type="checkbox"
              checked={enableWebSearch}
              onChange={(e) => setEnableWebSearch(e.target.checked)}
            />
            Enable live public web search discovery (in addition to registered project sources &amp; documents)
          </label>
          <button
            type="submit"
            disabled={running || !selectedProjectId}
            className="inline-flex items-center gap-2 rounded-md bg-blue-900 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-800 disabled:opacity-60"
          >
            <Play className="h-4 w-4" />
            {running ? "Running Research..." : "Start Current-Data Research"}
          </button>
        </div>
      </form>

      <section className="space-y-3">
        <h2 className="text-base font-semibold text-slate-900">Research Execution Runs ({runs.length})</h2>
        {runs.length === 0 ? (
          <div className="rounded-lg border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
            No research runs executed yet.
          </div>
        ) : (
          runs.map((run) => (
            <div key={run.id} className="rounded-lg border border-slate-200 bg-white p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <span className="font-semibold text-slate-900">Run {run.id.slice(0, 8)}</span>
                  <span className="ml-2 rounded bg-blue-50 px-2 py-0.5 text-xs font-medium text-blue-900">
                    {run.status} ({run.progress_percent}%)
                  </span>
                  <div className="mt-1 text-xs text-slate-500">
                    Window: {run.preferred_period_start} &rarr; {run.preferred_period_end} &bull; Discovered:{" "}
                    {run.sources_discovered_count} &bull; In 12-Mo Window: {run.sources_in_window_count} &bull;
                    Outdated: {run.sources_outdated_count} &bull; Evidence Extracted:{" "}
                    {run.evidence_extracted_count}
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => inspectRun(run.id)}
                  className="rounded border border-slate-300 px-3 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  Inspect Sources &amp; Logs
                </button>
              </div>
              {run.limitations_json && run.limitations_json.length > 0 && (
                <div className="mt-3 rounded border border-amber-200 bg-amber-50/70 p-2.5 text-xs text-amber-900">
                  <div className="mb-1 flex items-center gap-1 font-semibold">
                    <AlertTriangle className="h-3.5 w-3.5" /> Reported Research Limitations
                  </div>
                  <ul className="list-disc pl-4 space-y-0.5">
                    {run.limitations_json.map((l, idx) => (
                      <li key={idx}>{l}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ))
        )}
      </section>

      {inspectedRunId && (
        <section className="space-y-3 rounded-lg border border-blue-200 bg-white p-5">
          <h3 className="text-sm font-semibold text-slate-900">
            Run Inspection ({inspectedRunId.slice(0, 8)})
          </h3>
          {runErrors.length > 0 && (
            <div className="rounded border border-red-200 bg-red-50 p-3 text-xs text-red-800">
              <strong>Provider / Retrieval Errors:</strong>
              <ul className="mt-1 list-disc pl-4">
                {runErrors.map((e) => (
                  <li key={e.id}>
                    [{e.stage}] {e.error_message}
                  </li>
                ))}
              </ul>
            </div>
          )}
          <div className="space-y-2">
            {runSources.map((s) => (
              <div key={s.id} className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 py-2 text-xs">
                <div>
                  <span className="font-medium text-slate-900">{s.title}</span>
                  <span className="ml-2 text-slate-500">
                    ({s.provider_name} &bull; {s.publication_date || "No pub date"})
                  </span>
                </div>
                <div className="flex flex-wrap gap-1">
                  {s.in_preferred_window && (
                    <span className="rounded bg-emerald-100 px-1.5 py-0.5 text-emerald-800">
                      12-Mo Window
                    </span>
                  )}
                  {s.is_historical_or_outdated && (
                    <span className="rounded bg-amber-100 px-1.5 py-0.5 text-amber-800">
                      Historical
                    </span>
                  )}
                  {!s.geographic_match && (
                    <span className="rounded bg-red-100 px-1.5 py-0.5 text-red-800">
                      Geo Mismatch
                    </span>
                  )}
                  {s.is_duplicate && (
                    <span className="rounded bg-slate-200 px-1.5 py-0.5 text-slate-700">
                      Duplicate
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      <section className="space-y-3">
        <h2 className="text-base font-semibold text-slate-900">
          Evidence Verification &amp; Approval Queue ({pendingEvidence.length})
        </h2>
        {pendingEvidence.length === 0 ? (
          <div className="rounded-lg border border-dashed border-slate-300 bg-white p-6 text-center text-sm text-slate-500">
            No evidence records for this project yet.
          </div>
        ) : (
          pendingEvidence.map((ev) => (
            <div key={ev.id} className="rounded-lg border border-slate-200 bg-white p-4">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <div className="font-semibold text-slate-900">{ev.title}</div>
                  <div className="mt-0.5 text-xs text-slate-500">
                    {ev.evidence_type} &bull; Confidence: <strong>{ev.confidence_level}</strong>{" "}
                    {ev.confidence_justification ? `(${ev.confidence_justification})` : ""} &bull;
                    Review: <strong>{ev.review_status}</strong> / {ev.verification_status}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={async () => {
                      await api.approveEvidence(ev.id);
                      await onRefresh();
                    }}
                    className="inline-flex items-center gap-1 rounded bg-emerald-700 px-2.5 py-1 text-xs font-medium text-white hover:bg-emerald-600"
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" /> Approve
                  </button>
                  <button
                    type="button"
                    onClick={async () => {
                      await api.rejectEvidence(ev.id);
                      await onRefresh();
                    }}
                    className="inline-flex items-center gap-1 rounded border border-red-200 bg-white px-2.5 py-1 text-xs font-medium text-red-700 hover:bg-red-50"
                  >
                    <XCircle className="h-3.5 w-3.5" /> Reject
                  </button>
                </div>
              </div>
              <p className="mt-2 text-sm text-slate-700">{ev.extracted_content}</p>
              {ev.limitations_notes && (
                <p className="mt-1 text-xs text-amber-700">Limitations: {ev.limitations_notes}</p>
              )}
            </div>
          ))
        )}
      </section>
    </div>
  );
}
