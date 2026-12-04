import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { DashboardView } from "@/features/dashboard/DashboardView";
import type { ActivityItem, DashboardSummary } from "@/types/api";

vi.mock("next/link", () => ({
  default: ({ children, href }: { children: React.ReactNode; href: string }) => (
    <a href={href}>{children}</a>
  ),
}));

describe("DashboardView", () => {
  it("renders all database-backed metrics and recent activity", () => {
    const summary: DashboardSummary = {
      total_projects: 4,
      active_projects: 2,
      completed_projects: 1,
      awaiting_review_projects: 1,
      total_imported_documents: 7,
      total_evidence_records: 24,
      research_tasks_in_progress: 1,
      completed_research_reports: 2,
      published_publications: 1,
      draft_publications: 2,
      total_orders: 5,
      pending_orders: 2,
      recorded_sales: "1250.50",
    };

    const activity: ActivityItem[] = [
      {
        id: "act-1",
        user_id: "user-1",
        actor_name: "MGIDSS Administrator",
        action: "auth.login_succeeded",
        resource_type: "user_session",
        resource_id: null,
        details: null,
        created_at: "2026-12-04T05:30:00Z",
      },
    ];

    const onRefresh = vi.fn();
    render(<DashboardView summary={summary} activity={activity} onRefresh={onRefresh} />);

    expect(screen.getByText("Research Dashboard")).toBeInTheDocument();
    expect(screen.getByText("Total Research Projects")).toBeInTheDocument();
    expect(screen.getByText("24")).toBeInTheDocument();
    expect(screen.getByText("$1,250.50")).toBeInTheDocument();
    expect(screen.getByText("auth.login_succeeded")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /refresh data/i }));
    expect(onRefresh).toHaveBeenCalledTimes(1);
  });
});
