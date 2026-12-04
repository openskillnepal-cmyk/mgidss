"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/AppShell";
import { DashboardView } from "@/features/dashboard/DashboardView";
import { api, ApiError } from "@/lib/api";
import type { ActivityItem, DashboardSummary, UserProfile } from "@/types/api";

export default function HomePage() {
  const router = useRouter();
  const [user, setUser] = useState<UserProfile | null>(null);
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [activity, setActivity] = useState<ActivityItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    setError(null);
    try {
      const [meRes, summaryRes, activityRes] = await Promise.all([
        api.me(),
        api.dashboardSummary(),
        api.dashboardActivity(15),
      ]);
      setUser(meRes);
      setSummary(summaryRes);
      setActivity(activityRes);
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        router.replace("/login");
        return;
      }
      setError(err instanceof Error ? err.message : "Failed to load dashboard data.");
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, [router]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-600">
        Loading MGIDSS workspace...
      </div>
    );
  }

  if (error || !user || !summary) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 px-4">
        <div className="max-w-md rounded-lg border border-red-200 bg-white p-6 text-center">
          <h1 className="text-base font-semibold text-red-700">Unable to Load Workspace</h1>
          <p className="mt-2 text-sm text-slate-600">{error || "Unexpected error."}</p>
          <button
            type="button"
            onClick={() => {
              setLoading(true);
              void loadData();
            }}
            className="mt-4 rounded-md bg-blue-900 px-4 py-2 text-sm font-medium text-white"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <AppShell user={user}>
      <DashboardView
        summary={summary}
        activity={activity}
        refreshing={refreshing}
        onRefresh={() => {
          setRefreshing(true);
          void loadData();
        }}
      />
    </AppShell>
  );
}
