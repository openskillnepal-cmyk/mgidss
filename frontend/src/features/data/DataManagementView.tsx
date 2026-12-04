"use client";

import React, { useState } from "react";
import { AlertTriangle, Download, FileText, RefreshCw, Search, Table2, Trash2, Upload } from "lucide-react";
import { api } from "@/lib/api";
import type {
  DataSource,
  DatasetPreview,
  EvidenceRecord,
  GeographicEntity,
  ImportedDataset,
  ImportedDocument,
  ResearchProjectSummary,
} from "@/types/api";

interface DataManagementViewProps {
  projects: ResearchProjectSummary[];
  geographies: GeographicEntity[];
  sources: DataSource[];
  documents: ImportedDocument[];
  datasets: ImportedDataset[];
  evidence: EvidenceRecord[];
  onRefresh: () => Promise<void>;
}

type DataTab = "Data Sources" | "Document Library" | "Datasets" | "Evidence Registry";

export function DataManagementView({
  projects,
  geographies,
  sources,
  documents,
  datasets,
  evidence,
  onRefresh,
}: DataManagementViewProps) {
  const [activeTab, setActiveTab] = useState<DataTab>("Data Sources");
  const [search, setSearch] = useState("");
  const [projectFilter, setProjectFilter] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  // Source form
  const [srcName, setSrcName] = useState("");
  const [srcPublisher, setSrcPublisher] = useState("");
  const [srcType, setSrcType] = useState("official_government");
  const [srcUrl, setSrcUrl] = useState("");
  const [srcPubDate, setSrcPubDate] = useState("");
  const [srcLicense, setSrcLicense] = useState("");
  const [srcRedistribute, setSrcRedistribute] = useState(false);
  const [srcProjectId, setSrcProjectId] = useState("");

  // Document upload form
  const [docFile, setDocFile] = useState<File | null>(null);
  const [docProjectId, setDocProjectId] = useState("");
  const [docSourceId, setDocSourceId] = useState("");

  // Dataset upload & preview
  const [dsFile, setDsFile] = useState<File | null>(null);
  const [dsName, setDsName] = useState("");
  const [dsProjectId, setDsProjectId] = useState("");
  const [dsReqCols, setDsReqCols] = useState("");
  const [dsPreview, setDsPreview] = useState<DatasetPreview | null>(null);

  // Evidence form
  const [evTitle, setEvTitle] = useState("");
  const [evType, setEvType] = useState("Officially reported statistic");
  const [evContent, setEvContent] = useState("");
  const [evProjectId, setEvProjectId] = useState("");
  const [evSourceId, setEvSourceId] = useState("");
  const [evGeoId, setEvGeoId] = useState("");
  const [evRef, setEvRef] = useState("");

  const q = search.trim().toLowerCase();

  const filteredSources = sources.filter(
    (s) =>
      (!q || s.name.toLowerCase().includes(q) || (s.publisher || "").toLowerCase().includes(q)) &&
      (!projectFilter || s.project_ids.includes(projectFilter))
  );
  const filteredDocs = documents.filter(
    (d) =>
      (!q || d.filename.toLowerCase().includes(q)) &&
      (!projectFilter || d.project_id === projectFilter)
  );
  const filteredDatasets = datasets.filter(
    (d) =>
      (!q || d.name.toLowerCase().includes(q)) &&
      (!projectFilter || d.project_id === projectFilter)
  );
  const filteredEvidence = evidence.filter(
    (e) =>
      (!q || e.title.toLowerCase().includes(q) || e.extracted_content.toLowerCase().includes(q)) &&
      (!projectFilter || e.project_id === projectFilter)
  );

  async function handleCreateSource(e: React.FormEvent) {
    e.preventDefault();
    if (!srcName.trim()) return;
    setError(null);
    setBusy(true);
    try {
      await api.createSource({
        name: srcName.trim(),
        publisher: srcPublisher.trim() || null,
        source_type: srcType,
        source_url: srcUrl.trim() || null,
        publication_date: srcPubDate || null,
        license_name: srcLicense.trim() || null,
        permits_redistribution: srcRedistribute,
        project_ids: srcProjectId ? [srcProjectId] : [],
      });
      setSrcName("");
      setSrcPublisher("");
      setSrcUrl("");
      setSrcPubDate("");
      setSrcLicense("");
      await onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to register source.");
    } finally {
      setBusy(false);
    }
  }

  async function handleUploadDocument(e: React.FormEvent) {
    e.preventDefault();
    if (!docFile) return;
    setError(null);
    setBusy(true);
    try {
      const fd = new FormData();
      fd.append("file", docFile);
      if (docProjectId) fd.append("project_id", docProjectId);
      if (docSourceId) fd.append("source_id", docSourceId);
      await api.uploadDocument(fd);
      setDocFile(null);
      await onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Document upload failed.");
    } finally {
      setBusy(false);
    }
  }

  async function handleUploadDataset(e: React.FormEvent) {
    e.preventDefault();
    if (!dsFile) return;
    setError(null);
    setBusy(true);
    try {
      const fd = new FormData();
      fd.append("file", dsFile);
      if (dsName.trim()) fd.append("name", dsName.trim());
      if (dsProjectId) fd.append("project_id", dsProjectId);
      if (dsReqCols.trim()) fd.append("required_columns", dsReqCols.trim());
      await api.uploadDataset(fd);
      setDsFile(null);
      setDsName("");
      setDsReqCols("");
      await onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Dataset upload failed.");
    } finally {
      setBusy(false);
    }
  }

  async function handleCreateEvidence(e: React.FormEvent) {
    e.preventDefault();
    if (!evProjectId || !evTitle.trim() || !evContent.trim()) return;
    setError(null);
    setBusy(true);
    try {
      await api.createEvidence({
        project_id: evProjectId,
        source_id: evSourceId || null,
        title: evTitle.trim(),
        evidence_type: evType,
        extracted_content: evContent.trim(),
        supporting_reference: evRef.trim() || null,
        geographic_entity_ids: evGeoId ? [evGeoId] : [],
      });
      setEvTitle("");
      setEvContent("");
      setEvRef("");
      await onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to record evidence.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">
          Data Management &amp; Evidence Registry
        </h1>
        <p className="text-sm text-slate-600">
          Register verifiable sources, upload &amp; extract documents, validate datasets, and record traceable evidence.
        </p>
      </div>

      <div className="flex flex-wrap items-center gap-3 rounded-lg border border-slate-200 bg-white p-4">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            placeholder="Search sources, documents, datasets, evidence..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-md border border-slate-300 pl-9 pr-3 py-1.5 text-sm"
          />
        </div>
        <select
          aria-label="Filter by project"
          value={projectFilter}
          onChange={(e) => setProjectFilter(e.target.value)}
          className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
        >
          <option value="">All Projects</option>
          {projects.map((p) => (
            <option key={p.id} value={p.id}>
              {p.title}
            </option>
          ))}
        </select>
      </div>

      <div className="flex flex-wrap gap-1 border-b border-slate-200">
        {(["Data Sources", "Document Library", "Datasets", "Evidence Registry"] as DataTab[]).map(
          (tab) => (
            <button
              key={tab}
              type="button"
              onClick={() => setActiveTab(tab)}
              className={`border-b-2 px-4 py-2 text-sm font-medium ${
                activeTab === tab
                  ? "border-blue-900 text-blue-900"
                  : "border-transparent text-slate-600 hover:text-slate-900"
              }`}
            >
              {tab}
            </button>
          )
        )}
      </div>

      {error && (
        <div role="alert" className="rounded-md border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-700">
          {error}
        </div>
      )}

      {activeTab === "Data Sources" && (
        <div className="space-y-6">
          <form onSubmit={handleCreateSource} className="space-y-3 rounded-lg border border-slate-200 bg-white p-5">
            <h2 className="text-sm font-semibold text-slate-900">Register Data Source</h2>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
              <input
                required
                placeholder="Source name *"
                value={srcName}
                onChange={(e) => setSrcName(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              />
              <input
                placeholder="Publisher / Organization"
                value={srcPublisher}
                onChange={(e) => setSrcPublisher(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              />
              <select
                value={srcType}
                onChange={(e) => setSrcType(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              >
                <option value="official_government">Official Government</option>
                <option value="municipal_record">Municipal Record</option>
                <option value="statistics">Statistics Office</option>
                <option value="institutional_database">Institutional Database</option>
                <option value="academic">Academic Source</option>
                <option value="media">Media Source</option>
                <option value="public_dataset">Public Dataset</option>
                <option value="manual">Manually Supplied</option>
              </select>
              <input
                placeholder="Source URL (optional)"
                value={srcUrl}
                onChange={(e) => setSrcUrl(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              />
              <input
                type="date"
                aria-label="Publication date"
                value={srcPubDate}
                onChange={(e) => setSrcPubDate(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              />
              <select
                value={srcProjectId}
                onChange={(e) => setSrcProjectId(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              >
                <option value="">Link to project (optional)</option>
                {projects.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.title}
                  </option>
                ))}
              </select>
            </div>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-4 text-xs text-slate-600">
                <input
                  placeholder="License (e.g., CC-BY-4.0)"
                  value={srcLicense}
                  onChange={(e) => setSrcLicense(e.target.value)}
                  className="rounded border border-slate-300 px-2.5 py-1 text-xs"
                />
                <label className="inline-flex items-center gap-1.5">
                  <input
                    type="checkbox"
                    checked={srcRedistribute}
                    onChange={(e) => setSrcRedistribute(e.target.checked)}
                  />
                  Permits redistribution
                </label>
              </div>
              <button
                type="submit"
                disabled={busy}
                className="rounded bg-blue-900 px-4 py-1.5 text-sm font-medium text-white"
              >
                Register Source
              </button>
            </div>
          </form>

          <div className="space-y-3">
            {filteredSources.length === 0 ? (
              <div className="rounded-lg border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
                No data sources registered yet.
              </div>
            ) : (
              filteredSources.map((s) => (
                <div key={s.id} className="rounded-lg border border-slate-200 bg-white p-4">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <div className="font-semibold text-slate-900">{s.name}</div>
                      <div className="mt-0.5 text-xs text-slate-500">
                        {s.source_type} {s.publisher ? `• ${s.publisher}` : ""}{" "}
                        {s.publication_date ? `• Published: ${s.publication_date}` : ""}
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={async () => {
                        await api.deleteSource(s.id);
                        await onRefresh();
                      }}
                      className="text-xs text-red-600 hover:underline"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                  {s.metadata_warnings.length > 0 && (
                    <div className="mt-2 flex flex-wrap gap-2">
                      {s.metadata_warnings.map((w) => (
                        <span
                          key={w}
                          className="inline-flex items-center gap-1 rounded bg-amber-50 px-2 py-0.5 text-xs text-amber-800"
                        >
                          <AlertTriangle className="h-3 w-3" /> {w}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {activeTab === "Document Library" && (
        <div className="space-y-6">
          <form onSubmit={handleUploadDocument} className="space-y-3 rounded-lg border border-slate-200 bg-white p-5">
            <h2 className="text-sm font-semibold text-slate-900">
              Upload Research Document (PDF, DOCX, TXT, CSV, XLSX, JSON)
            </h2>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
              <input
                type="file"
                required
                accept=".pdf,.docx,.txt,.csv,.xlsx,.json"
                onChange={(e) => setDocFile(e.target.files?.[0] || null)}
                className="rounded border border-slate-300 px-2.5 py-1.5 text-sm"
              />
              <select
                value={docProjectId}
                onChange={(e) => setDocProjectId(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              >
                <option value="">Link to project (optional)</option>
                {projects.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.title}
                  </option>
                ))}
              </select>
              <select
                value={docSourceId}
                onChange={(e) => setDocSourceId(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              >
                <option value="">Link to source (optional)</option>
                {sources.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name}
                  </option>
                ))}
              </select>
            </div>
            <button
              type="submit"
              disabled={busy || !docFile}
              className="inline-flex items-center gap-1.5 rounded bg-blue-900 px-4 py-1.5 text-sm font-medium text-white disabled:opacity-60"
            >
              <Upload className="h-4 w-4" /> Upload &amp; Extract
            </button>
          </form>

          <div className="space-y-3">
            {filteredDocs.length === 0 ? (
              <div className="rounded-lg border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
                No documents uploaded yet.
              </div>
            ) : (
              filteredDocs.map((d) => (
                <div key={d.id} className="rounded-lg border border-slate-200 bg-white p-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <FileText className="h-4 w-4 text-blue-900" />
                      <span className="font-medium text-slate-900">{d.filename}</span>
                      <span className="rounded bg-slate-100 px-2 py-0.5 text-xs">{d.status}</span>
                      {d.is_duplicate && (
                        <span className="rounded bg-amber-100 px-2 py-0.5 text-xs text-amber-800">
                          Duplicate Hash
                        </span>
                      )}
                    </div>
                    <div className="flex items-center gap-2">
                      {d.status === "Failed" && (
                        <button
                          type="button"
                          onClick={async () => {
                            await api.retryImport(d.id);
                            await onRefresh();
                          }}
                          className="inline-flex items-center gap-1 text-xs font-medium text-blue-800 hover:underline"
                        >
                          <RefreshCw className="h-3.5 w-3.5" /> Retry
                        </button>
                      )}
                      <a
                        href={api.importDownloadUrl(d.id)}
                        className="inline-flex items-center gap-1 text-xs font-medium text-slate-700 hover:underline"
                      >
                        <Download className="h-3.5 w-3.5" /> Download
                      </a>
                    </div>
                  </div>
                  {d.error_message && (
                    <p className="mt-2 text-xs text-red-600">{d.error_message}</p>
                  )}
                  {d.extracted_text && (
                    <pre className="mt-2 max-h-24 overflow-y-auto rounded bg-slate-50 p-2 text-xs text-slate-700 whitespace-pre-wrap">
                      {d.extracted_text.slice(0, 500)}
                    </pre>
                  )}
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {activeTab === "Datasets" && (
        <div className="space-y-6">
          <form onSubmit={handleUploadDataset} className="space-y-3 rounded-lg border border-slate-200 bg-white p-5">
            <h2 className="text-sm font-semibold text-slate-900">Import Structured Dataset (CSV, XLSX, JSON)</h2>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <input
                type="file"
                required
                accept=".csv,.xlsx,.json"
                onChange={(e) => setDsFile(e.target.files?.[0] || null)}
                className="rounded border border-slate-300 px-2.5 py-1.5 text-sm"
              />
              <input
                placeholder="Dataset name (optional)"
                value={dsName}
                onChange={(e) => setDsName(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              />
              <select
                value={dsProjectId}
                onChange={(e) => setDsProjectId(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              >
                <option value="">Link to project (optional)</option>
                {projects.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.title}
                  </option>
                ))}
              </select>
              <input
                placeholder="Required columns (comma-separated, optional)"
                value={dsReqCols}
                onChange={(e) => setDsReqCols(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              />
            </div>
            <button
              type="submit"
              disabled={busy || !dsFile}
              className="inline-flex items-center gap-1.5 rounded bg-blue-900 px-4 py-1.5 text-sm font-medium text-white disabled:opacity-60"
            >
              <Table2 className="h-4 w-4" /> Validate &amp; Import Dataset
            </button>
          </form>

          <div className="space-y-3">
            {filteredDatasets.map((ds) => (
              <div key={ds.id} className="rounded-lg border border-slate-200 bg-white p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="font-semibold text-slate-900">{ds.name}</div>
                    <div className="text-xs text-slate-500">
                      Status: {ds.status} &bull; Rows: {ds.row_count} &bull; Valid: {ds.valid_row_count}{" "}
                      &bull; Rejected: {ds.rejected_row_count} &bull; Skipped Duplicates: {ds.skipped_row_count}
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={async () => {
                      const prev = await api.previewDataset(ds.id, 15);
                      setDsPreview(prev);
                    }}
                    className="rounded border border-slate-300 px-3 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
                  >
                    Preview Rows
                  </button>
                </div>
              </div>
            ))}
          </div>

          {dsPreview && (
            <div className="rounded-lg border border-blue-200 bg-white p-4">
              <div className="mb-2 flex items-center justify-between">
                <h3 className="text-sm font-semibold text-slate-900">
                  Preview: {dsPreview.dataset.name}
                </h3>
                <button
                  type="button"
                  onClick={() => setDsPreview(null)}
                  className="text-xs text-slate-500 hover:underline"
                >
                  Close Preview
                </button>
              </div>
              <pre className="max-h-60 overflow-auto rounded bg-slate-50 p-3 text-xs">
                {JSON.stringify(dsPreview.preview_rows.map((r) => r.raw_data), null, 2)}
              </pre>
            </div>
          )}
        </div>
      )}

      {activeTab === "Evidence Registry" && (
        <div className="space-y-6">
          <form onSubmit={handleCreateEvidence} className="space-y-3 rounded-lg border border-slate-200 bg-white p-5">
            <h2 className="text-sm font-semibold text-slate-900">Record Traceable Evidence</h2>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
              <select
                required
                value={evProjectId}
                onChange={(e) => setEvProjectId(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              >
                <option value="">Select Project *</option>
                {projects.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.title}
                  </option>
                ))}
              </select>
              <input
                required
                placeholder="Evidence title *"
                value={evTitle}
                onChange={(e) => setEvTitle(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              />
              <select
                value={evType}
                onChange={(e) => setEvType(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              >
                <option value="Verified fact">Verified fact</option>
                <option value="Officially reported statistic">Officially reported statistic</option>
                <option value="Institutional statement">Institutional statement</option>
                <option value="Media report">Media report</option>
                <option value="Citizen perception">Citizen perception</option>
                <option value="Survey result">Survey result</option>
                <option value="Analytical observation">Analytical observation</option>
                <option value="Unverified claim">Unverified claim</option>
                <option value="Hypothesis">Hypothesis</option>
              </select>
              <select
                value={evSourceId}
                onChange={(e) => setEvSourceId(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              >
                <option value="">Link Source (optional)</option>
                {sources.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name}
                  </option>
                ))}
              </select>
              <select
                value={evGeoId}
                onChange={(e) => setEvGeoId(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              >
                <option value="">Link Geography (optional)</option>
                {geographies.map((g) => (
                  <option key={g.id} value={g.id}>
                    {g.name} ({g.entity_type})
                  </option>
                ))}
              </select>
              <input
                placeholder="Supporting reference (page, table, URL)"
                value={evRef}
                onChange={(e) => setEvRef(e.target.value)}
                className="rounded border border-slate-300 px-3 py-1.5 text-sm"
              />
            </div>
            <textarea
              required
              rows={2}
              placeholder="Extracted fact, statistic, or observation *"
              value={evContent}
              onChange={(e) => setEvContent(e.target.value)}
              className="w-full rounded border border-slate-300 px-3 py-1.5 text-sm"
            />
            <button
              type="submit"
              disabled={busy}
              className="rounded bg-blue-900 px-4 py-1.5 text-sm font-medium text-white"
            >
              Save Evidence Record
            </button>
          </form>

          <div className="space-y-3">
            {filteredEvidence.length === 0 ? (
              <div className="rounded-lg border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
                No evidence records found.
              </div>
            ) : (
              filteredEvidence.map((ev) => (
                <div key={ev.id} className="rounded-lg border border-slate-200 bg-white p-4">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <div className="font-semibold text-slate-900">{ev.title}</div>
                      <div className="mt-0.5 text-xs text-slate-500">
                        {ev.evidence_type} &bull; Verification: {ev.verification_status} &bull; Confidence:{" "}
                        {ev.confidence_level}
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={async () => {
                        await api.deleteEvidence(ev.id);
                        await onRefresh();
                      }}
                      className="text-xs text-red-600 hover:underline"
                    >
                      Delete
                    </button>
                  </div>
                  <p className="mt-2 text-sm text-slate-700">{ev.extracted_content}</p>
                </div>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
}
