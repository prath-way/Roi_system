import os
import sys
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
import requests
from dataclasses import dataclass
import math

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.base import BaseAgent


@dataclass
class InvestmentMetrics:
    """Investment metrics and analysis results."""
    symbol: str
    current_price: float
    initial_price: float
    time_period_days: int
    total_return: float
    annualized_roi: float
    sharpe_ratio: float
    max_drawdown: float
    volatility: float
    risk_score: float
    recommendation: str
    confidence: float
    risk_level: str
    market_performance: float
    sector_performance: float
    
    # Enhanced risk metrics
    beta: float = 0.0
    value_at_risk_95: float = 0.0
    value_at_risk_99: float = 0.0
    conditional_var: float = 0.0
    downside_deviation: float = 0.0
    sortino_ratio: float = 0.0
    calmar_ratio: float = 0.0
    information_ratio: float = 0.0
    treynor_ratio: float = 0.0
    jensen_alpha: float = 0.0
    
    # Additional analysis
    correlation_with_market: float = 0.0
    correlation_with_sector: float = 0.0
    r_squared: float = 0.0
    tracking_error: float = 0.0
    active_share: float = 0.0
    
    # Risk breakdown
    systematic_risk: float = 0.0
    unsystematic_risk: float = 0.0
    total_risk: float = 0.0


class RoiCalculatorAgent(BaseAgent):
    """Comprehensive ROI calculator agent for investment analysis."""
    
    def __init__(self, api_keys: Optional[Dict[str, str]] = None) -> None:
        super().__init__(name="ROI Calculator & Investment Analyzer")
        
        # Import config here to avoid circular imports
        try:
            from config import Config
            self.api_keys = api_keys or Config.get_api_keys()
            self.symbols = Config.DEFAULT_SYMBOLS
        except ImportError:
            self.api_keys = api_keys or {}
            self.symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'SPY', 'QQQ']
            
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'MultiAgent-ROI-System/1.0'
        })
        
        # Risk-free rate (10-year Treasury yield approximation)
        self.risk_free_rate = 0.04  # 4% as default
        
        # Soft thresholds for decisions
        self.buy_threshold_roi = 0.12
        self.buy_threshold_sharpe = 0.5
        self.buy_threshold_risk = 50
        self.strong_buy_threshold_roi = 0.18
        self.strong_buy_threshold_sharpe = 1.0
        self.strong_buy_threshold_risk = 30
        
    def _get_historical_data(self, symbol: str, period_days: int = 365) -> List[Dict[str, Any]]:
        """Fetch historical price data for ROI calculations."""
        try:
            # Using Yahoo Finance API for historical data
            end_date = datetime.now()
            start_date = end_date - timedelta(days=period_days)
            
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            params = {
                'period1': int(start_date.timestamp()),
                'period2': int(end_date.timestamp()),
                'interval': '1d',
                'includePrePost': 'false'
            }
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if 'chart' in data and 'result' in data['chart'] and data['chart']['result']:
                result = data['chart']['result'][0]
                timestamps = result.get('timestamp', [])
                quotes = result.get('indicators', {}).get('quote', [{}])[0]
                closes = quotes.get('close', [])
                
                historical_data = []
                for i, timestamp in enumerate(timestamps):
                    if i < len(closes) and closes[i] is not None:
                        historical_data.append({
                            'date': datetime.fromtimestamp(timestamp).isoformat(),
                            'close': closes[i],
                            'timestamp': timestamp
                        })
                
                return historical_data
                
        except Exception as e:
            print(f"Error fetching historical data for {symbol}: {e}")
            
        # Fallback to mock data
        return self._generate_mock_historical_data(symbol, period_days)
    
    def _generate_mock_historical_data(self, symbol: str, period_days: int) -> List[Dict[str, Any]]:
        """Generate mock historical data for testing."""
        base_price = 100.0
        volatility = 0.02  # 2% daily volatility
        
        data = []
        current_date = datetime.now() - timedelta(days=period_days)
        
        for i in range(period_days):
            # Simulate price movement with random walk
            if i == 0:
                price = base_price
            else:
                # Add some trend and randomness
                trend = 0.0005  # Slight upward trend
                random_change = (hash(f"{symbol}{i}") % 100 - 50) / 1000  # Pseudo-random
                price = data[-1]['close'] * (1 + trend + random_change)
            
            data.append({
                'date': current_date.isoformat(),
                'close': price,
                'timestamp': int(current_date.timestamp())
            })
            current_date += timedelta(days=1)
            
        return data
    
    def _calculate_roi_metrics(self, historical_data: List[Dict[str, Any]], symbol: str) -> InvestmentMetrics:
        """Calculate comprehensive ROI metrics with enhanced risk analysis."""
        if len(historical_data) < 2:
            return self._create_default_metrics(symbol)
        
        prices = [d['close'] for d in historical_data]
        initial_price = prices[0]
        current_price = prices[-1]
        time_period_days = len(historical_data)
        
        # Basic ROI calculations
        total_return = (current_price - initial_price) / initial_price
        annualized_roi = ((current_price / initial_price) ** (365 / time_period_days)) - 1
        
        # Calculate daily returns
        daily_returns = []
        for i in range(1, len(prices)):
            daily_return = (prices[i] - prices[i-1]) / prices[i-1]
            daily_returns.append(daily_return)
        
        # Basic risk metrics
        volatility = self._calculate_volatility(daily_returns)
        sharpe_ratio = self._calculate_sharpe_ratio(daily_returns)
        max_drawdown = self._calculate_max_drawdown(prices)
        risk_score = self._calculate_risk_score(volatility, max_drawdown, sharpe_ratio)
        
        # Market comparison (mock for now - in real implementation, fetch market data)
        market_performance = 0.12  # 12% market return
        sector_performance = 0.15  # 15% sector return
        
        # Mock market returns for beta calculation (in real implementation, fetch SPY data)
        market_returns = [r * 0.8 + 0.001 for r in daily_returns]  # Correlated with asset returns
        
        # Enhanced risk metrics
        beta = self._calculate_beta(daily_returns, market_returns)
        value_at_risk_95 = self._calculate_value_at_risk(daily_returns, 0.95)
        value_at_risk_99 = self._calculate_value_at_risk(daily_returns, 0.99)
        conditional_var = self._calculate_conditional_var(daily_returns, 0.95)
        downside_deviation = self._calculate_downside_deviation(daily_returns)
        sortino_ratio = self._calculate_sortino_ratio(daily_returns)
        calmar_ratio = self._calculate_calmar_ratio(daily_returns, max_drawdown)
        information_ratio = self._calculate_information_ratio(daily_returns, market_returns)
        treynor_ratio = self._calculate_treynor_ratio(daily_returns, beta)
        jensen_alpha = self._calculate_jensen_alpha(daily_returns, market_returns, beta)
        
        # Correlation and tracking metrics
        correlation_with_market = self._calculate_correlation(daily_returns, market_returns)
        correlation_with_sector = correlation_with_market * 0.9  # Mock sector correlation
        r_squared = self._calculate_r_squared(correlation_with_market)
        tracking_error = self._calculate_tracking_error(daily_returns, market_returns)
        active_share = 0.7  # Mock active share (in real implementation, compare with benchmark holdings)
        
        # Risk breakdown
        risk_breakdown = self._calculate_risk_breakdown(volatility, beta)
        systematic_risk = risk_breakdown['systematic_risk']
        unsystematic_risk = risk_breakdown['unsystematic_risk']
        total_risk = risk_breakdown['total_risk']
        
        # Generate recommendation
        recommendation, confidence, risk_level = self._generate_recommendation(
            annualized_roi, sharpe_ratio, risk_score, market_performance
        )
        
        return InvestmentMetrics(
            symbol=symbol,
            current_price=current_price,
            initial_price=initial_price,
            time_period_days=time_period_days,
            total_return=total_return,
            annualized_roi=annualized_roi,
            sharpe_ratio=sharpe_ratio,
            max_drawdown=max_drawdown,
            volatility=volatility,
            risk_score=risk_score,
            recommendation=recommendation,
            confidence=confidence,
            risk_level=risk_level,
            market_performance=market_performance,
            sector_performance=sector_performance,
            
            # Enhanced risk metrics
            beta=beta,
            value_at_risk_95=value_at_risk_95,
            value_at_risk_99=value_at_risk_99,
            conditional_var=conditional_var,
            downside_deviation=downside_deviation,
            sortino_ratio=sortino_ratio,
            calmar_ratio=calmar_ratio,
            information_ratio=information_ratio,
            treynor_ratio=treynor_ratio,
            jensen_alpha=jensen_alpha,
            
            # Additional analysis
            correlation_with_market=correlation_with_market,
            correlation_with_sector=correlation_with_sector,
            r_squared=r_squared,
            tracking_error=tracking_error,
            active_share=active_share,
            
            # Risk breakdown
            systematic_risk=systematic_risk,
            unsystematic_risk=unsystematic_risk,
            total_risk=total_risk
        )
    
    def _calculate_volatility(self, returns: List[float]) -> float:
        """Calculate annualized volatility."""
        if len(returns) < 2:
            return 0.0
        
        mean_return = sum(returns) / len(returns)
        variance = sum((r - mean_return) ** 2 for r in returns) / (len(returns) - 1)
        daily_volatility = math.sqrt(variance)
        annualized_volatility = daily_volatility * math.sqrt(252)  # 252 trading days
        
        return annualized_volatility
    
    def _calculate_sharpe_ratio(self, returns: List[float]) -> float:
        """Calculate Sharpe ratio."""
        if len(returns) < 2:
            return 0.0
        
        mean_return = sum(returns) / len(returns)
        volatility = self._calculate_volatility(returns)
        
        if volatility == 0:
            return 0.0
        
        # Annualize returns
        annualized_return = mean_return * 252
        sharpe_ratio = (annualized_return - self.risk_free_rate) / volatility
        
        return sharpe_ratio
    
    def _calculate_max_drawdown(self, prices: List[float]) -> float:
        """Calculate maximum drawdown."""
        if len(prices) < 2:
            return 0.0
        
        peak = prices[0]
        max_drawdown = 0.0
        
        for price in prices:
            if price > peak:
                peak = price
            drawdown = (peak - price) / peak
            max_drawdown = max(max_drawdown, drawdown)
        
        return max_drawdown
    
    def _calculate_risk_score(self, volatility: float, max_drawdown: float, sharpe_ratio: float) -> float:
        """Calculate comprehensive risk score (0-100, higher = riskier)."""
        # Normalize metrics to 0-100 scale
        vol_score = min(volatility * 100, 100)  # Volatility score
        drawdown_score = max_drawdown * 100  # Drawdown score
        sharpe_score = max(0, (1 - sharpe_ratio) * 50)  # Lower Sharpe = higher risk
        
        # Weighted average
        risk_score = (vol_score * 0.4 + drawdown_score * 0.4 + sharpe_score * 0.2)
        
        return min(risk_score, 100)

    def _calculate_beta(self, asset_returns: List[float], market_returns: List[float]) -> float:
        """Calculate beta (systematic risk measure)."""
        if len(asset_returns) != len(market_returns) or len(asset_returns) < 2:
            return 1.0
        
        # Calculate covariance and variance
        asset_mean = sum(asset_returns) / len(asset_returns)
        market_mean = sum(market_returns) / len(market_returns)
        
        covariance = sum((asset_returns[i] - asset_mean) * (market_returns[i] - market_mean) 
                        for i in range(len(asset_returns)))
        market_variance = sum((market_returns[i] - market_mean) ** 2 for i in range(len(market_returns)))
        
        if market_variance == 0:
            return 1.0
        
        beta = covariance / market_variance
        return beta

    def _calculate_value_at_risk(self, returns: List[float], confidence_level: float = 0.95) -> float:
        """Calculate Value at Risk (VaR)."""
        if len(returns) < 2:
            return 0.0
        
        # Sort returns in ascending order
        sorted_returns = sorted(returns)
        
        # Find the percentile
        percentile_index = int((1 - confidence_level) * len(sorted_returns))
        if percentile_index >= len(sorted_returns):
            percentile_index = len(sorted_returns) - 1
        
        var = abs(sorted_returns[percentile_index])
        return var

    def _calculate_conditional_var(self, returns: List[float], confidence_level: float = 0.95) -> float:
        """Calculate Conditional Value at Risk (CVaR) / Expected Shortfall."""
        if len(returns) < 2:
            return 0.0
        
        var = self._calculate_value_at_risk(returns, confidence_level)
        
        # Calculate average of returns below VaR
        tail_returns = [r for r in returns if r <= -var]
        
        if not tail_returns:
            return var
        
        cvar = abs(sum(tail_returns) / len(tail_returns))
        return cvar

    def _calculate_downside_deviation(self, returns: List[float], target_return: float = 0.0) -> float:
        """Calculate downside deviation (semi-deviation)."""
        if len(returns) < 2:
            return 0.0
        
        downside_returns = [r for r in returns if r < target_return]
        
        if not downside_returns:
            return 0.0
        
        mean_downside = sum(downside_returns) / len(downside_returns)
        variance = sum((r - mean_downside) ** 2 for r in downside_returns) / len(downside_returns)
        
        return math.sqrt(variance)

    def _calculate_sortino_ratio(self, returns: List[float], target_return: float = 0.0) -> float:
        """Calculate Sortino ratio."""
        if len(returns) < 2:
            return 0.0
        
        mean_return = sum(returns) / len(returns)
        downside_deviation = self._calculate_downside_deviation(returns, target_return)
        
        if downside_deviation == 0:
            return 0.0
        
        # Annualize
        annualized_return = mean_return * 252
        sortino_ratio = (annualized_return - self.risk_free_rate) / downside_deviation
        
        return sortino_ratio

    def _calculate_calmar_ratio(self, returns: List[float], max_drawdown: float) -> float:
        """Calculate Calmar ratio (return to max drawdown)."""
        if len(returns) < 2 or max_drawdown == 0:
            return 0.0
        
        mean_return = sum(returns) / len(returns)
        annualized_return = mean_return * 252
        
        calmar_ratio = annualized_return / max_drawdown
        return calmar_ratio

    def _calculate_information_ratio(self, asset_returns: List[float], benchmark_returns: List[float]) -> float:
        """Calculate Information ratio."""
        if len(asset_returns) != len(benchmark_returns) or len(asset_returns) < 2:
            return 0.0
        
        # Calculate excess returns
        excess_returns = [asset_returns[i] - benchmark_returns[i] for i in range(len(asset_returns))]
        
        mean_excess = sum(excess_returns) / len(excess_returns)
        tracking_error = math.sqrt(sum((r - mean_excess) ** 2 for r in excess_returns) / len(excess_returns))
        
        if tracking_error == 0:
            return 0.0
        
        # Annualize
        annualized_excess = mean_excess * 252
        information_ratio = annualized_excess / tracking_error
        
        return information_ratio

    def _calculate_treynor_ratio(self, returns: List[float], beta: float) -> float:
        """Calculate Treynor ratio."""
        if len(returns) < 2 or beta == 0:
            return 0.0
        
        mean_return = sum(returns) / len(returns)
        annualized_return = mean_return * 252
        
        treynor_ratio = (annualized_return - self.risk_free_rate) / beta
        return treynor_ratio

    def _calculate_jensen_alpha(self, returns: List[float], market_returns: List[float], beta: float) -> float:
        """Calculate Jensen's Alpha."""
        if len(returns) != len(market_returns) or len(returns) < 2:
            return 0.0
        
        asset_mean = sum(returns) / len(returns)
        market_mean = sum(market_returns) / len(market_returns)
        
        # Annualize
        annualized_asset = asset_mean * 252
        annualized_market = market_mean * 252
        
        jensen_alpha = annualized_asset - (self.risk_free_rate + beta * (annualized_market - self.risk_free_rate))
        return jensen_alpha

    def _calculate_correlation(self, returns1: List[float], returns2: List[float]) -> float:
        """Calculate correlation coefficient."""
        if len(returns1) != len(returns2) or len(returns1) < 2:
            return 0.0
        
        mean1 = sum(returns1) / len(returns1)
        mean2 = sum(returns2) / len(returns2)
        
        numerator = sum((returns1[i] - mean1) * (returns2[i] - mean2) for i in range(len(returns1)))
        denominator1 = sum((returns1[i] - mean1) ** 2 for i in range(len(returns1)))
        denominator2 = sum((returns2[i] - mean2) ** 2 for i in range(len(returns2)))
        
        if denominator1 == 0 or denominator2 == 0:
            return 0.0
        
        correlation = numerator / math.sqrt(denominator1 * denominator2)
        return correlation

    def _calculate_r_squared(self, correlation: float) -> float:
        """Calculate R-squared (coefficient of determination)."""
        return correlation ** 2

    def _calculate_tracking_error(self, asset_returns: List[float], benchmark_returns: List[float]) -> float:
        """Calculate tracking error."""
        if len(asset_returns) != len(benchmark_returns) or len(asset_returns) < 2:
            return 0.0
        
        excess_returns = [asset_returns[i] - benchmark_returns[i] for i in range(len(asset_returns))]
        mean_excess = sum(excess_returns) / len(excess_returns)
        
        variance = sum((r - mean_excess) ** 2 for r in excess_returns) / len(excess_returns)
        tracking_error = math.sqrt(variance)
        
        # Annualize
        return tracking_error * math.sqrt(252)

    def _calculate_risk_breakdown(self, volatility: float, beta: float, market_volatility: float = 0.15) -> Dict[str, float]:
        """Calculate systematic and unsystematic risk breakdown."""
        systematic_risk = beta * market_volatility
        total_risk = volatility
        unsystematic_risk = math.sqrt(max(0, total_risk ** 2 - systematic_risk ** 2))
        
        return {
            'systematic_risk': systematic_risk,
            'unsystematic_risk': unsystematic_risk,
            'total_risk': total_risk
        }

    def _metric_weights(self, roi: float, sharpe: float, risk_score: float, max_drawdown: float, volatility: float, market_performance: float) -> Dict[str, float]:
        """Compute normalized contribution weights for decision making."""
        # Raw importance scores
        scores = {
            'annualized_roi': max(0.0, roi),
            'sharpe_ratio': max(0.0, sharpe),
            'inverse_risk': max(0.0, 1.0 - (risk_score / 100.0)),
            'inverse_drawdown': max(0.0, 1.0 - max_drawdown),
            'inverse_volatility': max(0.0, 1.0 - min(1.0, volatility)),
            'market_outperformance': max(0.0, roi - market_performance)
        }
        total = sum(scores.values()) or 1.0
        return {k: v / total for k, v in scores.items()}

    def _generate_counterfactuals(self, roi: float, sharpe: float, risk_score: float) -> List[Dict[str, Any]]:
        """Suggest minimal changes to reach BUY/STRONG BUY thresholds."""
        suggestions: List[Dict[str, Any]] = []
        # BUY targets
        if roi < self.buy_threshold_roi:
            suggestions.append({
                'metric': 'annualized_roi',
                'current': roi,
                'target': self.buy_threshold_roi,
                'delta': self.buy_threshold_roi - roi,
                'description': f"Increase annualized ROI to ≥ {(self.buy_threshold_roi*100):.0f}%"
            })
        if sharpe < self.buy_threshold_sharpe:
            suggestions.append({
                'metric': 'sharpe_ratio',
                'current': sharpe,
                'target': self.buy_threshold_sharpe,
                'delta': self.buy_threshold_sharpe - sharpe,
                'description': f"Improve Sharpe to ≥ {self.buy_threshold_sharpe:.2f}"
            })
        if risk_score > self.buy_threshold_risk:
            suggestions.append({
                'metric': 'risk_score',
                'current': risk_score,
                'target': self.buy_threshold_risk,
                'delta': risk_score - self.buy_threshold_risk,
                'description': f"Reduce risk score to ≤ {self.buy_threshold_risk}"
            })
        return suggestions

    def _generate_thesis(self, symbol: str) -> Dict[str, Any]:
        """Build bull/bear theses using optional news sentiment and basic heuristics."""
        bull_points: List[str] = []
        bear_points: List[str] = []
        news_summary: Dict[str, Any] = {}
        try:
            # Use RealTimeNewsAgent if available for quick news mood
            from agents.real_time_news_agent import RealTimeNewsAgent  # type: ignore
            news_agent = RealTimeNewsAgent()
            news_result = news_agent.run()
            sentiment = news_result.get('sentiment_analysis', {})
            news_summary = {
                'sentiment': sentiment.get('sentiment', 'neutral'),
                'confidence': sentiment.get('confidence', 0.5),
                'positive_count': sentiment.get('positive_count', 0),
                'negative_count': sentiment.get('negative_count', 0)
            }
            if news_summary['sentiment'] == 'positive':
                bull_points.append('Recent news sentiment is positive; momentum tailwind expected.')
            elif news_summary['sentiment'] == 'negative':
                bear_points.append('News sentiment is negative; near-term headwinds likely.')
            else:
                bull_points.append('Mixed news sentiment; fundamentals should drive returns.')
        except Exception:
            # Fallback without news
            bull_points.append('No recent adverse news detected in mock mode.')

        # Generic theses hooks
        bull_points.extend([
            'Favorable risk-adjusted profile when volatility and drawdowns are controlled.',
            'Potential market outperformance based on improving ROI trend.'
        ])
        bear_points.extend([
            'Monitor downside risk from macro shocks impacting drawdowns.',
            'Reassess if risk score deteriorates or Sharpe falls below 0.'
        ])
        return {'bull_points': bull_points, 'bear_points': bear_points, 'news': news_summary}
    
    def _generate_recommendation(self, roi: float, sharpe: float, risk_score: float, market_performance: float) -> Tuple[str, float, str]:
        """Generate investment recommendation."""
        # Base recommendation logic
        if roi > market_performance * 1.5 and sharpe > 1.0 and risk_score < 30:
            recommendation = "STRONG BUY"
            confidence = 0.9
            risk_level = "LOW"
        elif roi > market_performance and sharpe > 0.5 and risk_score < 50:
            recommendation = "BUY"
            confidence = 0.75
            risk_level = "LOW-MEDIUM"
        elif roi > 0 and sharpe > 0 and risk_score < 70:
            recommendation = "HOLD"
            confidence = 0.6
            risk_level = "MEDIUM"
        elif roi < 0 and risk_score > 70:
            recommendation = "SELL"
            confidence = 0.8
            risk_level = "HIGH"
        else:
            recommendation = "AVOID"
            confidence = 0.7
            risk_level = "HIGH"
        
        # Adjust confidence based on data quality
        confidence = min(confidence, 0.95)
        
        return recommendation, confidence, risk_level
    
    def _create_default_metrics(self, symbol: str) -> InvestmentMetrics:
        """Create default metrics when data is insufficient."""
        return InvestmentMetrics(
            symbol=symbol,
            current_price=100.0,
            initial_price=100.0,
            time_period_days=0,
            total_return=0.0,
            annualized_roi=0.0,
            sharpe_ratio=0.0,
            max_drawdown=0.0,
            volatility=0.0,
            risk_score=50.0,
            recommendation="INSUFFICIENT DATA",
            confidence=0.0,
            risk_level="UNKNOWN",
            market_performance=0.0,
            sector_performance=0.0
        )
    
    def _analyze_portfolio_roi(self, symbols: List[str]) -> Dict[str, Any]:
        """Analyze ROI for multiple investments."""
        portfolio_analysis = []
        total_investment = 10000  # $10,000 portfolio
        
        for symbol in symbols:
            try:
                # Get historical data
                historical_data = self._get_historical_data(symbol, 365)
                metrics = self._calculate_roi_metrics(historical_data, symbol)
                
                # Calculate position value
                position_value = total_investment / len(symbols)  # Equal weight
                current_value = position_value * (1 + metrics.total_return)
                
                # Compute explainability fields
                weights = self._metric_weights(
                    metrics.annualized_roi,
                    metrics.sharpe_ratio,
                    metrics.risk_score,
                    metrics.max_drawdown,
                    metrics.volatility,
                    0.12,
                )
                counterfactuals = self._generate_counterfactuals(
                    metrics.annualized_roi,
                    metrics.sharpe_ratio,
                    metrics.risk_score,
                )
                thesis = self._generate_thesis(symbol)

                portfolio_analysis.append({
                    'symbol': symbol,
                    'metrics': {
                        'current_price': metrics.current_price,
                        'total_return': metrics.total_return,
                        'annualized_roi': metrics.annualized_roi,
                        'sharpe_ratio': metrics.sharpe_ratio,
                        'risk_score': metrics.risk_score,
                        'recommendation': metrics.recommendation,
                        'confidence': metrics.confidence,
                        'risk_level': metrics.risk_level,
                        
                        # Enhanced risk metrics
                        'beta': metrics.beta,
                        'value_at_risk_95': metrics.value_at_risk_95,
                        'value_at_risk_99': metrics.value_at_risk_99,
                        'conditional_var': metrics.conditional_var,
                        'downside_deviation': metrics.downside_deviation,
                        'sortino_ratio': metrics.sortino_ratio,
                        'calmar_ratio': metrics.calmar_ratio,
                        'information_ratio': metrics.information_ratio,
                        'treynor_ratio': metrics.treynor_ratio,
                        'jensen_alpha': metrics.jensen_alpha,
                        
                        # Additional analysis
                        'correlation_with_market': metrics.correlation_with_market,
                        'correlation_with_sector': metrics.correlation_with_sector,
                        'r_squared': metrics.r_squared,
                        'tracking_error': metrics.tracking_error,
                        'active_share': metrics.active_share,
                        
                        # Risk breakdown
                        'systematic_risk': metrics.systematic_risk,
                        'unsystematic_risk': metrics.unsystematic_risk,
                        'total_risk': metrics.total_risk,
                        
                        # Original metrics for backward compatibility
                        'max_drawdown': metrics.max_drawdown,
                        'volatility': metrics.volatility
                    },
                    'explainability': {
                        'rationale': {
                            'metric_weights': weights,
                            'metric_values': {
                                'annualized_roi': metrics.annualized_roi,
                                'sharpe_ratio': metrics.sharpe_ratio,
                                'risk_score': metrics.risk_score,
                                'max_drawdown': metrics.max_drawdown,
                                'volatility': metrics.volatility,
                                'beta': metrics.beta,
                                'sortino_ratio': metrics.sortino_ratio,
                                'jensen_alpha': metrics.jensen_alpha
                            },
                            'decision': metrics.recommendation
                        },
                        'thesis': thesis,
                        'counterfactuals': counterfactuals
                    },
                    'position': {
                        'initial_value': position_value,
                        'current_value': current_value,
                        'gain_loss': current_value - position_value
                    }
                })
                
            except Exception as e:
                print(f"Error analyzing {symbol}: {e}")
                continue
        
        return portfolio_analysis
    
    def run(self) -> Dict[str, Any]:
        """Execute the ROI calculator agent and return comprehensive analysis."""
        
        try:
            # Analyze portfolio ROI
            portfolio_analysis = self._analyze_portfolio_roi(self.symbols)
            
            if not portfolio_analysis:
                return {
                    "agent": self.name,
                    "insight": "Unable to analyze investments due to data issues.",
                    "confidence": 0.0,
                    "error": "No portfolio analysis available"
                }
            
            # Calculate portfolio summary
            total_initial = sum(item['position']['initial_value'] for item in portfolio_analysis)
            total_current = sum(item['position']['current_value'] for item in portfolio_analysis)
            portfolio_return = (total_current - total_initial) / total_initial if total_initial > 0 else 0
            
            # Count recommendations
            recommendations = [item['metrics']['recommendation'] for item in portfolio_analysis]
            buy_count = sum(1 for r in recommendations if 'BUY' in r)
            sell_count = sum(1 for r in recommendations if 'SELL' in r)
            hold_count = sum(1 for r in recommendations if 'HOLD' in r)
            
            # Generate insights
            insight_parts = [
                f"Analyzed {len(portfolio_analysis)} investments with {portfolio_return:.1%} portfolio return.",
                f"Recommendations: {buy_count} Buy, {hold_count} Hold, {sell_count} Sell."
            ]
            
            # Top performers
            top_performers = sorted(portfolio_analysis, key=lambda x: x['metrics']['annualized_roi'], reverse=True)[:3]
            if top_performers:
                top_names = [f"{t['symbol']}({t['metrics']['annualized_roi']:.1%})" for t in top_performers]
                insight_parts.append(f"Top performers: {', '.join(top_names)}")
            
            # Risk assessment
            avg_risk = sum(item['metrics']['risk_score'] for item in portfolio_analysis) / len(portfolio_analysis)
            if avg_risk < 30:
                risk_assessment = "Low risk portfolio"
            elif avg_risk < 60:
                risk_assessment = "Moderate risk portfolio"
            else:
                risk_assessment = "High risk portfolio"
            insight_parts.append(risk_assessment)
            
            insight = " ".join(insight_parts)
            
            # Calculate overall confidence
            avg_confidence = sum(item['metrics']['confidence'] for item in portfolio_analysis) / len(portfolio_analysis)
            
            # Prepare response
            result = {
                "agent": self.name,
                "insight": insight,
                "confidence": avg_confidence,
                "portfolio_summary": {
                    "total_investments": len(portfolio_analysis),
                    "portfolio_return": portfolio_return,
                    "total_initial_value": total_initial,
                    "total_current_value": total_current,
                    "average_risk_score": avg_risk,
                    "recommendation_breakdown": {
                        "buy": buy_count,
                        "hold": hold_count,
                        "sell": sell_count
                    }
                },
                "investment_analysis": portfolio_analysis,
                "analysis_timestamp": datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            return {
                "agent": self.name,
                "insight": f"Error calculating ROI: {str(e)}",
                "confidence": 0.0,
                "error": str(e)
            }


def main() -> None:
    """Test the ROI calculator agent."""
    agent = RoiCalculatorAgent()
    result = agent.run()
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
