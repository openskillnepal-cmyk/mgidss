"use client";

import React, { useState } from "react";
import { Plus, X } from "lucide-react";
import { api } from "@/lib/api";
import { computeTwelveMonthWindow } from "@/features/projects/dateUtils";
import type {
  GeographicEntity,
  GeographyEntityType,
  ResearchProjectDetail,
} from "@/types/api";

interface ProjectCreateModalProps {
  geographies: GeographicEntity[];
  onGeographyCreated: (geo: GeographicEntity) => void;
  onCreated: (project: ResearchProjectDetail) => void;
  onClose: () => void;
}

const ENTITY_TYPES: { value: GeographyEntityType; label: string }[] = [
  { value: "country", label: "Country" },
  { value: "province_state", label: "Province / State" },
  { value: "district", label: "District" },
  { value: "municipality_city", label: "Municipality / City" },
  { value: "ward", label: "Ward" },
  { value: "neighborhood", label: "Neighborhood" },
  { value: "custom_area", label: "Custom Geographical Area" },
];

export function ProjectCreateModal({
  geographies,
  onGeographyCreated,
  onCreated,
  onClose,
}: ProjectCreateModalProps) {
  const todayStr = new Date().toISOString().slice(0, 10);
  const defaultWindow = computeTwelveMonthWindow(todayStr);

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [researchDate, setResearchDate] = useState(todayStr);
  const [customPeriod, setCustomPeriod] = useState(false);
  const [evidenceStart, setEvidenceStart] = useState(defaultWindow.start);
  const [evidenceEnd, setEvidenceEnd] = useState(defaultWindow.end);
  const [methodology, setMethodology] = useState("");
  const [targetAudience, setTargetAudience] = useState("");
  const [publicationType, setPublicationType] = useState("Geographic Governance Research Report");
  const [selectedGeos, setSelectedGeographies] = useState<
    { geographic_entity_id: string; role: "primary" | "comparison" | "secondary" }[]
  >([]);
  const [objectiveTitle, setObjectiveTitle] = useState("");
  const [questionText, setQuestionText] = useState("");
  const [topicName, setTopicName] = useState("");

  // Inline geography creator
  const [showNewGeo, setShowNewGeo] = useState(false);
  const [geoName, setGeoName] = useState("");
  const [geoType, setGeoType] = useState<GeographyEntityType>("municipality_city");
  const [geoCountry, setGeoCountry] = useState("");
  const [geoParentId, setGeoParentId] = useState("");
  const [creatingGeo, setCreatingGeo] = useState(false);

  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  function handleResearchDateChange(nextDate: string) {
    setResearchDate(nextDate);
    if (!customPeriod) {
      const win = computeTwelveMonthWindow(nextDate);
      setEvidenceStart(win.start);
      setEvidenceEnd(win.end);
    }
  }

  function toggleGeography(id: string) {
    setSelectedGeographies((prev) => {
      const exists = prev.find((g) => g.geographic_entity_id === id);
      if (exists) {
        return prev.filter((g) => g.geographic_entity_id !== id);
      }
      const role = prev.length === 0 ? "primary" : "comparison";
      return [...prev, { geographic_entity_id: id, role }];
    });
  }

  async function handleCreateGeo(e: React.FormEvent) {
    e.preventDefault();
    if (!geoName.trim()) return;
    setCreatingGeo(true);
    setError(null);
    try {
      const created = await api.createGeography({
        name: geoName.trim(),
        entity_type: geoType,
        country_code: geoCountry.trim() || null,
        parent_id: geoParentId || null,
        is_custom: geoType === "custom_area",
      });
      onGeographyCreated(created);
      setSelectedGeographies((prev) => [
        ...prev,
        {
          geographic_entity_id: created.id,
          role: prev.length === 0 ? "primary" : "comparison",
        },
      ]);
      setGeoName("");
      setShowNewGeo(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create geographic entity.");
    } finally {
      setCreatingGeo(false);
    }
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const project = await api.createProject({
        title,
        description: description || null,
        research_date: researchDate,
        evidence_period_start: evidenceStart,
        evidence_period_end: evidenceEnd,
        is_custom_evidence_period: customPeriod,
        research_methodology: methodology || null,
        target_audience: targetAudience || null,
        intended_publication_type: publicationType || null,
        is_comparative: selectedGeos.length > 1,
        geographies: selectedGeos,
        objectives: objectiveTitle.trim() ? [{ title: objectiveTitle.trim(), priority: 1 }] : [],
        questions: questionText.trim()
          ? [{ question_text: questionText.trim(), topic: topicName.trim() || null, priority: 1 }]
          : [],
        topics: topicName.trim() ? [{ name: topicName.trim() }] : [],
      });
      onCreated(project);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create research project.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
      <div className="max-h-[90vh] w-full max-w-3xl overflow-y-auto rounded-xl bg-white p-6 shadow-xl">
        <div className="mb-4 flex items-center justify-between border-b border-slate-200 pb-3">
          <h2 className="text-lg font-bold text-slate-900">Create Research Project</h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="rounded p-1 text-slate-500 hover:bg-slate-100"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {error && (
          <div role="alert" className="mb-4 rounded border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="proj-title" className="mb-1 block text-sm font-medium text-slate-700">
              Project Title *
            </label>
            <input
              id="proj-title"
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g., Tansen Municipality Water & Sanitation Governance Review"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>

          <div>
            <label htmlFor="proj-desc" className="mb-1 block text-sm font-medium text-slate-700">
              Description
            </label>
            <textarea
              id="proj-desc"
              rows={2}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>

          <div className="grid grid-cols-1 gap-4 rounded-lg border border-slate-200 bg-slate-50 p-4 sm:grid-cols-3">
            <div>
              <label htmlFor="research-date" className="mb-1 block text-xs font-medium text-slate-700">
                Research Date
              </label>
              <input
                id="research-date"
                type="date"
                required
                value={researchDate}
                onChange={(e) => handleResearchDateChange(e.target.value)}
                className="w-full rounded border border-slate-300 bg-white px-2.5 py-1.5 text-sm"
              />
            </div>
            <div>
              <label htmlFor="ev-start" className="mb-1 block text-xs font-medium text-slate-700">
                Evidence Period Start
              </label>
              <input
                id="ev-start"
                type="date"
                required
                disabled={!customPeriod}
                value={evidenceStart}
                onChange={(e) => setEvidenceStart(e.target.value)}
                className="w-full rounded border border-slate-300 bg-white px-2.5 py-1.5 text-sm disabled:bg-slate-100"
              />
            </div>
            <div>
              <label htmlFor="ev-end" className="mb-1 block text-xs font-medium text-slate-700">
                Evidence Period End
              </label>
              <input
                id="ev-end"
                type="date"
                required
                disabled={!customPeriod}
                value={evidenceEnd}
                onChange={(e) => setEvidenceEnd(e.target.value)}
                className="w-full rounded border border-slate-300 bg-white px-2.5 py-1.5 text-sm disabled:bg-slate-100"
              />
            </div>
            <div className="sm:col-span-3 flex items-center justify-between text-xs text-slate-600">
              <span>Default: 12 months preceding research date (dynamically computed).</span>
              <label className="inline-flex items-center gap-1.5 font-medium text-slate-700">
                <input
                  type="checkbox"
                  checked={customPeriod}
                  onChange={(e) => {
                    const checked = e.target.checked;
                    setCustomPeriod(checked);
                    if (!checked) {
                      const win = computeTwelveMonthWindow(researchDate);
                      setEvidenceStart(win.start);
                      setEvidenceEnd(win.end);
                    }
                  }}
                />
                Adjust evidence period manually
              </label>
            </div>
          </div>

          <div className="rounded-lg border border-slate-200 p-4">
            <div className="mb-2 flex items-center justify-between">
              <span className="text-sm font-medium text-slate-800">
                Geographic Scope (select one or multiple for comparative research)
              </span>
              <button
                type="button"
                onClick={() => setShowNewGeo((v) => !v)}
                className="inline-flex items-center gap-1 text-xs font-medium text-blue-800 hover:underline"
              >
                <Plus className="h-3.5 w-3.5" /> Add Geographic Entity
              </button>
            </div>

            {showNewGeo && (
              <div className="mb-3 space-y-2 rounded border border-blue-200 bg-blue-50/50 p-3">
                <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                  <input
                    placeholder="Area name (e.g., Tansen Municipality)"
                    value={geoName}
                    onChange={(e) => setGeoName(e.target.value)}
                    className="rounded border border-slate-300 bg-white px-2.5 py-1.5 text-sm"
                  />
                  <select
                    value={geoType}
                    onChange={(e) => setGeoType(e.target.value as GeographyEntityType)}
                    className="rounded border border-slate-300 bg-white px-2.5 py-1.5 text-sm"
                  >
                    {ENTITY_TYPES.map((t) => (
                      <option key={t.value} value={t.value}>
                        {t.label}
                      </option>
                    ))}
                  </select>
                  <input
                    placeholder="Country code (e.g., NP, KE, US)"
                    value={geoCountry}
                    onChange={(e) => setGeoCountry(e.target.value)}
                    className="rounded border border-slate-300 bg-white px-2.5 py-1.5 text-sm"
                  />
                  <select
                    value={geoParentId}
                    onChange={(e) => setGeoParentId(e.target.value)}
                    className="rounded border border-slate-300 bg-white px-2.5 py-1.5 text-sm"
                  >
                    <option value="">No parent (top-level / custom)</option>
                    {geographies.map((g) => (
                      <option key={g.id} value={g.id}>
                        {g.name} ({g.entity_type})
                      </option>
                    ))}
                  </select>
                </div>
                <button
                  type="button"
                  disabled={creatingGeo}
                  onClick={handleCreateGeo}
                  className="rounded bg-blue-900 px-3 py-1 text-xs font-medium text-white"
                >
                  {creatingGeo ? "Saving..." : "Save Geographic Entity"}
                </button>
              </div>
            )}

            {geographies.length === 0 ? (
              <p className="text-xs text-slate-500">
                No geographic entities yet. Click &ldquo;Add Geographic Entity&rdquo; above to create one.
              </p>
            ) : (
              <div className="max-h-36 space-y-1 overflow-y-auto">
                {geographies.map((g) => {
                  const checked = selectedGeos.some((s) => s.geographic_entity_id === g.id);
                  return (
                    <label
                      key={g.id}
                      className="flex items-center justify-between rounded px-2 py-1 text-sm hover:bg-slate-50"
                    >
                      <span className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={() => toggleGeography(g.id)}
                        />
                        <span>{g.name}</span>
                        <span className="text-xs text-slate-400">
                          {g.entity_type} {g.country_code ? `(${g.country_code})` : ""}
                        </span>
                      </span>
                    </label>
                  );
                })}
              </div>
            )}
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label htmlFor="target-aud" className="mb-1 block text-sm font-medium text-slate-700">
                Target Audience
              </label>
              <input
                id="target-aud"
                value={targetAudience}
                onChange={(e) => setTargetAudience(e.target.value)}
                placeholder="e.g., Mayor & Municipal Council"
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="pub-type" className="mb-1 block text-sm font-medium text-slate-700">
                Intended Publication Type
              </label>
              <select
                id="pub-type"
                value={publicationType}
                onChange={(e) => setPublicationType(e.target.value)}
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              >
                <option value="Geographic Governance Research Report">
                  Geographic Governance Research Report
                </option>
                <option value="Academic Research Paper">Academic Research Paper</option>
                <option value="Executive Policy Brief">Executive Policy Brief</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <input
              placeholder="Initial Objective (optional)"
              value={objectiveTitle}
              onChange={(e) => setObjectiveTitle(e.target.value)}
              className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
            <input
              placeholder="Initial Research Question (optional)"
              value={questionText}
              onChange={(e) => setQuestionText(e.target.value)}
              className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
            <input
              placeholder="Initial Topic (optional)"
              value={topicName}
              onChange={(e) => setTopicName(e.target.value)}
              className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>

          <div className="flex justify-end gap-3 border-t border-slate-200 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="rounded-md border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="rounded-md bg-blue-900 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-800 disabled:opacity-60"
            >
              {submitting ? "Creating..." : "Create Project"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
