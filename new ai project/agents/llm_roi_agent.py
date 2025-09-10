import argparse
import csv
import os
import sys
from typing import Dict, Any, Optional


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.base import BaseAgent


class LlmRoiAgent(BaseAgent):
    def __init__(self, data_path: Optional[str] = None) -> None:
        super().__init__(name="LLM + External Knowledge ROI Agent")
        self.data_path = data_path

    def _summarize_csv_rows(self, path: str) -> str:
        try:
            with open(path, "r", newline="", encoding="utf-8") as fh:
                reader = csv.reader(fh)
                row_count = sum(1 for _ in reader)
            if row_count <= 1:
                return "Dataset is empty or header-only."
            return f"Ingested {row_count - 1} rows of external data."
        except FileNotFoundError:
            return "Data file not found; proceeding with prior knowledge only."
        except Exception as exc:  # pragma: no cover - defensive
            return f"Encountered error reading data: {exc}"

    def run(self) -> Dict[str, Any]:
        data_note = None
        sentiment_msg = None
        sentiment_avg: Optional[float] = None
        sentiment_records: Optional[int] = None
        if self.data_path:
            data_note = self._summarize_csv_rows(self.data_path)
            # Optional pandas + VADER sentiment if available
            try:
                import pandas as pd  # type: ignore
                import nltk  # type: ignore
                from nltk.sentiment import SentimentIntensityAnalyzer  # type: ignore

                try:
                    nltk.data.find('sentiment/vader_lexicon.zip')
                except LookupError:
                    nltk.download('vader_lexicon', quiet=True)

                df = pd.read_csv(self.data_path)
                text_col = None
                for candidate in ("text", "headline", "news", "content", "summary"):
                    if candidate in df.columns:
                        text_col = candidate
                        break
                if text_col is not None and not df.empty:
                    sia = SentimentIntensityAnalyzer()
                    scores = df[text_col].astype(str).apply(lambda t: sia.polarity_scores(t).get("compound", 0.0))
                    avg = float(scores.mean()) if len(scores) else 0.0
                    sentiment_avg = avg
                    sentiment_records = int(len(scores))
                    sentiment_msg = f"Average sentiment={avg:.3f} from {len(scores)} records."
            except Exception:
                sentiment_msg = None

        base = "Sentiment trends and market cues favor a conservative scale-up; monitor signals weekly."
        parts = [base]
        if data_note:
            parts.append(data_note)
        if sentiment_msg:
            parts.append(sentiment_msg)
        insight = " ".join(parts)
        confidence = 0.74
        if sentiment_msg:
            confidence = 0.76

        payload: Dict[str, Any] = {"agent": self.name, "insight": insight, "confidence": confidence}
        if sentiment_avg is not None:
            payload["sentiment_avg"] = sentiment_avg
        if sentiment_records is not None:
            payload["sentiment_records"] = sentiment_records
        return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Run LLM ROI Agent")
    parser.add_argument("--data", dest="data", default=None, help="Path to CSV data file")
    args = parser.parse_args()

    agent = LlmRoiAgent(data_path=args.data)
    result = agent.run()
    print(result)


if __name__ == "__main__":
    main()

