"""Strict numerical response contracts shared by application adapters."""

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat


class ResultModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class NetworkMetrics(ResultModel):
    scc_fraction: FiniteFloat
    scc_count: int = Field(ge=0)
    wcc_fraction: FiniteFloat
    wcc_count: int = Field(ge=0)
    efficiency_ratio: FiniteFloat
    efficiency_loss: FiniteFloat
    od_reachable: FiniteFloat
    od_count: int = Field(ge=1)
    od_surviving: int = Field(ge=0)
    od_lost: int = Field(ge=0)
    lost_closed_endpoint_pairs: int = Field(ge=0)
    lost_surviving_endpoint_pairs: int = Field(ge=0)
    detour_median: FiniteFloat | None
    detour_p90: FiniteFloat | None


class FacilityMetrics(ResultModel):
    facility_count: int = Field(ge=0)
    origin_count: int = Field(ge=1)
    reachable_origins: int | None
    reachable_fraction: FiniteFloat | None
    distance_median_m: FiniteFloat | None
    baseline_reachable_origins: int | None
    unavailable_reason: str | None


class ScenarioResult(ResultModel):
    scenario_fingerprint: str
    dataset_fingerprint: str
    panel_fingerprint: str
    engine_fingerprint: str
    dataset_version: str
    panel_version: str
    area_id: str
    closure: dict[str, str]
    baseline: NetworkMetrics
    metrics: NetworkMetrics
    facilities: dict[str, FacilityMetrics]
    warnings: list[str]
    cache_hit: bool
    calculation_seconds: FiniteFloat = Field(ge=0)
