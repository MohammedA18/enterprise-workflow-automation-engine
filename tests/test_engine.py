"""Unit tests for enterprise workflow automation, FTE savings, and SLA engine."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from workflow_engine.engine import OrderTicket, compute_fte_savings, evaluate_sla_portfolio, forecast_capacity


class TestWorkflowEngine(unittest.TestCase):
    def test_fte_savings_2_4(self) -> None:
        res = compute_fte_savings(
            monthly_orders=1280,
            manual_minutes_per_order=24.0,
            automated_minutes_per_order=6.0,
            monthly_fte_hours=160.0,
        )
        self.assertEqual(res["monthly_hours_saved"], 384.0)
        self.assertEqual(res["ftes_saved"], 2.4)
        self.assertEqual(res["efficiency_gain_percent"], 75.0)

    def test_sla_portfolio_zero_backlog(self) -> None:
        tickets = [
            OrderTicket("T1", "Accenture-Client", "NA", "CLOSED", 24.0, 12.0, True),
            OrderTicket("T2", "HCLTech-Client", "EMEA", "IN_QA", 24.0, 21.0, True),
        ]
        summary = evaluate_sla_portfolio(tickets)
        self.assertEqual(summary["backlog_count"], 0)
        self.assertEqual(summary["sla_compliance_rate"], 1.0)
        self.assertEqual(summary["at_risk_ids"], ["T2"])

    def test_capacity_forecast(self) -> None:
        plan = forecast_capacity(projected_orders=1500, automated_minutes_per_order=6.0)
        self.assertEqual(plan["required_workload_hours"], 150.0)
        self.assertEqual(plan["required_analysts"], 2)


if __name__ == "__main__":
    unittest.main()
