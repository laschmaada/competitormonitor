import json
import os
from datetime import datetime
from agents.orchestrator import OrchestratorAgent

def run_monitor(competitors: list) -> list:
    """
    Main entry point for the competitor monitoring pipeline.
    
    Args:
        competitors: list of dicts with keys:
                     name, website, blog, landing_page
    Returns:
        list of competitor result dicts sorted by urgency
    """
    if not competitors:
        print("[Pipeline] No competitors provided")
        return []

    print(f"[Pipeline] Starting monitor for {len(competitors)} competitor(s)")

    orchestrator = OrchestratorAgent()
    results = orchestrator.run(competitors)

    # Save report to output folder
    os.makedirs("output", exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    report_path = f"output/report_{timestamp}.json"

    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, default=str)

    print(f"[Pipeline] Report saved to {report_path}")
    return results


if __name__ == "__main__":
    # Test with one competitor
    test_competitors = [
        {
            "name": "Hollard Insurance",
            "website": "https://www.hollard.co.za",
            "blog": "https://www.hollard.co.za/blog",
            "landing_page": "https://www.hollard.co.za"
        }
    ]
    results = run_monitor(test_competitors)
    for r in results:
        print(f"\nCompetitor: {r.get('competitor_name')}")
        print(f"Urgency: {r.get('urgency')}")
        print(f"Change: {r.get('diff_summary', {}).get('headline_change', 'N/A')}")
