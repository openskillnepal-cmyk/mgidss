import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { computeTwelveMonthWindow } from "@/features/projects/dateUtils";
import { ProjectWorkspace } from "@/features/projects/ProjectWorkspace";
import type { ActivityItem, GeographicEntity, ResearchProjectDetail } from "@/types/api";

vi.mock("next/link", () => ({
  default: ({ children, href }: { children: React.ReactNode; href: string }) => (
    <a href={href}>{children}</a>
  ),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn(), replace: vi.fn() }),
}));

describe("computeTwelveMonthWindow", () => {
  it("computes the 12 months preceding research date dynamically", () => {
    expect(computeTwelveMonthWindow("2026-12-04")).toEqual({
      start: "2025-12-04",
      end: "2026-12-04",
    });
    expect(computeTwelveMonthWindow("2024-02-29")).toEqual({
      start: "2023-02-28",
      end: "2024-02-29",
    });
  });
});

describe("ProjectWorkspace", () => {
  it("renders all 9 workspace tabs and switches between Geography and Activity History", () => {
    const project: ResearchProjectDetail = {
      id: "proj-1",
      title: "Tansen Water Governance Study",
      description: "Municipal water audit.",
      status: "Draft",
      research_date: "2026-12-04",
      evidence_period_start: "2025-12-04",
      evidence_period_end: "2026-12-04",
      is_custom_evidence_period: false,
      research_methodology: "Mixed methods",
      target_audience: "Mayor",
      intended_publication_type: "Geographic Governance Research Report",
      is_comparative: true,
      created_by: "user-1",
      created_at: "2026-12-04T06:00:00Z",
      updated_at: "2026-12-04T06:00:00Z",
      geographies: [
        {
          id: "pg-1",
          project_id: "proj-1",
          geographic_entity_id: "geo-1",
          role: "primary",
          entity_name: "Tansen Municipality",
          entity_type: "municipality_city",
          country_code: "NP",
          created_at: "2026-12-04T06:00:00Z",
        },
      ],
      objectives: [],
      questions: [],
      topics: [],
      imported_documents_count: 0,
      evidence_records_count: 0,
    };

    const geos: GeographicEntity[] = [];
    const activity: ActivityItem[] = [
      {
        id: "act-1",
        user_id: "user-1",
        actor_name: "MGIDSS Administrator",
        action: "project.created",
        resource_type: "research_project",
        resource_id: "proj-1",
        details: null,
        created_at: "2026-12-04T06:00:00Z",
      },
    ];

    render(
      <ProjectWorkspace
        project={project}
        allGeographies={geos}
        activity={activity}
        onRefresh={async () => {}}
      />
    );

    expect(screen.getByText("Tansen Water Governance Study")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Overview" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Research Scope" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Geography" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Research Objectives" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Research Questions" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Topics" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Sources" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Data" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Activity History" })).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Geography" }));
    expect(screen.getByText("Tansen Municipality")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Activity History" }));
    expect(screen.getByText("project.created")).toBeInTheDocument();
  });
});
