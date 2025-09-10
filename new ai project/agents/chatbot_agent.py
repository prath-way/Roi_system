import os
import sys
import json
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
import re
from dataclasses import dataclass

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.base import BaseAgent


@dataclass
class ChatMessage:
    """Chat message structure."""
    user_id: str
    message: str
    timestamp: datetime
    message_type: str = "user"  # user, bot, system
    context: Optional[Dict[str, Any]] = None


class InvestmentChatbotAgent(BaseAgent):
    """AI-powered investment chatbot for ROI analysis and financial advice."""
    
    def __init__(self) -> None:
        super().__init__(name="Investment Chatbot & Financial Advisor")
        
        # Knowledge base for investment concepts
        self.investment_knowledge = {
            "risk_metrics": {
                "beta": {
                    "description": "Beta measures how much a stock moves relative to the market. Beta > 1 means more volatile than market, < 1 means less volatile.",
                    "interpretation": "High beta (>1.2) = high risk, Low beta (<0.8) = defensive",
                    "formula": "Beta = Covariance(Stock, Market) / Variance(Market)"
                },
                "sharpe_ratio": {
                    "description": "Sharpe ratio measures risk-adjusted returns. Higher is better.",
                    "interpretation": ">1.0 = excellent, 0.5-1.0 = good, <0.5 = poor",
                    "formula": "Sharpe = (Return - Risk-free rate) / Volatility"
                },
                "var": {
                    "description": "Value at Risk (VaR) shows maximum expected loss with confidence level.",
                    "interpretation": "VaR 95% = 3% means 95% chance of losing no more than 3%",
                    "formula": "VaR = Percentile of returns distribution"
                },
                "sortino_ratio": {
                    "description": "Sortino ratio measures downside risk-adjusted returns.",
                    "interpretation": "Better than Sharpe for asymmetric risk profiles",
                    "formula": "Sortino = (Return - Risk-free rate) / Downside Deviation"
                },
                "jensen_alpha": {
                    "description": "Jensen's Alpha measures excess return vs expected return.",
                    "interpretation": "Positive = outperforming, Negative = underperforming",
                    "formula": "Alpha = Actual Return - Expected Return (CAPM)"
                }
            },
            "investment_strategies": {
                "conservative": "Low risk, stable returns, focus on bonds and dividend stocks",
                "moderate": "Balanced approach, mix of stocks and bonds",
                "aggressive": "High risk, high return, focus on growth stocks and alternatives",
                "value_investing": "Buy undervalued stocks with strong fundamentals",
                "growth_investing": "Invest in companies with high growth potential",
                "dividend_investing": "Focus on stocks with consistent dividend payments"
            },
            "portfolio_management": {
                "diversification": "Spread risk across different assets, sectors, and geographies",
                "rebalancing": "Periodically adjust portfolio to maintain target allocations",
                "dollar_cost_averaging": "Invest fixed amounts regularly regardless of market conditions",
                "risk_management": "Use stop-losses, position sizing, and risk limits"
            }
        }
        
        # Common investment questions and responses
        self.faq_responses = {
            "what is roi": "ROI (Return on Investment) measures the efficiency of an investment. It's calculated as (Current Value - Initial Investment) / Initial Investment × 100%.",
            "how to calculate risk": "Risk can be measured using metrics like volatility, beta, VaR, and maximum drawdown. Our system calculates 15+ risk metrics automatically.",
            "what is a good sharpe ratio": "A Sharpe ratio above 1.0 is considered good, above 1.5 is excellent. It measures risk-adjusted returns.",
            "how to diversify portfolio": "Diversify across different asset classes (stocks, bonds, real estate), sectors, and geographies to reduce risk.",
            "when to sell stocks": "Consider selling when: fundamentals deteriorate, you reach your target price, or you need to rebalance your portfolio.",
            "what is beta": "Beta measures stock volatility relative to the market. Beta > 1 = more volatile, < 1 = less volatile than market.",
            "how to start investing": "Start with a clear goal, assess your risk tolerance, create a diversified portfolio, and invest regularly.",
            "what is value investing": "Value investing means buying stocks that appear undervalued based on fundamental analysis.",
            "risk vs return": "Generally, higher potential returns come with higher risk. Diversification helps manage this trade-off."
        }
        
        # Investment recommendations based on risk profiles
        self.risk_recommendations = {
            "conservative": {
                "allocation": "60% bonds, 30% large-cap stocks, 10% cash",
                "focus": "Capital preservation and steady income",
                "suggestions": ["Treasury bonds", "Blue-chip dividend stocks", "Investment-grade corporate bonds"]
            },
            "moderate": {
                "allocation": "40% stocks, 40% bonds, 20% alternatives",
                "focus": "Balanced growth and income",
                "suggestions": ["S&P 500 index funds", "Municipal bonds", "Real estate investment trusts"]
            },
            "aggressive": {
                "allocation": "70% stocks, 20% alternatives, 10% bonds",
                "focus": "Maximum growth potential",
                "suggestions": ["Growth stocks", "Small-cap funds", "International equities", "Commodities"]
            }
        }
    
    def _extract_keywords(self, message: str) -> List[str]:
        """Extract relevant keywords from user message."""
        message_lower = message.lower()
        keywords = []
        
        # Risk metrics keywords
        risk_terms = ["beta", "sharpe", "var", "sortino", "jensen", "alpha", "volatility", "risk", "drawdown"]
        for term in risk_terms:
            if term in message_lower:
                keywords.append(term)
        
        # Investment strategy keywords
        strategy_terms = ["conservative", "moderate", "aggressive", "value", "growth", "dividend", "diversification"]
        for term in strategy_terms:
            if term in message_lower:
                keywords.append(term)
        
        # Action keywords
        action_terms = ["buy", "sell", "hold", "invest", "portfolio", "allocation", "rebalance"]
        for term in action_terms:
            if term in message_lower:
                keywords.append(term)
        
        return keywords
    
    def _get_faq_response(self, message: str) -> Optional[str]:
        """Get response for common investment questions."""
        message_lower = message.lower()
        
        for question, answer in self.faq_responses.items():
            if question in message_lower:
                return answer
        
        return None
    
    def _get_risk_metric_explanation(self, metric: str) -> Optional[str]:
        """Get detailed explanation of risk metrics."""
        if metric in self.investment_knowledge["risk_metrics"]:
            info = self.investment_knowledge["risk_metrics"][metric]
            return f"**{metric.upper()}**: {info['description']}\n\n**Interpretation**: {info['interpretation']}\n\n**Formula**: {info['formula']}"
        return None
    
    def _get_investment_strategy_advice(self, strategy: str) -> Optional[str]:
        """Get investment strategy advice."""
        if strategy in self.investment_knowledge["investment_strategies"]:
            return f"**{strategy.title()} Strategy**: {self.investment_knowledge['investment_strategies'][strategy]}"
        return None
    
    def _get_risk_profile_recommendation(self, profile: str) -> Optional[str]:
        """Get portfolio recommendations based on risk profile."""
        if profile in self.risk_recommendations:
            rec = self.risk_recommendations[profile]
            response = f"**{profile.title()} Investor Recommendations**:\n\n"
            response += f"**Suggested Allocation**: {rec['allocation']}\n\n"
            response += f"**Focus**: {rec['focus']}\n\n"
            response += f"**Investment Suggestions**:\n"
            for suggestion in rec['suggestions']:
                response += f"• {suggestion}\n"
            return response
        return None
    
    def _analyze_investment_question(self, message: str) -> str:
        """Analyze investment-related questions and provide detailed responses."""
        message_lower = message.lower()
        
        # Check for specific investment analysis requests
        if "analyze" in message_lower and any(word in message_lower for word in ["stock", "investment", "portfolio"]):
            return "I can help analyze investments! Use our ROI Analysis page to get comprehensive risk metrics including Beta, Sharpe ratio, VaR, and more. Would you like me to explain any specific metrics?"
        
        # Check for risk tolerance assessment
        if any(word in message_lower for word in ["risk tolerance", "risk profile", "conservative", "aggressive"]):
            return "To assess your risk tolerance, consider: 1) Your investment timeline, 2) Financial goals, 3) Comfort with volatility. Conservative investors prefer stability, aggressive investors seek growth. What's your investment timeline?"
        
        # Check for portfolio optimization
        if "optimize" in message_lower or "improve" in message_lower:
            return "Portfolio optimization involves: 1) Diversification across assets, 2) Regular rebalancing, 3) Risk-adjusted returns analysis. Our system can help analyze your current portfolio and suggest improvements."
        
        return None
    
    def _generate_personalized_advice(self, message: str, user_context: Optional[Dict[str, Any]] = None) -> str:
        """Generate personalized investment advice based on user context."""
        message_lower = message.lower()
        
        # Check for age-based advice
        if any(word in message_lower for word in ["young", "retirement", "age", "25", "30", "40", "50", "60"]):
            if any(word in message_lower for word in ["young", "25", "30"]):
                return "For young investors: Focus on growth assets, take advantage of compound interest, and consider higher equity allocation. Time is your biggest advantage!"
            elif any(word in message_lower for word in ["retirement", "50", "60"]):
                return "For retirement planning: Consider more conservative allocation, focus on income-generating investments, and ensure adequate diversification."
        
        # Check for goal-based advice
        if any(word in message_lower for word in ["goal", "target", "buy", "house", "property", "real estate", "education", "college", "university"]):
            if any(word in message_lower for word in ["house", "property", "real estate", "buy"]):
                return "For home buying: Consider shorter-term, more conservative investments. Focus on capital preservation as you approach your target date."
            elif any(word in message_lower for word in ["education", "college", "university"]):
                return "For education funding: Consider 529 plans or education savings accounts. Balance growth potential with capital preservation needs."
        
        # Check for specific age mentions
        if "25 years old" in message_lower or "25 year old" in message_lower:
            return "For young investors (25): Focus on growth assets, take advantage of compound interest, and consider higher equity allocation. Time is your biggest advantage!"
        
        # Check for house buying mentions
        if "buy a house" in message_lower or "buying a house" in message_lower:
            return "For home buying: Consider shorter-term, more conservative investments. Focus on capital preservation as you approach your target date."
        
        return "I'd be happy to provide personalized advice! Could you share more about your investment goals, timeline, and current financial situation?"
    
    def _create_response(self, message: str, user_context: Optional[Dict[str, Any]] = None) -> str:
        """Create comprehensive response to user message."""
        keywords = self._extract_keywords(message)
        message_lower = message.lower()
        
        # Check FAQ first
        faq_response = self._get_faq_response(message)
        if faq_response:
            return faq_response
        
        # Check for risk metric explanations (improved matching)
        for keyword in keywords:
            if keyword in ["beta", "sharpe", "var", "sortino", "jensen", "alpha"]:
                explanation = self._get_risk_metric_explanation(keyword)
                if explanation:
                    return explanation
        
        # Check for specific risk metric questions
        if "what is" in message_lower:
            if "beta" in message_lower:
                return self._get_risk_metric_explanation("beta")
            elif "sharpe" in message_lower:
                return self._get_risk_metric_explanation("sharpe_ratio")
            elif "var" in message_lower:
                return self._get_risk_metric_explanation("var")
            elif "sortino" in message_lower:
                return self._get_risk_metric_explanation("sortino_ratio")
            elif "jensen" in message_lower or "alpha" in message_lower:
                return self._get_risk_metric_explanation("jensen_alpha")
        
        # Check for investment strategy advice (improved matching)
        for keyword in keywords:
            if keyword in ["conservative", "moderate", "aggressive", "value", "growth", "dividend"]:
                strategy_advice = self._get_investment_strategy_advice(keyword)
                if strategy_advice:
                    return strategy_advice
        
        # Check for specific strategy questions
        if "what is" in message_lower:
            if "conservative" in message_lower:
                return self._get_investment_strategy_advice("conservative")
            elif "moderate" in message_lower:
                return self._get_investment_strategy_advice("moderate")
            elif "aggressive" in message_lower:
                return self._get_investment_strategy_advice("aggressive")
            elif "value" in message_lower:
                return self._get_investment_strategy_advice("value_investing")
            elif "growth" in message_lower:
                return self._get_investment_strategy_advice("growth_investing")
        
        # Check for risk profile recommendations
        for keyword in keywords:
            if keyword in ["conservative", "moderate", "aggressive"]:
                profile_rec = self._get_risk_profile_recommendation(keyword)
                if profile_rec:
                    return profile_rec
        
        # Analyze investment questions
        analysis_response = self._analyze_investment_question(message)
        if analysis_response:
            return analysis_response
        
        # Generate personalized advice
        personalized_advice = self._generate_personalized_advice(message, user_context)
        if personalized_advice and "I'd be happy" not in personalized_advice:
            return personalized_advice
        
        # Default response
        return self._get_default_response(message, keywords)
    
    def _get_default_response(self, message: str, keywords: List[str]) -> str:
        """Get default response when no specific match is found."""
        if not keywords:
            return ("I'm here to help with your investment questions! You can ask me about:\n\n"
                   "• Risk metrics (Beta, Sharpe ratio, VaR, etc.)\n"
                   "• Investment strategies (Conservative, Moderate, Aggressive)\n"
                   "• Portfolio management (Diversification, Rebalancing)\n"
                   "• Specific investment analysis\n\n"
                   "What would you like to know about?")
        
        return ("I understand you're asking about investment topics. Here are some helpful resources:\n\n"
               "• Use our ROI Analysis page for comprehensive investment analysis\n"
               "• Check our risk metrics explanations\n"
               "• Consider your risk tolerance and investment goals\n\n"
               "Could you be more specific about what you'd like to know?")
    
    def run(self, user_message: str = "", user_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Run the chatbot agent and return response."""
        try:
            # If no message provided, return default response
            if not user_message:
                return {
                    "agent": self.name,
                    "response": "Hello! I'm your AI investment advisor. How can I help you with your investment questions today?",
                    "confidence": 0.9,
                    "suggestions": [
                        "What is ROI and how is it calculated?",
                        "Explain Beta and its significance",
                        "What's a good Sharpe ratio?",
                        "How should I diversify my portfolio?",
                        "What's the difference between value and growth investing?"
                    ]
                }
            
            # Generate response
            response = self._create_response(user_message, user_context)
            
            # Generate follow-up suggestions
            suggestions = self._generate_suggestions(user_message)
            
            return {
                "agent": self.name,
                "response": response,
                "confidence": 0.85,
                "suggestions": suggestions,
                "keywords": self._extract_keywords(user_message),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "agent": self.name,
                "response": "I apologize, but I encountered an error processing your request. Please try rephrasing your question or contact support.",
                "confidence": 0.0,
                "error": str(e)
            }
    
    def _generate_suggestions(self, message: str) -> List[str]:
        """Generate follow-up question suggestions."""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ["beta", "risk", "volatility"]):
            return [
                "What is a good Beta value?",
                "How does Beta affect portfolio risk?",
                "Should I invest in high or low Beta stocks?"
            ]
        elif any(word in message_lower for word in ["sharpe", "return", "performance"]):
            return [
                "What's the difference between Sharpe and Sortino ratios?",
                "How to improve my portfolio's Sharpe ratio?",
                "What's a good annual return target?"
            ]
        elif any(word in message_lower for word in ["portfolio", "diversification"]):
            return [
                "How many stocks should I own?",
                "What's the best asset allocation?",
                "How often should I rebalance my portfolio?"
            ]
        elif any(word in message_lower for word in ["conservative", "aggressive", "risk tolerance"]):
            return [
                "How to determine my risk tolerance?",
                "What's the best strategy for my age?",
                "Should I change my strategy over time?"
            ]
        else:
            return [
                "What is ROI and how is it calculated?",
                "Explain the different risk metrics",
                "How to start investing?",
                "What's the best investment strategy?",
                "How to analyze a stock?"
            ]
