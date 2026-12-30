"""CLI runner generating executive KPI and FTE-savings reports."""

import argparse
import json
from pathlib import Path

from .engine import OrderTicket, compute_fte_savings, evaluate_sla_portfolio, forecast_capacity


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Enterprise Workflow Automation KPI Report.")
    parser.add_argument("--input", required=True, help="Path to workflow JSON dataset.")
    args = parser.parse_args()
    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))

    fte = compute_fte_savings(**payload["automation_benchmark"])
    tickets = [OrderTicket(**t) for t in payload["tickets"]]
    sla = evaluate_sla_portfolio(tickets)
    cap = forecast_capacity(**payload["capacity_forecast"])

    print(json.dumps({"fte_impact": fte, "sla_portfolio": sla, "capacity_plan": cap}, indent=2))


if __name__ == "__main__":
    main()
