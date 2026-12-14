from datetime import date, datetime
from typing import Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, FiniteFloat, StringConstraints
from typing_extensions import Annotated


class HealthResponse(BaseModel):
    status: str


MetricName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
TimeAggregation = Literal["weekly", "monthly"]
MissingValueStrategy = Literal["drop", "forward_fill", "interpolate"]


class KPIRecordInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    date: str | date
    metric_name: MetricName
    value: FiniteFloat | None = None


class CSVColumnContract(BaseModel):
    name: str
    data_type: str
    required: bool
    description: str


class InputDataContract(BaseModel):
    format: Literal["long"]
    description: str
    required_columns: list[CSVColumnContract]
    allowed_columns: list[str]
    example_row: KPIRecordInput
    validation_rules: list[str]


class WorkflowStage(BaseModel):
    step: int
    name: str
    input_artifacts: list[str]
    output_artifacts: list[str]
    purpose: str


class WorkflowDefinition(BaseModel):
    name: str
    stages: list[WorkflowStage]


class PreprocessingSummary(BaseModel):
    aggregation_granularity: TimeAggregation
    missing_value_strategy: MissingValueStrategy
    rows_received: int
    exact_duplicate_rows_removed: int
    date_metric_duplicates_collapsed: int
    missing_values_detected: int
    missing_values_imputed: int
    output_periods_generated: int


class MetricSnapshot(BaseModel):
    metric: str
    latest_value: float
    previous_value: float | None = None
    absolute_change: float | None = None
    percent_change: float | None = None
    mean_value: float
    min_value: float
    max_value: float
    trend_direction: Literal["up", "down", "flat"]


class AnomalyDataPoint(BaseModel):
    date: date
    value: float
    rolling_mean: float
    rolling_std: float
    zscore: float
    deviation_percent: float


class AnomalyInsight(BaseModel):
    metric: str
    severity: Literal["low", "medium", "high"]
    latest_value: float
    baseline_value: float
    reason: str
    anomalous_points: list[AnomalyDataPoint] = Field(default_factory=list)


class ChartExplanation(BaseModel):
    source: Literal["heuristic", "multimodal-placeholder"]
    summary: str


class TrendExplanation(BaseModel):
    """Explanation of metric trend contradictions and mean vs latest gaps."""
    brief: str  # e.g., "Latest rebounded 15% above average"
    mean_vs_latest_gap: float  # Percent difference between latest and mean
    reason: str  # Detailed explanation of the gap
    regime_shift: bool = False  # Whether a regime shift was detected


class CorrelationPair(BaseModel):
    """A correlation relationship between two metrics."""
    metric_a: str
    metric_b: str
    correlation_strength: float  # -1.0 to 1.0 (Pearson correlation)
    relationship_type: Literal["positive", "negative"]  # "positive" or "negative"
    lag_periods: int = 0  # 0 if concurrent, >0 if metric_a leads, <0 if metric_a lags
    interpretation: str  # Human-readable description of the relationship


class CorrelationInsight(BaseModel):
    """Aggregated correlation analysis results."""
    pairs: list[CorrelationPair]  # Strong correlation pairs (>0.7 or <-0.7)
    dominant_drivers: list[str]  # Metrics that correlate with many others
    counter_indicators: list[CorrelationPair]  # Negative correlations


class NarrativeSections(BaseModel):
    summary: str
    trend_narrative: list[str] = Field(default_factory=list)
    anomaly_commentary: list[str] = Field(default_factory=list)
    recommended_actions: list[str] = Field(default_factory=list)


class LLMNarrativeResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    executive_summary: str = Field(
        validation_alias=AliasChoices("executive_summary", "summary"),
    )
    trend_analysis: list[str] = Field(
        validation_alias=AliasChoices("trend_analysis", "trend_narrative"),
    )
    anomaly_explanation: list[str] = Field(
        validation_alias=AliasChoices("anomaly_explanation", "anomaly_commentary"),
    )
    action_items: list[str] = Field(
        validation_alias=AliasChoices("action_items", "recommended_actions"),
    )

    def to_narrative_sections(self) -> NarrativeSections:
        return NarrativeSections(
            summary=self.executive_summary,
            trend_narrative=self.trend_analysis,
            anomaly_commentary=self.anomaly_explanation,
            recommended_actions=self.action_items,
        )


class ReportResponse(BaseModel):
    report_title: str
    generated_at: datetime
    source_name: str
    records_analyzed: int
    periods_analyzed: int
    date_column: str | None = None
    preprocessing_summary: PreprocessingSummary
    metric_snapshots: list[MetricSnapshot]
    executive_summary: str
    trend_narrative: list[str]
    anomaly_commentary: list[str]
    chart_explanation: ChartExplanation
    chart_base64: str | None = None
    chart_mime_type: str | None = None
    recommended_actions: list[str]
