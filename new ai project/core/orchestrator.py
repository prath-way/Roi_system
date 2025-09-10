from __future__ import annotations

import csv
import json
import os
from typing import List, Dict, Any, Optional


class MultiAgentOrchestrator:
    """Runs multiple agents and aggregates their insights."""

    def __init__(self, agents: List["BaseAgent"], output_dir: str = "output") -> None:
        self.agents = agents
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def run_all(self) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        for agent in self.agents:
            try:
                result = agent.run()
            except Exception as exc:  # pragma: no cover - defensive guard
                result = {
                    "agent": getattr(agent, "name", agent.__class__.__name__),
                    "insight": f"Error during execution: {exc}",
                    "confidence": 0.0,
                }
            results.append(result)
        return results

    def pretty_print(self, results: List[Dict[str, Any]]) -> None:
        print("\n=== Multi-Agent ROI Insights ===")
        for item in results:
            agent_name = str(item.get("agent", "Unknown"))
            insight = str(item.get("insight", "No insight"))
            confidence = item.get("confidence")
            confidence_str = (
                f"{float(confidence):.2f}" if isinstance(confidence, (int, float)) else "N/A"
            )
            print(f"- [{agent_name}] confidence={confidence_str}\n  {insight}")
            # Optional structured fields (e.g., from LLM ROI agent)
            if "sentiment_avg" in item or "sentiment_records" in item:
                avg_str = (
                    f"{float(item['sentiment_avg']):.3f}" if isinstance(item.get("sentiment_avg"), (int, float)) else "N/A"
                )
                rec_str = str(item.get("sentiment_records", "N/A"))
                print(f"  sentiment_avg={avg_str} records={rec_str}")

    def save_json(self, results: List[Dict[str, Any]], filename: Optional[str] = None) -> str:
        """Save results to JSON file."""
        if filename is None:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"roi_insights_{timestamp}.json"
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        return filepath

    def save_csv(self, results: List[Dict[str, Any]], filename: Optional[str] = None) -> str:
        """Save results to CSV file."""
        if filename is None:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"roi_insights_{timestamp}.csv"
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["agent", "insight", "confidence", "sentiment_avg", "sentiment_records"])
            writer.writeheader()
            for result in results:
                row = {
                    "agent": result.get("agent", ""),
                    "insight": result.get("insight", ""),
                    "confidence": result.get("confidence", ""),
                    "sentiment_avg": result.get("sentiment_avg", ""),
                    "sentiment_records": result.get("sentiment_records", ""),
                }
                writer.writerow(row)
        return filepath

