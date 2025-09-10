import os
import sys
from typing import Dict, Any


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.base import BaseAgent


class SustainabilityRoiAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(name="Sustainability ROI Agent")

    def run(self) -> Dict[str, Any]:
        return {
            "agent": self.name,
            "insight": "Green packaging increases LTV in eco segments; pilot in two regions.",
            "confidence": 0.69,
        }


if __name__ == "__main__":
    result = SustainabilityRoiAgent().run()
    print(result)

