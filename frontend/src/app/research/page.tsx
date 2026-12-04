"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/AppShell";
import { ResearchAgentView } from "@/features/research/ResearchAgentView";
import { api, ApiError } from "@/lib/api";
import type {
  AIProviderStatus,
  EvidenceRecord,
  ResearchProjectSummary,
  ResearchRun,
  UserProfile,
} from "@/types/api";

export default function ResearchPage() {
  const router = useRouter();
  const [user, setUser] = useState<UserProfile | null>(null);
  const [projects, setProjects] = useState<ResearchProjectSummary[]>([]);
  const [runs, setRuns] = useState<ResearchRun[]>([]);
  const [evidence, setEvidence] = useState<EvidenceRecord[]>([]);
  const [aiStatus, setAiStatus] = useState<AIProviderStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    setError(null);
    try {
      const [meRes, projRes, runsRes, evRes, aiRes] = await Promise.all([
        api.me(),
        api.listProjects(),
        api.listResearchRuns(),
        api.listEvidence(),
        api.aiStatus(),
      ]);
      setUser(meRes);
      setProjects(projRes);
      setRuns(runsRes);
      setEvidence(evRes);
      setAiStatus(aiRes);
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        router.replace("/login");
        return;
      }
      setError(err instanceof Error ? err.message : "Failed to load research agent workspace.");
    } finally {
      setLoading(false);
    }
  }, [router]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-600">
        Loading AI research workspace...
      </div>
    );
  }

  if (error) {
    return (
      <AppShell user={user}>
        <div className="rounded-lg border border-red-200 bg-white p-6 text-sm text-red-700">
          {error}
        </div>
      </AppShell>
    );
  }

  return (
    <AppShell user={user}>
      <ResearchAgentView
        projects={projects}
        runs={runs}
        evidence={evidence}
        aiStatus={aiStatus}
        onRefresh={loadAll}
      />
    </AppShell>
  );
}
