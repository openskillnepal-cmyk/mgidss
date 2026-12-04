"use client";

import React from "react";
import Link from "next/link";
import { RefreshCw } from "lucide-react";
import type { ActivityItem, DashboardSummary } from "@/types/api";

interface DashboardViewProps {
  summary: DashboardSummary;
  activity: ActivityItem[];
  onRefresh: () => void;
  refreshing?: boolean;
}

export function DashboardView({
  summary,
  activity,
  onRefresh,
  refreshing = false,
}: DashboardViewProps) {
  const metricCards = [
    { label: "Total Research Projects", value: summary.total_projects },
    { label: "Active Research Projects", value: summary.active_projects },
    { label: "Completed Projects", value: summary.completed_projects },
    { label: "Projects Awaiting Review", value: summary.awaiting_review_projects },
    { label: "Imported Documents", value: summary.total_imported_documents },
    { label: "Evidence Records", value: summary.total_evidence_records },
    { label: "Research Tasks in Progress", value: summary.research_tasks_in_progress },
    { label: "Completed Research Reports", value: summary.completed_research_reports },
    { label: "Published Publications", value: summary.published_publications },
    { label: "Draft Publications", value: summary.draft_publications },
    { label: "Total Orders", value: summary.total_orders },
    { label: "Pending Orders", value: summary.pending_orders },
    {
      label: "Recorded Sales",
      value: `$${Number(summary.recorded_sales).toLocaleString(undefined, {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
      })}`,
    },
  ];

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Research Dashboard</h1>
          <p className="text-sm text-slate-600">
            Live operational metrics from PostgreSQL across research, publications, and orders.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={onRefresh}
            disabled={refreshing}
            className="inline-flex items-center gap-2 rounded-md border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-60"
          >
            <RefreshCw className={`h-4 w-4 ${refreshing ? "animate-spin" : ""}`} />
            Refresh Data
          </button>
          <Link
            href="/projects"
            className="inline-flex items-center rounded-md bg-blue-900 px-3.5 py-2 text-sm font-medium text-white hover:bg-blue-800"
          >
            Research Projects
          </Link>
          <Link
            href="/settings"
            className="inline-flex items-center rounded-md border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            System Settings
          </Link>
        </div>
      </div>

      <section aria-label="Database Metrics">
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {metricCards.map((card) => (
            <div
              key={card.label}
              className="rounded-lg border border-slate-200 bg-white p-4 shadow-xs"
            >
              <div className="text-xs font-medium text-slate-500">{card.label}</div>
              <div className="mt-1.5 text-2xl font-bold text-slate-900">{card.value}</div>
            </div>
          ))}
        </div>
      </section>

      <section aria-label="Recent Activity" className="rounded-lg border border-slate-200 bg-white">
        <div className="border-b border-slate-200 px-5 py-4">
          <h2 className="text-base font-semibold text-slate-900">Recent Audit Activity</h2>
        </div>
        {activity.length === 0 ? (
          <div className="px-5 py-8 text-center text-sm text-slate-500">
            No recorded activity yet.
          </div>
        ) : (
          <ul className="divide-y divide-slate-200">
            {activity.map((item) => (
              <li key={item.id} className="flex items-center justify-between px-5 py-3 text-sm">
                <div>
                  <span className="font-medium text-slate-900">{item.action}</span>
                  <span className="mx-2 text-slate-300">&bull;</span>
                  <span className="text-slate-600">{item.resource_type}</span>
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
      </section>
    </div>
  );
}
