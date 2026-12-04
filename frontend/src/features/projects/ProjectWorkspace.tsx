"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowLeft, Plus, Trash2 } from "lucide-react";
import { api } from "@/lib/api";
import { computeTwelveMonthWindow } from "@/features/projects/dateUtils";
import type {
  ActivityItem,
  DataSource,
  EvidenceRecord,
  GeographicEntity,
  GeographyEntityType,
  ImportedDataset,
  ImportedDocument,
  ProjectStatus,
  ResearchProjectDetail,
} from "@/types/api";

interface ProjectWorkspaceProps {
  project: ResearchProjectDetail;
  allGeographies: GeographicEntity[];
  activity: ActivityItem[];
  sources?: DataSource[];
  documents?: ImportedDocument[];
  datasets?: ImportedDataset[];
  evidence?: EvidenceRecord[];
  onRefresh: () => Promise<void>;
}

const TABS = [
  "Overview",
  "Research Scope",
  "Geography",
  "Research Objectives",
  "Research Questions",
  "Topics",
  "Sources",
  "Data",
  "Activity History",
] as const;

type TabName = (typeof TABS)[number];

const STATUS_OPTIONS: ProjectStatus[] = [
  "Draft",
  "Ready for Research",
  "Researching",
  "Data Review",
  "Analysis",
  "Awaiting Approval",
  "Publication Draft",
  "Completed",
  "Archived",
];

export function ProjectWorkspace({
  project,
  allGeographies,
  activity,
  sources = [],
  documents = [],
  datasets = [],
  evidence = [],
  onRefresh,
}: ProjectWorkspaceProps) {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<TabName>("Overview");
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  // Scope form state
  const [description, setDescription] = useState(project.description || "");
  const [methodology, setMethodology] = useState(project.research_methodology || "");
  const [targetAudience, setTargetAudience] = useState(project.target_audience || "");
  const [publicationType, setPublicationType] = useState(project.intended_publication_type || "");
  const [researchDate, setResearchDate] = useState(project.research_date);
  const [customPeriod, setCustomPeriod] = useState(project.is_custom_evidence_period);
  const [evStart, setEvStart] = useState(project.evidence_period_start);
  const [evEnd, setEvEnd] = useState(project.evidence_period_end);

  // Geography add state
  const [selectedGeoId, setSelectedGeoId] = useState("");
  const [selectedGeoRole, setSelectedGeoRole] = useState<"primary" | "comparison" | "secondary">("primary");
  const [newGeoName, setNewGeoName] = useState("");
  const [newGeoType, setNewGeoType] = useState<GeographyEntityType>("municipality_city");
  const [newGeoCountry, setNewGeoCountry] = useState("");

  // Objectives / Questions / Topics add state
  const [objTitle, setObjTitle] = useState("");
  const [objDesc, setObjDesc] = useState("");
  const [qText, setQText] = useState("");
  const [qTopic, setQTopic] = useState("");
  const [topicName, setTopicName] = useState("");
  const [topicDesc, setTopicDesc] = useState("");

  async function handleStatusChange(nextStatus: ProjectStatus) {
    setError(null);
    setSaving(true);
    try {
      await api.updateProject(project.id, { status: nextStatus });
      await onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update status.");
    } finally {
      setSaving(false);
    }
  }

  async function handleSaveScope(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSaving(true);
    try {
      await api.updateProject(project.id, {
        description: description || null,
        research_methodology: methodology || null,
        target_audience: targetAudience || null,
        intended_publication_type: publicationType || null,
        research_date: researchDate,
        evidence_period_start: evStart,
        evidence_period_end: evEnd,
        is_custom_evidence_period: customPeriod,
      });
      await onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save scope.");
    } finally {
      setSaving(false);
    }
  }

  async function handleDeleteProject() {
    if (!window.confirm(`Delete project "${project.title}"? This action cannot be undone.`)) {
      return;
    }
    try {
      await api.deleteProject(project.id);
      router.push("/projects");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete project.");
    }
  }

  async function handleAddExistingGeo(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedGeoId) return;
    setError(null);
    try {
      await api.addProjectGeography(project.id, selectedGeoId, selectedGeoRole);
      setSelectedGeoId("");
      await onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to link geography.");
    }
  }

  async function handleCreateAndLinkGeo(e: React.FormEvent) {
    e.preventDefault();
    if (!newGeoName.trim()) return;
    setError(null);
    try {
      const created = await api.createGeography({
        name: newGeoName.trim(),
        entity_type: newGeoType,
        country_code: newGeoCountry.trim() || null,
        is_custom: newGeoType === "custom_area",
      });
      await api.addProjectGeography(
        project.id,
        created.id,
        project.geographies.length === 0 ? "primary" : "comparison"
      );
      setNewGeoName("");
      setNewGeoCountry("");
      await onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create geography.");
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <Link
            href="/projects"
            className="mb-2 inline-flex items-center gap-1 text-xs font-medium text-slate-500 hover:text-slate-900"
          >
            <ArrowLeft className="h-3.5 w-3.5" /> Back to Research Projects
          </Link>
          <h1 className="text-2xl font-bold text-slate-900">{project.title}</h1>
          <div className="mt-1 flex flex-wrap items-center gap-3 text-xs text-slate-500">
            <span>Research Date: {project.research_date}</span>
            <span>&bull;</span>
            <span>
              Evidence Period: {project.evidence_period_start} &rarr; {project.evidence_period_end}
              {project.is_custom_evidence_period ? " (Custom)" : " (12-Month Rule)"}
            </span>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <select
            aria-label="Project Status"
            disabled={saving}
            value={project.status}
            onChange={(e) => handleStatusChange(e.target.value as ProjectStatus)}
            className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium"
          >
            {STATUS_OPTIONS.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
          <button
            type="button"
            onClick={handleDeleteProject}
            className="inline-flex items-center gap-1.5 rounded-md border border-red-200 bg-white px-3 py-1.5 text-sm font-medium text-red-700 hover:bg-red-50"
          >
            <Trash2 className="h-4 w-4" /> Delete
          </button>
        </div>
      </div>

      {error && (
        <div role="alert" className="rounded-md border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="flex flex-wrap gap-1 border-b border-slate-200">
        {TABS.map((tab) => (
          <button
            key={tab}
            type="button"
            onClick={() => setActiveTab(tab)}
            className={`border-b-2 px-3 py-2 text-sm font-medium transition-colors ${
              activeTab === tab
                ? "border-blue-900 text-blue-900"
                : "border-transparent text-slate-600 hover:text-slate-900"
            }`}
          >
            {tab}
          </button>
        ))}
      </div>

      {activeTab === "Overview" && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div className="rounded-lg border border-slate-200 bg-white p-4">
            <div className="text-xs text-slate-500">Linked Geographies</div>
            <div className="mt-1 text-2xl font-bold">{project.geographies.length}</div>
            <div className="mt-1 text-xs text-slate-500">
              {project.is_comparative ? "Comparative multi-area study" : "Single-area study"}
            </div>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white p-4">
            <div className="text-xs text-slate-500">Objectives &amp; Questions</div>
            <div className="mt-1 text-2xl font-bold">
              {project.objectives.length} / {project.questions.length}
            </div>
            <div className="mt-1 text-xs text-slate-500">{project.topics.length} topics defined</div>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white p-4">
            <div className="text-xs text-slate-500">Documents &amp; Evidence</div>
            <div className="mt-1 text-2xl font-bold">
              {project.imported_documents_count} / {project.evidence_records_count}
            </div>
            <div className="mt-1 text-xs text-slate-500">Imported docs / Evidence items</div>
          </div>
          <div className="md:col-span-3 rounded-lg border border-slate-200 bg-white p-5">
            <h2 className="text-sm font-semibold text-slate-900">Project Description</h2>
            <p className="mt-2 text-sm text-slate-700">
              {project.description || "No description provided yet."}
            </p>
          </div>
        </div>
      )}

      {activeTab === "Research Scope" && (
        <form onSubmit={handleSaveScope} className="space-y-4 rounded-lg border border-slate-200 bg-white p-6">
          <div>
            <label className="mb-1 block text-sm font-medium text-slate-700">Description</label>
            <textarea
              rows={3}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div>
              <label className="mb-1 block text-xs font-medium text-slate-700">Research Date</label>
              <input
                type="date"
                value={researchDate}
                onChange={(e) => {
                  const next = e.target.value;
                  setResearchDate(next);
                  if (!customPeriod) {
                    const win = computeTwelveMonthWindow(next);
                    setEvStart(win.start);
                    setEvEnd(win.end);
                  }
                }}
                className="w-full rounded border border-slate-300 px-2.5 py-1.5 text-sm"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-slate-700">Evidence Period Start</label>
              <input
                type="date"
                disabled={!customPeriod}
                value={evStart}
                onChange={(e) => setEvStart(e.target.value)}
                className="w-full rounded border border-slate-300 px-2.5 py-1.5 text-sm disabled:bg-slate-100"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-slate-700">Evidence Period End</label>
              <input
                type="date"
                disabled={!customPeriod}
                value={evEnd}
                onChange={(e) => setEvEnd(e.target.value)}
                className="w-full rounded border border-slate-300 px-2.5 py-1.5 text-sm disabled:bg-slate-100"
              />
            </div>
          </div>
          <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-700">
            <input
              type="checkbox"
              checked={customPeriod}
              onChange={(e) => {
                const checked = e.target.checked;
                setCustomPeriod(checked);
                if (!checked) {
                  const win = computeTwelveMonthWindow(researchDate);
                  setEvStart(win.start);
                  setEvEnd(win.end);
                }
              }}
            />
            Custom evidence period (uncheck to reset to 12 months preceding research date)
          </label>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">Methodology</label>
              <input
                value={methodology}
                onChange={(e) => setMethodology(e.target.value)}
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">Target Audience</label>
              <input
                value={targetAudience}
                onChange={(e) => setTargetAudience(e.target.value)}
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium text-slate-700">Intended Publication Type</label>
            <input
              value={publicationType}
              onChange={(e) => setPublicationType(e.target.value)}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <button
            type="submit"
            disabled={saving}
            className="rounded-md bg-blue-900 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-800"
          >
            {saving ? "Saving..." : "Save Research Scope"}
          </button>
        </form>
      )}

      {activeTab === "Geography" && (
        <div className="space-y-4">
          <div className="rounded-lg border border-slate-200 bg-white p-5">
            <h2 className="text-sm font-semibold text-slate-900">Linked Geographies</h2>
            {project.geographies.length === 0 ? (
              <p className="mt-2 text-sm text-slate-500">No geographic areas linked yet.</p>
            ) : (
              <ul className="mt-3 divide-y divide-slate-200">
                {project.geographies.map((g) => (
                  <li key={g.id} className="flex items-center justify-between py-2.5 text-sm">
                    <div>
                      <span className="font-medium text-slate-900">{g.entity_name}</span>
                      <span className="ml-2 text-xs text-slate-500">
                        {g.entity_type} {g.country_code ? `(${g.country_code})` : ""} &bull; {g.role}
                      </span>
                    </div>
                    <button
                      type="button"
                      onClick={async () => {
                        await api.removeProjectGeography(project.id, g.geographic_entity_id);
                        await onRefresh();
                      }}
                      className="text-xs text-red-600 hover:underline"
                    >
                      Remove
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <form onSubmit={handleAddExistingGeo} className="space-y-3 rounded-lg border border-slate-200 bg-white p-5">
              <h3 className="text-sm font-semibold text-slate-900">Link Existing Geography</h3>
              <select
                value={selectedGeoId}
                onChange={(e) => setSelectedGeoId(e.target.value)}
                className="w-full rounded border border-slate-300 px-3 py-2 text-sm"
              >
                <option value="">Select geographic entity...</option>
                {allGeographies.map((g) => (
                  <option key={g.id} value={g.id}>
                    {g.name} ({g.entity_type})
                  </option>
                ))}
              </select>
              <select
                value={selectedGeoRole}
                onChange={(e) => setSelectedGeoRole(e.target.value as "primary" | "comparison" | "secondary")}
                className="w-full rounded border border-slate-300 px-3 py-2 text-sm"
              >
                <option value="primary">Primary Area</option>
                <option value="comparison">Comparison Area</option>
                <option value="secondary">Secondary Area</option>
              </select>
              <button type="submit" className="rounded bg-blue-900 px-3.5 py-1.5 text-sm font-medium text-white">
                Link Geography
              </button>
            </form>

            <form onSubmit={handleCreateAndLinkGeo} className="space-y-3 rounded-lg border border-slate-200 bg-white p-5">
              <h3 className="text-sm font-semibold text-slate-900">Create &amp; Link New Geography</h3>
              <input
                placeholder="Name (e.g., Ward 4 or Custom Corridor)"
                value={newGeoName}
                onChange={(e) => setNewGeoName(e.target.value)}
                className="w-full rounded border border-slate-300 px-3 py-2 text-sm"
              />
              <div className="grid grid-cols-2 gap-2">
                <select
                  value={newGeoType}
                  onChange={(e) => setNewGeoType(e.target.value as GeographyEntityType)}
                  className="rounded border border-slate-300 px-2.5 py-2 text-sm"
                >
                  <option value="country">Country</option>
                  <option value="province_state">Province / State</option>
                  <option value="district">District</option>
                  <option value="municipality_city">Municipality / City</option>
                  <option value="ward">Ward</option>
                  <option value="neighborhood">Neighborhood</option>
                  <option value="custom_area">Custom Area</option>
                </select>
                <input
                  placeholder="Country code (e.g. NP)"
                  value={newGeoCountry}
                  onChange={(e) => setNewGeoCountry(e.target.value)}
                  className="rounded border border-slate-300 px-2.5 py-2 text-sm"
                />
              </div>
              <button type="submit" className="inline-flex items-center gap-1 rounded bg-blue-900 px-3.5 py-1.5 text-sm font-medium text-white">
                <Plus className="h-4 w-4" /> Create &amp; Link
              </button>
            </form>
          </div>
        </div>
      )}

      {activeTab === "Research Objectives" && (
        <div className="space-y-4 rounded-lg border border-slate-200 bg-white p-5">
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              if (!objTitle.trim()) return;
              await api.addObjective(project.id, { title: objTitle.trim(), description: objDesc || undefined });
              setObjTitle("");
              setObjDesc("");
              await onRefresh();
            }}
            className="flex flex-wrap gap-2"
          >
            <input
              placeholder="New objective title..."
              value={objTitle}
              onChange={(e) => setObjTitle(e.target.value)}
              className="flex-1 rounded border border-slate-300 px-3 py-1.5 text-sm"
            />
            <input
              placeholder="Description (optional)"
              value={objDesc}
              onChange={(e) => setObjDesc(e.target.value)}
              className="flex-1 rounded border border-slate-300 px-3 py-1.5 text-sm"
            />
            <button type="submit" className="rounded bg-blue-900 px-3.5 py-1.5 text-sm font-medium text-white">
              Add Objective
            </button>
          </form>
          <ul className="divide-y divide-slate-200">
            {project.objectives.map((o) => (
              <li key={o.id} className="flex items-center justify-between py-2.5 text-sm">
                <div>
                  <div className="font-medium text-slate-900">{o.title}</div>
                  {o.description && <div className="text-xs text-slate-500">{o.description}</div>}
                </div>
                <button
                  type="button"
                  onClick={async () => {
                    await api.deleteObjective(project.id, o.id);
                    await onRefresh();
                  }}
                  className="text-xs text-red-600 hover:underline"
                >
                  Delete
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      {activeTab === "Research Questions" && (
        <div className="space-y-4 rounded-lg border border-slate-200 bg-white p-5">
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              if (!qText.trim()) return;
              await api.addQuestion(project.id, { question_text: qText.trim(), topic: qTopic || undefined });
              setQText("");
              setQTopic("");
              await onRefresh();
            }}
            className="flex flex-wrap gap-2"
          >
            <input
              placeholder="Enter research question..."
              value={qText}
              onChange={(e) => setQText(e.target.value)}
              className="flex-1 rounded border border-slate-300 px-3 py-1.5 text-sm"
            />
            <input
              placeholder="Topic (optional)"
              value={qTopic}
              onChange={(e) => setQTopic(e.target.value)}
              className="w-48 rounded border border-slate-300 px-3 py-1.5 text-sm"
            />
            <button type="submit" className="rounded bg-blue-900 px-3.5 py-1.5 text-sm font-medium text-white">
              Add Question
            </button>
          </form>
          <ul className="divide-y divide-slate-200">
            {project.questions.map((q) => (
              <li key={q.id} className="flex items-center justify-between py-2.5 text-sm">
                <div>
                  <div className="font-medium text-slate-900">{q.question_text}</div>
                  {q.topic && <div className="text-xs text-slate-500">Topic: {q.topic}</div>}
                </div>
                <button
                  type="button"
                  onClick={async () => {
                    await api.deleteQuestion(project.id, q.id);
                    await onRefresh();
                  }}
                  className="text-xs text-red-600 hover:underline"
                >
                  Delete
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      {activeTab === "Topics" && (
        <div className="space-y-4 rounded-lg border border-slate-200 bg-white p-5">
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              if (!topicName.trim()) return;
              await api.addTopic(project.id, { name: topicName.trim(), description: topicDesc || undefined });
              setTopicName("");
              setTopicDesc("");
              await onRefresh();
            }}
            className="flex flex-wrap gap-2"
          >
            <input
              placeholder="Topic name..."
              value={topicName}
              onChange={(e) => setTopicName(e.target.value)}
              className="flex-1 rounded border border-slate-300 px-3 py-1.5 text-sm"
            />
            <input
              placeholder="Description (optional)"
              value={topicDesc}
              onChange={(e) => setTopicDesc(e.target.value)}
              className="flex-1 rounded border border-slate-300 px-3 py-1.5 text-sm"
            />
            <button type="submit" className="rounded bg-blue-900 px-3.5 py-1.5 text-sm font-medium text-white">
              Add Topic
            </button>
          </form>
          <ul className="divide-y divide-slate-200">
            {project.topics.map((t) => (
              <li key={t.id} className="flex items-center justify-between py-2.5 text-sm">
                <div>
                  <div className="font-medium text-slate-900">{t.name}</div>
                  {t.description && <div className="text-xs text-slate-500">{t.description}</div>}
                </div>
                <button
                  type="button"
                  onClick={async () => {
                    await api.deleteTopic(project.id, t.id);
                    await onRefresh();
                  }}
                  className="text-xs text-red-600 hover:underline"
                >
                  Delete
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      {activeTab === "Sources" && (
        <div className="space-y-4 rounded-lg border border-slate-200 bg-white p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-900">
              Linked Data Sources ({sources.length})
            </h2>
            <Link href="/sources" className="text-xs font-medium text-blue-800 hover:underline">
              Open Data Management &rarr;
            </Link>
          </div>
          {sources.length === 0 ? (
            <p className="text-sm text-slate-500">No data sources linked to this project yet.</p>
          ) : (
            <ul className="divide-y divide-slate-200">
              {sources.map((s) => (
                <li key={s.id} className="py-2.5 text-sm">
                  <div className="font-medium text-slate-900">{s.name}</div>
                  <div className="text-xs text-slate-500">
                    {s.source_type} &bull; {s.permission_status} &bull; {s.verification_status}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {activeTab === "Data" && (
        <div className="space-y-4 rounded-lg border border-slate-200 bg-white p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-900">
              Project Documents ({documents.length}), Datasets ({datasets.length}) &amp; Evidence ({evidence.length})
            </h2>
            <Link href="/sources" className="text-xs font-medium text-blue-800 hover:underline">
              Upload / Record Data &rarr;
            </Link>
          </div>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3 text-sm">
            <div>
              <h3 className="mb-2 text-xs font-semibold uppercase text-slate-500">Documents</h3>
              {documents.length === 0 ? (
                <p className="text-xs text-slate-400">None uploaded.</p>
              ) : (
                <ul className="space-y-1">
                  {documents.map((d) => (
                    <li key={d.id} className="truncate text-xs text-slate-700">
                      {d.filename} ({d.status})
                    </li>
                  ))}
                </ul>
              )}
            </div>
            <div>
              <h3 className="mb-2 text-xs font-semibold uppercase text-slate-500">Datasets</h3>
              {datasets.length === 0 ? (
                <p className="text-xs text-slate-400">None imported.</p>
              ) : (
                <ul className="space-y-1">
                  {datasets.map((ds) => (
                    <li key={ds.id} className="truncate text-xs text-slate-700">
                      {ds.name} ({ds.valid_row_count}/{ds.row_count} valid)
                    </li>
                  ))}
                </ul>
              )}
            </div>
            <div>
              <h3 className="mb-2 text-xs font-semibold uppercase text-slate-500">Evidence</h3>
              {evidence.length === 0 ? (
                <p className="text-xs text-slate-400">None recorded.</p>
              ) : (
                <ul className="space-y-1">
                  {evidence.map((ev) => (
                    <li key={ev.id} className="truncate text-xs text-slate-700">
                      {ev.title} ({ev.verification_status})
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </div>
      )}

      {activeTab === "Activity History" && (
        <div className="rounded-lg border border-slate-200 bg-white">
          <div className="border-b border-slate-200 px-5 py-3 text-sm font-semibold text-slate-900">
            Project Activity History
          </div>
          {activity.length === 0 ? (
            <div className="p-6 text-center text-sm text-slate-500">No project activity recorded yet.</div>
          ) : (
            <ul className="divide-y divide-slate-200">
              {activity.map((item) => (
                <li key={item.id} className="flex items-center justify-between px-5 py-3 text-sm">
                  <div>
                    <span className="font-medium text-slate-900">{item.action}</span>
                    {item.actor_name && (
                      <span className="ml-2 text-xs text-slate-500">by {item.actor_name}</span>
                    )}
                  </div>
                  <time className="text-xs text-slate-500" dateTime={item.created_at}>
                    {new Date(item.created_at).toLocaleString()}
                  </time>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
