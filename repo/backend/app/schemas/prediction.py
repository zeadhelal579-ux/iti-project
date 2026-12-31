"""Public request and response schemas for the listing-price API."""
from typing import Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator, model_validator

Furnishing = Literal["Furnished", "Semi-Furnished", "Unfurnished"]
Transaction = Literal["New Property", "Resale"]
Ownership = Literal["Freehold", "Leasehold", "Co-operative Society", "Power Of Attorney"]
# Exact strings from the dataset (note the odd spacing in "South -West").
Facing = Literal["East", "West", "North", "South", "North - East", "North - West", "South - East", "South -West"]


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")  # unknown field -> 422 (catches typos)

    location: str = Field(min_length=1, max_length=100)
    area_sqft: float = Field(ge=50, le=50_000, validation_alias=AliasChoices("area_sqft", "carpet_area_sqft"))
    area_type: Literal["carpet", "super"] = "carpet"
    bedroom_count: int | None = Field(default=None, ge=0, le=10)
    floor_num: int = Field(ge=-1, le=100)
    total_floors: int | None = Field(default=None, ge=1, le=150)
    bathroom: int = Field(ge=0, le=10)
    balcony: int | None = Field(ge=0, le=10)
    furnishing: Furnishing
    transaction: Transaction
    ownership: Ownership
    facing: Facing

    @field_validator("location", mode="before")
    @classmethod
    def _clean_location(cls, v):
        # "Thane " -> "thane" so a casing difference never silently becomes "other"
        return v.strip().lower() if isinstance(v, str) else v

    @model_validator(mode="after")
    def check_floor(self):
        if self.total_floors is not None and self.floor_num > self.total_floors:
            raise ValueError("Floor number cannot exceed the total floors")
        return self


class PredictionResponse(BaseModel):
    predicted_price: float


class LocationsResponse(BaseModel):
    locations: list[str]


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
