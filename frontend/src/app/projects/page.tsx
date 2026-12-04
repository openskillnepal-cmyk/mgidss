"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Calendar, FolderPlus, Globe2, Search } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { ProjectCreateModal } from "@/features/projects/ProjectCreateModal";
import { api, ApiError } from "@/lib/api";
import type {
  GeographicEntity,
  ResearchProjectSummary,
  UserProfile,
} from "@/types/api";

const STATUS_OPTIONS = [
  "",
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

export default function ProjectsPage() {
  const router = useRouter();
  const [user, setUser] = useState<UserProfile | null>(null);
  const [projects, setProjects] = useState<ResearchProjectSummary[]>([]);
  const [geographies, setGeographies] = useState<GeographicEntity[]>([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    setError(null);
    try {
      const [meRes, projRes, geoRes] = await Promise.all([
        api.me(),
        api.listProjects({
          status: statusFilter || undefined,
          search: search.trim() || undefined,
        }),
        api.listGeographies(),
      ]);
      setUser(meRes);
      setProjects(projRes);
      setGeographies(geoRes);
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        router.replace("/login");
        return;
      }
      setError(err instanceof Error ? err.message : "Failed to load research projects.");
    } finally {
      setLoading(false);
    }
  }, [router, search, statusFilter]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-600">
        Loading research projects...
      </div>
    );
  }

  return (
    <AppShell user={user}>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-slate-900">Research Projects</h1>
            <p className="text-sm text-slate-600">
              Manage governance research projects, hierarchical/comparative geographies, and 12-month evidence windows.
            </p>
          </div>
          <button
            type="button"
            onClick={() => setShowCreate(true)}
            className="inline-flex items-center gap-2 rounded-md bg-blue-900 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-800"
          >
            <FolderPlus className="h-4 w-4" />
            New Research Project
          </button>
        </div>

        <div className="flex flex-wrap items-center gap-3 rounded-lg border border-slate-200 bg-white p-4">
          <div className="relative flex-1 min-w-[220px]">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              placeholder="Search projects by title..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full rounded-md border border-slate-300 pl-9 pr-3 py-1.5 text-sm"
            />
          </div>
          <select
            aria-label="Filter by status"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
          >
            <option value="">All Statuses</option>
            {STATUS_OPTIONS.filter(Boolean).map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
        </div>

        {error && (
          <div role="alert" className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            {error}
          </div>
        )}

        {projects.length === 0 ? (
          <div className="rounded-lg border border-dashed border-slate-300 bg-white p-10 text-center">
            <p className="text-sm text-slate-600">No research projects found.</p>
            <button
              type="button"
              onClick={() => setShowCreate(true)}
              className="mt-3 rounded-md bg-blue-900 px-4 py-2 text-sm font-medium text-white"
            >
              Create Your First Project
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {projects.map((p) => (
              <Link
                key={p.id}
                href={`/projects/${p.id}`}
                className="block rounded-lg border border-slate-200 bg-white p-5 transition hover:border-blue-400 hover:shadow-xs"
              >
                <div className="flex items-start justify-between gap-2">
                  <h2 className="text-base font-semibold text-slate-900">{p.title}</h2>
                  <span className="shrink-0 rounded-full bg-blue-50 px-2.5 py-0.5 text-xs font-medium text-blue-900">
                    {p.status}
                  </span>
                </div>
                {p.description && (
                  <p className="mt-2 line-clamp-2 text-sm text-slate-600">{p.description}</p>
                )}
                <div className="mt-4 flex flex-wrap items-center gap-4 text-xs text-slate-500">
                  <span className="inline-flex items-center gap-1">
                    <Calendar className="h-3.5 w-3.5" />
                    Evidence: {p.evidence_period_start} &rarr; {p.evidence_period_end}
                  </span>
                  {p.is_comparative && (
                    <span className="inline-flex items-center gap-1 rounded bg-emerald-50 px-2 py-0.5 text-emerald-800">
                      <Globe2 className="h-3 w-3" />
                      Comparative
                    </span>
                  )}
                </div>
              </Link>
            ))}
          </div>
        )}

        {showCreate && (
          <ProjectCreateModal
            geographies={geographies}
            onGeographyCreated={(geo) => setGeographies((prev) => [...prev, geo])}
            onCreated={(created) => {
              setShowCreate(false);
              router.push(`/projects/${created.id}`);
            }}
            onClose={() => setShowCreate(false)}
          />
        )}
      </div>
    </AppShell>
  );
}
