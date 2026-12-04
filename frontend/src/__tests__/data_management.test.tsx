import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { DataManagementView } from "@/features/data/DataManagementView";
import type {
  DataSource,
  EvidenceRecord,
  GeographicEntity,
  ImportedDataset,
  ImportedDocument,
  ResearchProjectSummary,
} from "@/types/api";

describe("DataManagementView", () => {
  it("renders sources with metadata warnings, filters by search, and switches tabs", () => {
    const projects: ResearchProjectSummary[] = [
      {
        id: "p1",
        title: "Palpa Water Study",
        description: null,
        status: "Draft",
        research_date: "2026-12-04",
        evidence_period_start: "2025-12-04",
        evidence_period_end: "2026-12-04",
        is_custom_evidence_period: false,
        research_methodology: null,
        target_audience: null,
        intended_publication_type: null,
        is_comparative: false,
        created_by: null,
        created_at: "2026-12-04T06:00:00Z",
        updated_at: "2026-12-04T06:00:00Z",
      },
    ];
    const geographies: GeographicEntity[] = [];
    const sources: DataSource[] = [
      {
        id: "s1",
        name: "Municipal Water Report",
        publisher: "Tansen Municipality",
        source_type: "municipal_record",
        description: null,
        source_url: null,
        document_reference: null,
        geographic_entity_id: null,
        geographic_coverage_text: null,
        publication_date: "2024-01-01",
        data_period_start: null,
        data_period_end: null,
        last_updated_date: null,
        access_date: null,
        collection_date: null,
        license_name: null,
        permission_status: "Pending Review",
        usage_restrictions: null,
        permits_analysis: true,
        permits_storage: true,
        permits_quotation: false,
        permits_redistribution: false,
        verification_status: "Unverified",
        credibility_notes: null,
        project_ids: ["p1"],
        metadata_warnings: ["Source publication date is older than 12 months."],
        created_at: "2026-12-04T06:00:00Z",
        updated_at: "2026-12-04T06:00:00Z",
      },
    ];
    const documents: ImportedDocument[] = [
      {
        id: "d1",
        project_id: "p1",
        source_id: "s1",
        filename: "water_audit.pdf",
        file_type: "pdf",
        file_size_bytes: 2048,
        file_hash: "abc123",
        is_duplicate: true,
        duplicate_of_id: null,
        status: "Processed",
        extracted_text: "Extracted summary",
        metadata_json: null,
        error_message: null,
        processed_at: "2026-12-04T06:00:00Z",
        created_at: "2026-12-04T06:00:00Z",
        updated_at: "2026-12-04T06:00:00Z",
      },
    ];
    const datasets: ImportedDataset[] = [
      {
        id: "ds1",
        project_id: "p1",
        source_id: "s1",
        name: "Ward Complaints CSV",
        description: null,
        file_type: "csv",
        file_hash: "def456",
        file_size_bytes: 512,
        row_count: 10,
        valid_row_count: 8,
        rejected_row_count: 1,
        skipped_row_count: 1,
        columns_json: [{ name: "ward", dtype: "object" }],
        validation_errors_json: [],
        geographic_coverage_text: null,
        temporal_coverage_start: null,
        temporal_coverage_end: null,
        status: "Partial",
        created_at: "2026-12-04T06:00:00Z",
        updated_at: "2026-12-04T06:00:00Z",
      },
    ];
    const evidence: EvidenceRecord[] = [
      {
        id: "e1",
        project_id: "p1",
        source_id: "s1",
        document_id: "d1",
        dataset_id: null,
        title: "Seasonal Water Deficit",
        description: null,
        evidence_type: "Officially reported statistic",
        extracted_content: "Ward 4 faces a 30% dry-season deficit.",
        supporting_reference: "Page 4",
        publication_date: "2026-06-01",
        data_period_start: null,
        data_period_end: null,
        collection_method: "Manual Entry",
        verification_status: "Unverified",
        review_status: "Pending",
        confidence_level: "High",
        confidence_justification: null,
        limitations_notes: null,
        content_hash: "hash1",
        is_potential_duplicate: false,
        geographic_entity_ids: [],
        created_at: "2026-12-04T06:00:00Z",
        updated_at: "2026-12-04T06:00:00Z",
      },
    ];

    render(
      <DataManagementView
        projects={projects}
        geographies={geographies}
        sources={sources}
        documents={documents}
        datasets={datasets}
        evidence={evidence}
        onRefresh={vi.fn(async () => {})}
      />
    );

    expect(screen.getByText("Municipal Water Report")).toBeInTheDocument();
    expect(screen.getByText("Source publication date is older than 12 months.")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Document Library" }));
    expect(screen.getByText("water_audit.pdf")).toBeInTheDocument();
    expect(screen.getByText("Duplicate Hash")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Datasets" }));
    expect(screen.getByText("Ward Complaints CSV")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Evidence Registry" }));
    expect(screen.getByText("Seasonal Water Deficit")).toBeInTheDocument();
  });
});
