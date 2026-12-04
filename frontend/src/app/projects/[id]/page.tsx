"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/AppShell";
import { ProjectWorkspace } from "@/features/projects/ProjectWorkspace";
import { api, ApiError } from "@/lib/api";
import type {
  ActivityItem,
  DataSource,
  EvidenceRecord,
  GeographicEntity,
  ImportedDataset,
  ImportedDocument,
  ResearchProjectDetail,
  UserProfile,
} from "@/types/api";

export default function ProjectDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const projectId = params?.id;

  const [user, setUser] = useState<UserProfile | null>(null);
  const [project, setProject] = useState<ResearchProjectDetail | null>(null);
  const [geographies, setGeographies] = useState<GeographicEntity[]>([]);
  const [activity, setActivity] = useState<ActivityItem[]>([]);
  const [sources, setSources] = useState<DataSource[]>([]);
  const [documents, setDocuments] = useState<ImportedDocument[]>([]);
  const [datasets, setDatasets] = useState<ImportedDataset[]>([]);
  const [evidence, setEvidence] = useState<EvidenceRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadWorkspace = useCallback(async () => {
    if (!projectId) return;
    setError(null);
    try {
      const [meRes, projRes, geoRes, actRes, srcRes, docRes, dsRes, evRes] = await Promise.all([
        api.me(),
        api.getProject(projectId),
        api.listGeographies(),
        api.getProjectActivity(projectId),
        api.listSources({ project_id: projectId }),
        api.listImports({ project_id: projectId }),
        api.listDatasets({ project_id: projectId }),
        api.listEvidence({ project_id: projectId }),
      ]);
      setUser(meRes);
      setProject(projRes);
      setGeographies(geoRes);
      setActivity(actRes);
      setSources(srcRes);
      setDocuments(docRes);
      setDatasets(dsRes);
      setEvidence(evRes);
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        router.replace("/login");
        return;
      }
      setError(err instanceof Error ? err.message : "Failed to load project workspace.");
    } finally {
      setLoading(false);
    }
  }, [projectId, router]);

  useEffect(() => {
    void loadWorkspace();
  }, [loadWorkspace]);

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-600">
        Loading project workspace...
      </div>
    );
  }

  if (error || !project) {
    return (
      <AppShell user={user}>
        <div className="rounded-lg border border-red-200 bg-white p-6 text-sm text-red-700">
          {error || "Research project not found."}
        </div>
      </AppShell>
    );
  }

  return (
    <AppShell user={user}>
      <ProjectWorkspace
        project={project}
        allGeographies={geographies}
        activity={activity}
        sources={sources}
        documents={documents}
        datasets={datasets}
        evidence={evidence}
        onRefresh={loadWorkspace}
      />
    </AppShell>
  );
}
