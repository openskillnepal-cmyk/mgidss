from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

GeographyEntityType = Literal[
    "country",
    "province_state",
    "district",
    "municipality_city",
    "ward",
    "neighborhood",
    "custom_area",
]


class GeographicBoundaryCreate(BaseModel):
    boundary_geojson: dict
    centroid_lat: float | None = Field(default=None, ge=-90, le=90)
    centroid_lon: float | None = Field(default=None, ge=-180, le=180)
    source_name: str | None = Field(default=None, max_length=255)


class GeographicBoundaryResponse(BaseModel):
    id: UUID
    geographic_entity_id: UUID
    boundary_geojson: dict
    centroid_lat: float | None = None
    centroid_lon: float | None = None
    source_name: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class GeographicEntityCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    entity_type: GeographyEntityType
    code: str | None = Field(default=None, max_length=64)
    country_code: str | None = Field(default=None, max_length=16)
    admin_level: int | None = Field(default=None, ge=0, le=10)
    parent_id: UUID | None = None
    is_custom: bool = False
    description: str | None = None
    metadata_json: dict | None = None


class GeographicEntityUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    entity_type: GeographyEntityType | None = None
    code: str | None = Field(default=None, max_length=64)
    country_code: str | None = Field(default=None, max_length=16)
    admin_level: int | None = Field(default=None, ge=0, le=10)
    parent_id: UUID | None = None
    is_custom: bool | None = None
    description: str | None = None
    metadata_json: dict | None = None


class GeographicEntityResponse(BaseModel):
    id: UUID
    name: str
    entity_type: str
    code: str | None = None
    country_code: str | None = None
    admin_level: int | None = None
    parent_id: UUID | None = None
    is_custom: bool
    description: str | None = None
    metadata_json: dict | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class GeographicRelationshipCreate(BaseModel):
    parent_entity_id: UUID
    child_entity_id: UUID
    relationship_type: str = Field(default="contains", min_length=1, max_length=64)


class GeographicRelationshipResponse(BaseModel):
    id: UUID
    parent_entity_id: UUID
    child_entity_id: UUID
    relationship_type: str
    created_at: datetime

    model_config = {"from_attributes": True}
