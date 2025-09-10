import os
import sys
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import requests
from dataclasses import dataclass

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.base import BaseAgent


@dataclass
class NewsItem:
    title: str
    description: str
    url: str
    published_at: str
    source: str
    sentiment_score: Optional[float] = None


class RealTimeNewsAgent(BaseAgent):
    """Real-time financial news integration agent."""
    
    def __init__(self, api_keys: Optional[Dict[str, str]] = None) -> None:
        super().__init__(name="Real-time News & Sentiment Agent")
        
        # Import config here to avoid circular imports
        try:
            from config import Config
            self.api_keys = api_keys or Config.get_api_keys()
            self.news_query = Config.NEWS_QUERY
            self.max_articles = Config.MAX_NEWS_ARTICLES
        except ImportError:
            self.api_keys = api_keys or {}
            self.news_query = "finance OR markets OR stocks OR economy"
            self.max_articles = 15
            
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'MultiAgent-ROI-System/1.0'
        })
        
    def _get_newsapi_key(self) -> Optional[str]:
        """Get NewsAPI key from environment or config."""
        return self.api_keys.get('newsapi') or os.getenv('NEWSAPI_KEY')
    
    def _fetch_news_from_newsapi(self, query: str = "finance", max_articles: int = 20) -> List[NewsItem]:
        """Fetch news from NewsAPI (requires free API key)."""
        news_items = []
        api_key = self._get_newsapi_key()
        
        if not api_key:
            # Fallback to mock data if no API key
            return self._get_mock_news_data()
        
        try:
            url = "https://newsapi.org/v2/everything"
            params = {
                'q': query,
                'language': 'en',
                'sortBy': 'publishedAt',
                'pageSize': max_articles,
                'apiKey': api_key
            }
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if 'articles' in data:
                for article in data['articles']:
                    news_items.append(NewsItem(
                        title=article.get('title', ''),
                        description=article.get('description', ''),
                        url=article.get('url', ''),
                        published_at=article.get('publishedAt', ''),
                        source=article.get('source', {}).get('name', 'Unknown')
                    ))
                    
        except Exception as e:
            print(f"Error fetching news from NewsAPI: {e}")
            # Fallback to mock data
            return self._get_mock_news_data()
            
        return news_items
    
    def _get_mock_news_data(self) -> List[NewsItem]:
        """Generate mock news data for testing."""
        mock_news = [
            NewsItem(
                title="Tech Stocks Rally on Strong Earnings Reports",
                description="Major technology companies report better-than-expected quarterly results, driving market optimism.",
                url="https://example.com/tech-rally",
                published_at=datetime.now().isoformat(),
                source="Financial Times"
            ),
            NewsItem(
                title="Federal Reserve Signals Potential Rate Cut",
                description="Central bank officials hint at possible interest rate reduction in upcoming meetings.",
                url="https://example.com/fed-signals",
                published_at=datetime.now().isoformat(),
                source="Reuters"
            ),
            NewsItem(
                title="Oil Prices Surge on Supply Concerns",
                description="Crude oil prices jump 3% amid geopolitical tensions and supply chain disruptions.",
                url="https://example.com/oil-surge",
                published_at=datetime.now().isoformat(),
                source="Bloomberg"
            ),
            NewsItem(
                title="Cryptocurrency Market Shows Signs of Recovery",
                description="Bitcoin and other digital assets gain momentum as institutional adoption increases.",
                url="https://example.com/crypto-recovery",
                published_at=datetime.now().isoformat(),
                source="CoinDesk"
            ),
            NewsItem(
                title="Retail Sales Exceed Expectations",
                description="Consumer spending data shows stronger-than-anticipated growth in key sectors.",
                url="https://example.com/retail-sales",
                published_at=datetime.now().isoformat(),
                source="MarketWatch"
            )
        ]
        return mock_news
    
    def _analyze_sentiment(self, news_items: List[NewsItem]) -> Dict[str, Any]:
        """Analyze sentiment of news articles using simple keyword analysis."""
        if not news_items:
            return {'sentiment': 'neutral', 'confidence': 0.5, 'positive_count': 0, 'negative_count': 0}
        
        # Simple keyword-based sentiment analysis
        positive_keywords = [
            'rally', 'surge', 'gain', 'rise', 'up', 'positive', 'strong', 'growth',
            'profit', 'earnings', 'beat', 'exceed', 'recovery', 'optimistic'
        ]
        
        negative_keywords = [
            'fall', 'drop', 'decline', 'loss', 'down', 'negative', 'weak', 'concern',
            'risk', 'volatile', 'crash', 'bearish', 'recession', 'crisis'
        ]
        
        positive_count = 0
        negative_count = 0
        total_articles = len(news_items)
        
        for item in news_items:
            text = f"{item.title} {item.description}".lower()
            
            positive_matches = sum(1 for keyword in positive_keywords if keyword in text)
            negative_matches = sum(1 for keyword in negative_keywords if keyword in text)
            
            if positive_matches > negative_matches:
                positive_count += 1
                item.sentiment_score = 0.7
            elif negative_matches > positive_matches:
                negative_count += 1
                item.sentiment_score = 0.3
            else:
                item.sentiment_score = 0.5
        
        # Calculate overall sentiment
        positive_ratio = positive_count / total_articles if total_articles > 0 else 0.5
        
        if positive_ratio > 0.6:
            sentiment = 'positive'
            confidence = min(0.9, 0.5 + positive_ratio * 0.4)
        elif positive_ratio < 0.4:
            sentiment = 'negative'
            confidence = min(0.9, 0.5 + (1 - positive_ratio) * 0.4)
        else:
            sentiment = 'neutral'
            confidence = 0.5
            
        return {
            'sentiment': sentiment,
            'confidence': confidence,
            'positive_count': positive_count,
            'negative_count': negative_count,
            'total_articles': total_articles,
            'positive_ratio': positive_ratio
        }
    
    def _get_market_impact_analysis(self, sentiment_analysis: Dict[str, Any]) -> str:
        """Generate market impact analysis based on news sentiment."""
        sentiment = sentiment_analysis['sentiment']
        confidence = sentiment_analysis['confidence']
        
        if sentiment == 'positive' and confidence > 0.7:
            return "Strong positive news sentiment suggests bullish market conditions."
        elif sentiment == 'positive':
            return "Moderate positive news sentiment indicates cautious optimism."
        elif sentiment == 'negative' and confidence > 0.7:
            return "Strong negative news sentiment suggests bearish market conditions."
        elif sentiment == 'negative':
            return "Moderate negative news sentiment indicates market caution."
        else:
            return "Mixed news sentiment suggests neutral market conditions."
    
    def run(self) -> Dict[str, Any]:
        """Execute the news agent and return insights."""
        
        try:
            # Fetch recent financial news
            news_items = self._fetch_news_from_newsapi(self.news_query, self.max_articles)
            
            # Analyze sentiment
            sentiment_analysis = self._analyze_sentiment(news_items)
            
            # Generate market impact analysis
            market_impact = self._get_market_impact_analysis(sentiment_analysis)
            
            # Create insight
            insight_parts = [
                f"Analyzed {sentiment_analysis['total_articles']} recent financial news articles.",
                f"Sentiment: {sentiment_analysis['sentiment']} (confidence: {sentiment_analysis['confidence']:.2f}).",
                market_impact
            ]
            
            if sentiment_analysis['positive_count'] > 0:
                insight_parts.append(f"Positive articles: {sentiment_analysis['positive_count']}")
            if sentiment_analysis['negative_count'] > 0:
                insight_parts.append(f"Negative articles: {sentiment_analysis['negative_count']}")
            
            insight = " ".join(insight_parts)
            
            # Prepare response
            result = {
                "agent": self.name,
                "insight": insight,
                "confidence": sentiment_analysis['confidence'],
                "news_data": [
                    {
                        "title": item.title,
                        "description": item.description,
                        "url": item.url,
                        "published_at": item.published_at,
                        "source": item.source,
                        "sentiment_score": item.sentiment_score
                    }
                    for item in news_items
                ],
                "sentiment_analysis": sentiment_analysis,
                "data_timestamp": datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            return {
                "agent": self.name,
                "insight": f"Error analyzing news data: {str(e)}",
                "confidence": 0.0,
                "error": str(e)
            }


def main() -> None:
    """Test the news agent."""
    agent = RealTimeNewsAgent()
    result = agent.run()
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
