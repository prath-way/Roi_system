import os
import sys
from typing import Dict, Any


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.base import BaseAgent


class MarketForecastAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(name="Market Forecast Agent")

    def run(self) -> Dict[str, Any]:
        return {
            "agent": self.name,
            "insight": "Demand expected to rise 5-8% next quarter; monitor seasonal uplift.",
            "confidence": 0.72,
        }


if __name__ == "__main__":
    result = MarketForecastAgent().run()
    print(result)

