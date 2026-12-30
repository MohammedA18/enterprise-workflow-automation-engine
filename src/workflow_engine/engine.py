"""Core workflow automation, SLA lifecycle tracking, and FTE savings calculations."""

from dataclasses import dataclass
from math import ceil
from typing import Dict, List


@dataclass(frozen=True)
class OrderTicket:
    """Enterprise wireline/VoIP or implementation lifecycle order ticket."""

    ticket_id: str
    account: str
    region: str
    stage: str
    sla_hours: float
    elapsed_hours: float
    completed_on_time: bool


def compute_fte_savings(
    monthly_orders: int,
    manual_minutes_per_order: float,
    automated_minutes_per_order: float,
    monthly_fte_hours: float = 160.0,
) -> Dict[str, float]:
    """Calculate monthly hours saved and equivalent FTE capacity unlocked."""
    if monthly_orders < 0 or manual_minutes_per_order < 0 or automated_minutes_per_order < 0:
        raise ValueError("Order counts and handling times must be non-negative.")
    if monthly_fte_hours <= 0:
        raise ValueError("monthly_fte_hours must be positive.")

    saved_minutes_per_order = max(0.0, manual_minutes_per_order - automated_minutes_per_order)
    total_hours_saved = (monthly_orders * saved_minutes_per_order) / 60.0
    fte_saved = total_hours_saved / monthly_fte_hours
    efficiency_gain_pct = (
        (saved_minutes_per_order / manual_minutes_per_order) * 100.0
        if manual_minutes_per_order > 0
        else 0.0
    )
    return {
        "monthly_hours_saved": round(total_hours_saved, 2),
        "ftes_saved": round(fte_saved, 2),
        "efficiency_gain_percent": round(efficiency_gain_pct, 2),
    }


def evaluate_sla_portfolio(tickets: List[OrderTicket]) -> Dict[str, object]:
    """Assess SLA compliance, backlog count, and at-risk active orders."""
    if not tickets:
        return {"total_tickets": 0, "sla_compliance_rate": 1.0, "backlog_count": 0, "at_risk_ids": []}

    at_risk_ids = [
        t.ticket_id
        for t in tickets
        if t.stage != "CLOSED" and t.elapsed_hours >= 0.8 * t.sla_hours
    ]
    backlog_count = sum(1 for t in tickets if t.stage != "CLOSED" and t.elapsed_hours > t.sla_hours)
    on_time = sum(1 for t in tickets if t.completed_on_time)
    return {
        "total_tickets": len(tickets),
        "on_time_count": on_time,
        "sla_compliance_rate": round(on_time / len(tickets), 4),
        "backlog_count": backlog_count,
        "at_risk_ids": at_risk_ids,
    }


def forecast_capacity(
    projected_orders: int,
    automated_minutes_per_order: float,
    hours_per_analyst_per_month: float = 160.0,
    utilization_target: float = 0.85,
) -> Dict[str, float]:
    """Forecast required analyst headcount to sustain 100% ETA compliance."""
    if utilization_target <= 0 or utilization_target > 1.0:
        raise ValueError("utilization_target must be in (0, 1].")
    required_hours = (projected_orders * automated_minutes_per_order) / 60.0
    effective_hours_per_analyst = hours_per_analyst_per_month * utilization_target
    required_analysts = ceil(required_hours / effective_hours_per_analyst) if required_hours > 0 else 0
    return {
        "required_workload_hours": round(required_hours, 2),
        "required_analysts": required_analysts,
    }
