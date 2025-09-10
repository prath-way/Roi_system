# ROI Calculator & Investment Analyzer Guide

## 🧮 Overview

The ROI Calculator & Investment Analyzer is a comprehensive tool that evaluates investments and determines whether they're good or bad based on multiple financial metrics and risk factors. It provides detailed analysis with actionable recommendations.

## 📊 Key Features

### **Investment Analysis**
- **Historical ROI Calculation**: Analyzes past performance over configurable time periods
- **Annualized Returns**: Calculates compound annual growth rates
- **Risk Assessment**: Comprehensive risk scoring based on volatility, drawdown, and Sharpe ratio
- **Market Comparison**: Compares performance against market and sector benchmarks

### **Risk Metrics**
- **Volatility Analysis**: Measures price variability and market risk
- **Maximum Drawdown**: Identifies worst historical decline periods
- **Sharpe Ratio**: Risk-adjusted return measurement
- **Risk Score**: Composite risk rating (0-100 scale)

### **Investment Recommendations**
- **STRONG BUY**: High returns, low risk, strong fundamentals
- **BUY**: Good returns with acceptable risk
- **HOLD**: Neutral position, moderate performance
- **SELL**: Poor performance or high risk
- **AVOID**: Very high risk or poor fundamentals

## 🎯 How It Works

### **Data Collection**
1. **Historical Price Data**: Fetches 1-year historical data from Yahoo Finance API
2. **Real-time Prices**: Gets current market prices for accurate calculations
3. **Market Benchmarks**: Compares against S&P 500 and sector performance

### **Calculation Process**
1. **ROI Calculation**: `(Current Price - Initial Price) / Initial Price`
2. **Annualized ROI**: `((Current Price / Initial Price) ^ (365 / Days)) - 1`
3. **Volatility**: Standard deviation of daily returns, annualized
4. **Sharpe Ratio**: `(Return - Risk Free Rate) / Volatility`
5. **Max Drawdown**: Largest peak-to-trough decline
6. **Risk Score**: Weighted combination of volatility, drawdown, and Sharpe ratio

### **Recommendation Logic**
```python
if roi > market_performance * 1.5 and sharpe > 1.0 and risk_score < 30:
    recommendation = "STRONG BUY"
elif roi > market_performance and sharpe > 0.5 and risk_score < 50:
    recommendation = "BUY"
elif roi > 0 and sharpe > 0 and risk_score < 70:
    recommendation = "HOLD"
elif roi < 0 and risk_score > 70:
    recommendation = "SELL"
else:
    recommendation = "AVOID"
```

## 📈 Metrics Explained

### **Return Metrics**
- **Total Return**: Simple percentage gain/loss over the period
- **Annualized ROI**: Compound annual growth rate
- **Market Outperformance**: How much better/worse than market average

### **Risk Metrics**
- **Volatility**: Price fluctuation measure (higher = more volatile)
- **Sharpe Ratio**: Risk-adjusted returns (higher = better risk/reward)
- **Maximum Drawdown**: Worst historical decline (lower = better)
- **Risk Score**: 0-100 scale (lower = less risky)

### **Portfolio Metrics**
- **Portfolio Return**: Weighted average of all investments
- **Average Risk Score**: Mean risk across all positions
- **Recommendation Breakdown**: Count of buy/hold/sell recommendations

## 🚀 Usage

### **Web Interface**
1. Navigate to **ROI Analysis** page in the dashboard
2. View comprehensive portfolio analysis
3. See individual investment breakdowns
4. Check risk vs return scatter plot
5. Review top performers and insights

### **API Usage**
```python
from agents.roi_calculator_agent import RoiCalculatorAgent

# Create agent
agent = RoiCalculatorAgent()

# Run analysis
result = agent.run()

# Access results
portfolio_return = result['portfolio_summary']['portfolio_return']
investments = result['investment_analysis']

for investment in investments:
    symbol = investment['symbol']
    roi = investment['metrics']['annualized_roi']
    risk = investment['metrics']['risk_score']
    recommendation = investment['metrics']['recommendation']
    print(f"{symbol}: {roi:.1%} ROI, Risk: {risk:.0f}, {recommendation}")
```

### **Web API Endpoint**
```bash
curl -X POST http://localhost:5000/api/run-single-agent/roi_calculator_agent
```

## 📊 Sample Output

```json
{
  "agent": "ROI Calculator & Investment Analyzer",
  "insight": "Analyzed 10 investments with 15.2% portfolio return. Recommendations: 4 Buy, 3 Hold, 2 Sell. Top performers: AAPL(25.3%), GOOGL(18.7%), MSFT(16.2%). Low risk portfolio",
  "confidence": 0.78,
  "portfolio_summary": {
    "total_investments": 10,
    "portfolio_return": 0.152,
    "total_initial_value": 10000,
    "total_current_value": 11520,
    "average_risk_score": 35.2,
    "recommendation_breakdown": {
      "buy": 4,
      "hold": 3,
      "sell": 2
    }
  },
  "investment_analysis": [
    {
      "symbol": "AAPL",
      "metrics": {
        "current_price": 175.50,
        "total_return": 0.253,
        "annualized_roi": 0.253,
        "sharpe_ratio": 1.45,
        "risk_score": 28.5,
        "recommendation": "STRONG BUY",
        "confidence": 0.85,
        "risk_level": "LOW"
      },
      "position": {
        "initial_value": 1000,
        "current_value": 1253,
        "gain_loss": 253
      }
    }
  ]
}
```

## 🎯 Investment Decision Framework

### **Strong Buy Criteria**
- Annualized ROI > 18% (1.5x market performance)
- Sharpe Ratio > 1.0 (excellent risk-adjusted returns)
- Risk Score < 30 (low volatility and drawdown)

### **Buy Criteria**
- Annualized ROI > 12% (market outperformance)
- Sharpe Ratio > 0.5 (good risk-adjusted returns)
- Risk Score < 50 (moderate risk)

### **Hold Criteria**
- Positive returns
- Acceptable risk metrics
- Neutral or slightly positive Sharpe ratio

### **Sell Criteria**
- Negative returns
- High risk score (>70)
- Poor risk-adjusted performance

## ⚠️ Risk Considerations

### **Limitations**
- **Historical Data**: Past performance doesn't guarantee future results
- **Market Conditions**: Analysis based on current market environment
- **Data Quality**: Depends on API availability and data accuracy
- **Time Period**: 1-year analysis may not capture long-term trends

### **Risk Factors**
- **Market Risk**: Overall market volatility affects all investments
- **Sector Risk**: Industry-specific challenges and opportunities
- **Company Risk**: Individual company performance and fundamentals
- **Liquidity Risk**: Ability to buy/sell without significant price impact

## 🔧 Configuration

### **Customizing Analysis**
Edit `config.py` to modify:
```python
# Stock symbols to analyze
DEFAULT_SYMBOLS = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN']

# Risk-free rate for Sharpe ratio calculation
RISK_FREE_RATE = 0.04  # 4% Treasury yield

# Analysis period (days)
ANALYSIS_PERIOD = 365  # 1 year
```

### **Portfolio Settings**
- **Equal Weight**: All investments weighted equally
- **Custom Weights**: Modify position sizing in the agent
- **Rebalancing**: Set up periodic portfolio rebalancing

## 📈 Advanced Features

### **Portfolio Optimization**
- **Risk-Adjusted Returns**: Maximize Sharpe ratio
- **Diversification**: Reduce portfolio volatility
- **Correlation Analysis**: Minimize overlapping risks

### **Scenario Analysis**
- **Stress Testing**: How portfolio performs in market crashes
- **Monte Carlo Simulation**: Probability-based return projections
- **Sensitivity Analysis**: Impact of parameter changes

### **Real-time Monitoring**
- **Price Alerts**: Notifications for significant price movements
- **Risk Alerts**: Warnings when risk metrics exceed thresholds
- **Performance Tracking**: Continuous portfolio monitoring

## 🎓 Best Practices

### **Investment Strategy**
1. **Diversify**: Don't put all eggs in one basket
2. **Regular Review**: Monitor portfolio monthly/quarterly
3. **Risk Management**: Set stop-losses and position limits
4. **Long-term Focus**: Don't chase short-term performance

### **Using the Tool**
1. **Start with Analysis**: Understand current portfolio performance
2. **Review Recommendations**: Consider all buy/sell signals
3. **Monitor Changes**: Track how recommendations evolve
4. **Combine with Research**: Use as one input among many

## 🔮 Future Enhancements

### **Planned Features**
- **Machine Learning Models**: Predictive analytics for future performance
- **Fundamental Analysis**: Integration with company financials
- **Options Analysis**: Covered calls and protective puts
- **Crypto Integration**: Digital asset analysis and recommendations

### **Advanced Analytics**
- **Factor Analysis**: Risk factor decomposition
- **Regime Detection**: Market environment identification
- **Tail Risk Analysis**: Extreme event probability modeling
- **ESG Integration**: Environmental, social, governance factors

---

**Disclaimer**: This tool is for educational and informational purposes only. It should not be considered as financial advice. Always consult with a qualified financial advisor before making investment decisions. Past performance does not guarantee future results.
