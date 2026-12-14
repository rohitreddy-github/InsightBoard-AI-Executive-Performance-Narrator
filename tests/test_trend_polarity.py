from app.services.pipeline import build_report_pipeline


def _monthly_csv() -> bytes:
    rows = ["date,metric_name,value"]
    for month in range(1, 13):
        rows.append(f"2025-{month:02d}-01,orders,{400 + month * 10}")
        rows.append(f"2025-{month:02d}-01,cancellation_rate,{2 + month * 0.5}")
    return "\n".join(rows).encode()


def test_sparse_monthly_values_are_not_inflated_by_daily_fill() -> None:
    result = build_report_pipeline().generate_report(
        report_title="Monthly Review",
        csv_bytes=_monthly_csv(),
        source_name="monthly.csv",
        aggregation_granularity="monthly",
        missing_value_strategy="forward_fill",
    )
    orders = next(s for s in result.metric_snapshots if s.metric == "orders")
    assert orders.latest_value == 520
    assert orders.previous_value == 510
    assert orders.trend_direction == "up"


def test_rising_lower_is_better_metric_is_reported_as_pressure() -> None:
    result = build_report_pipeline().generate_report(
        report_title="Monthly Review",
        csv_bytes=_monthly_csv(),
        source_name="monthly.csv",
        aggregation_granularity="monthly",
        missing_value_strategy="forward_fill",
    )
    assert "Positive momentum is visible in orders." in result.executive_summary
    assert "Pressure is emerging in cancellation_rate." in result.executive_summary
