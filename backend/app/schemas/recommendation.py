from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field
from app.schemas.video import VideoResponse


ControllerMode = Literal["qh", "none", "fixed", "h", "fixed_ref", "h_ref", "mean_q"]


class UserSignalSchema(BaseModel):
    q_value: float
    h_value: float
    window_size: int
    effective_history_count: int
    recent_skip_severities: List[float]
    recent_categories: List[int]
    is_cold_start: bool


class ControllerSchema(BaseModel):
    controller_type: str
    q_value: float
    h_value: float
    g_value: float
    gamma: float
    formula: str
    explanation: str


class RecommendedVideoItem(BaseModel):
    rank: int
    video: VideoResponse
    cf_score: float
    hybrid_score: float
    popularity_score: float
    relevance_score: float
    category_penalty: float
    gamma: float
    final_score: float
    reason: str


class RecommendationBatchResponse(BaseModel):
    batch_id: str
    algorithm_version: str
    controller: ControllerSchema
    signals: UserSignalSchema
    candidate_pool_size: int
    intra_list_diversity: float
    unique_categories: int
    generated_at: datetime
    data_source_label: str = "live_demonstration_catalog"
    items: List[RecommendedVideoItem]


class NextRecommendationRequest(BaseModel):
    controller_type: Optional[ControllerMode] = None
    fixed_gamma: Optional[float] = Field(None, ge=0.0, le=1.0)


class UserBehaviorSummary(BaseModel):
    data_source_label: str = "live_application_statistics"
    total_consumption_events: int
    total_skips: int
    total_completions: int
    total_likes: int
    skip_rate: float
    average_watch_ratio: float
    average_watch_duration_ms: float
    signals: UserSignalSchema
    category_distribution: List[Dict[str, Any]]
    recent_interactions: List[Dict[str, Any]]


class ComparisonMethodResult(BaseModel):
    method_key: str
    label: str
    controller: ControllerSchema
    intra_list_diversity: float
    unique_categories: int
    items: List[RecommendedVideoItem]


class ComparisonResponse(BaseModel):
    snapshot_id: str
    data_source_label: str = "controlled_live_comparison_same_candidate_pool"
    candidate_pool_size: int
    default_controller: str
    signals: UserSignalSchema
    methods: List[ComparisonMethodResult]
