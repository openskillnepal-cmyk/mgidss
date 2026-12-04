"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/AppShell";
import { DataManagementView } from "@/features/data/DataManagementView";
import { api, ApiError } from "@/lib/api";
import type {
  DataSource,
  EvidenceRecord,
  GeographicEntity,
  ImportedDataset,
  ImportedDocument,
  ResearchProjectSummary,
  UserProfile,
} from "@/types/api";

export default function SourcesPage() {
  const router = useRouter();
  const [user, setUser] = useState<UserProfile | null>(null);
  const [projects, setProjects] = useState<ResearchProjectSummary[]>([]);
  const [geographies, setGeographies] = useState<GeographicEntity[]>([]);
  const [sources, setSources] = useState<DataSource[]>([]);
  const [documents, setDocuments] = useState<ImportedDocument[]>([]);
  const [datasets, setDatasets] = useState<ImportedDataset[]>([]);
  const [evidence, setEvidence] = useState<EvidenceRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    setError(null);
    try {
      const [meRes, projRes, geoRes, srcRes, docRes, dsRes, evRes] = await Promise.all([
        api.me(),
        api.listProjects(),
        api.listGeographies(),
        api.listSources(),
        api.listImports(),
        api.listDatasets(),
        api.listEvidence(),
      ]);
      setUser(meRes);
      setProjects(projRes);
      setGeographies(geoRes);
      setSources(srcRes);
      setDocuments(docRes);
      setDatasets(dsRes);
      setEvidence(evRes);
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        router.replace("/login");
        return;
      }
      setError(err instanceof Error ? err.message : "Failed to load data management workspace.");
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
        Loading data management workspace...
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
      <DataManagementView
        projects={projects}
        geographies={geographies}
        sources={sources}
        documents={documents}
        datasets={datasets}
        evidence={evidence}
        onRefresh={loadAll}
      />
    </AppShell>
  );
}
