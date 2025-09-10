import os
import sys
from typing import Dict, Any


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.base import BaseAgent


class FinanceOptimizerAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(name="Finance Optimization Agent")

    def run(self) -> Dict[str, Any]:
        return {
            "agent": self.name,
            "insight": "Allocate +10% to high-ROI channels; reassign underperforming spend to experiments.",
            "confidence": 0.81,
        }


if __name__ == "__main__":
    result = FinanceOptimizerAgent().run()
    print(result)

