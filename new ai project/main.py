import argparse
import os
import sys
from typing import List, Dict, Any


PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def _ensure_import_path() -> None:
    agents_dir = os.path.join(PROJECT_ROOT, "agents")
    if agents_dir not in sys.path:
        sys.path.insert(0, agents_dir)


def _build_agents() -> List["BaseAgent"]:
    from agents.risk_analyzer import RiskAnalyzerAgent
    from agents.market_forecast import MarketForecastAgent
    from agents.finance_optimizer import FinanceOptimizerAgent
    from agents.sustainability_roi import SustainabilityRoiAgent
    from agents.llm_roi_agent import LlmRoiAgent
    from agents.self_learning_roi import SelfLearningRoiAgent
    from agents.auto_budget_allocator import AutoBudgetAllocatorAgent
    from agents.xai_roi_agent import XaiRoiAgent
    from agents.financial_data_agent import FinancialDataAgent
    from agents.real_time_news_agent import RealTimeNewsAgent
    from agents.roi_calculator_agent import RoiCalculatorAgent
    from agents.chatbot_agent import InvestmentChatbotAgent

    agents = [
        RiskAnalyzerAgent(),
        MarketForecastAgent(),
        FinanceOptimizerAgent(),
        SustainabilityRoiAgent(),
        LlmRoiAgent(data_path=os.path.join(PROJECT_ROOT, "data", "market_news.csv")),
        SelfLearningRoiAgent(),
        AutoBudgetAllocatorAgent(),
        XaiRoiAgent(),
    ]

    # Add ROI Calculator Agent
    agents.append(RoiCalculatorAgent())

    # Add Financial Data Agent
    agents.append(FinancialDataAgent())

    # Add Real-time News Agent
    agents.append(RealTimeNewsAgent())

    # Add Investment Chatbot Agent
    agents.append(InvestmentChatbotAgent())

    return agents


def run_ecosystem(output_format: str = "console", output_dir: str = "output") -> List[Dict[str, Any]]:
    from core.orchestrator import MultiAgentOrchestrator

    agents = _build_agents()
    orchestrator = MultiAgentOrchestrator(agents=agents, output_dir=output_dir)
    results = orchestrator.run_all()

    if output_format == "console":
        orchestrator.pretty_print(results)
    elif output_format == "json":
        filepath = orchestrator.save_json(results)
        print(f"\nResults saved to: {filepath}")
    elif output_format == "csv":
        filepath = orchestrator.save_csv(results)
        print(f"\nResults saved to: {filepath}")
    elif output_format == "all":
        orchestrator.pretty_print(results)
        json_path = orchestrator.save_json(results)
        csv_path = orchestrator.save_csv(results)
        print(f"\nResults also saved to: {json_path} and {csv_path}")

    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-Agent ROI Optimization Ecosystem")
    parser.add_argument(
        "--output",
        choices=["console", "json", "csv", "all"],
        default="console",
        help="Output format (default: console)"
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="Output directory for files (default: output)"
    )
    args = parser.parse_args()

    _ensure_import_path()
    run_ecosystem(output_format=args.output, output_dir=args.output_dir)


if __name__ == "__main__":
    main()

