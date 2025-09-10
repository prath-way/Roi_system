# Enhanced Risk Metrics Guide - ROI Calculator

## Overview

The enhanced ROI calculator now includes comprehensive risk analysis with 15+ advanced risk metrics, providing professional-grade investment analysis capabilities. This guide explains each metric and its significance for investment decision-making.

## 📊 **Core Risk Metrics**

### **1. Beta (β) - Systematic Risk Measure**
- **What it measures**: Sensitivity to market movements
- **Range**: Typically 0.5 to 2.0
- **Interpretation**:
  - β > 1.2: High volatility, amplifies market movements
  - β = 1.0: Moves with the market
  - β < 0.8: Lower volatility, defensive characteristics
- **Use case**: Portfolio diversification and risk allocation

### **2. Value at Risk (VaR)**
- **VaR (95%)**: Maximum expected loss with 95% confidence
- **VaR (99%)**: Maximum expected loss with 99% confidence
- **Interpretation**: 
  - VaR (95%) = 3% means 95% chance of losing no more than 3% in a day
  - Higher VaR = Higher risk
- **Use case**: Risk budgeting and position sizing

### **3. Conditional Value at Risk (CVaR) / Expected Shortfall**
- **What it measures**: Average loss when VaR is exceeded
- **Interpretation**: More conservative than VaR, considers tail risk
- **Use case**: Extreme risk assessment and stress testing

## 📈 **Risk-Adjusted Return Metrics**

### **4. Sharpe Ratio**
- **Formula**: (Return - Risk-free rate) / Volatility
- **Interpretation**:
  - > 1.0: Excellent risk-adjusted returns
  - 0.5-1.0: Good risk-adjusted returns
  - < 0.5: Poor risk-adjusted returns
- **Use case**: Overall risk-adjusted performance

### **5. Sortino Ratio**
- **Formula**: (Return - Risk-free rate) / Downside Deviation
- **Difference from Sharpe**: Only penalizes downside volatility
- **Interpretation**: Better measure for asymmetric risk profiles
- **Use case**: Downside risk assessment

### **6. Calmar Ratio**
- **Formula**: Annualized Return / Maximum Drawdown
- **Interpretation**: Return per unit of maximum pain
- **Use case**: Recovery and drawdown analysis

### **7. Treynor Ratio**
- **Formula**: (Return - Risk-free rate) / Beta
- **Interpretation**: Risk-adjusted return considering systematic risk
- **Use case**: Systematic risk efficiency

### **8. Information Ratio**
- **Formula**: Excess Return / Tracking Error
- **Interpretation**: Active management skill
- **Use case**: Active vs passive investment analysis

### **9. Jensen's Alpha**
- **Formula**: Actual Return - Expected Return (CAPM)
- **Interpretation**: 
  - Positive: Outperforming market expectations
  - Negative: Underperforming market expectations
- **Use case**: Manager skill assessment

## 🔗 **Correlation & Tracking Metrics**

### **10. Market Correlation**
- **Range**: -1.0 to +1.0
- **Interpretation**:
  - +1.0: Perfect positive correlation
  - 0.0: No correlation
  - -1.0: Perfect negative correlation
- **Use case**: Diversification analysis

### **11. R-squared (R²)**
- **Formula**: Correlation²
- **Interpretation**: Percentage of variance explained by market
- **Use case**: Market dependency assessment

### **12. Tracking Error**
- **What it measures**: Standard deviation of excess returns
- **Interpretation**: Consistency of outperformance
- **Use case**: Active management evaluation

## 🎯 **Risk Breakdown Analysis**

### **13. Systematic Risk**
- **Formula**: Beta × Market Volatility
- **What it measures**: Market-related risk (cannot be diversified away)
- **Use case**: Market risk exposure

### **14. Unsystematic Risk**
- **Formula**: √(Total Risk² - Systematic Risk²)
- **What it measures**: Company-specific risk (can be diversified away)
- **Use case**: Diversification benefits

### **15. Total Risk**
- **Formula**: √(Systematic Risk² + Unsystematic Risk²)
- **What it measures**: Overall portfolio risk
- **Use case**: Portfolio risk assessment

## 📋 **Investment Decision Framework**

### **Risk Profile Classification**

#### **Conservative (Low Risk)**
- Beta: < 0.8
- VaR (95%): < 2%
- Sharpe Ratio: > 1.0
- Sortino Ratio: > 1.5

#### **Moderate (Medium Risk)**
- Beta: 0.8 - 1.2
- VaR (95%): 2% - 4%
- Sharpe Ratio: 0.5 - 1.0
- Sortino Ratio: 1.0 - 1.5

#### **Aggressive (High Risk)**
- Beta: > 1.2
- VaR (95%): > 4%
- Sharpe Ratio: < 0.5
- Sortino Ratio: < 1.0

### **Recommendation Logic**

#### **STRONG BUY Criteria**
- Annualized ROI > 18%
- Sharpe Ratio > 1.0
- Risk Score < 30
- Positive Jensen's Alpha
- Sortino Ratio > 1.5

#### **BUY Criteria**
- Annualized ROI > 12%
- Sharpe Ratio > 0.5
- Risk Score < 50
- VaR (95%) < 3%

#### **HOLD Criteria**
- Annualized ROI > 0%
- Sharpe Ratio > 0
- Risk Score < 70

#### **SELL Criteria**
- Annualized ROI < 0%
- Risk Score > 70
- Negative Jensen's Alpha

## 🧠 **Enhanced Explainability**

The system now provides explainability for all enhanced metrics:

### **Metric Weights in Decision Making**
- Shows contribution of each metric to the final recommendation
- Helps understand what drove the decision

### **Risk Breakdown Visualization**
- Systematic vs Unsystematic risk allocation
- Market correlation impact
- Diversification benefits

### **Counterfactual Analysis**
- What needs to change for different recommendations
- Specific metric targets for improvement

## 📊 **Portfolio Analysis Features**

### **Risk Concentration Analysis**
- High Beta investments count
- High VaR investments count
- Correlation clustering

### **Risk-Adjusted Performance Ranking**
- Sortino ratio ranking
- Calmar ratio ranking
- Information ratio ranking

### **Diversification Metrics**
- Portfolio beta calculation
- Correlation matrix analysis
- Risk contribution analysis

## 🔧 **Technical Implementation**

### **Data Requirements**
- Historical price data (minimum 252 trading days)
- Market benchmark data (SPY for US markets)
- Risk-free rate (10-year Treasury yield)

### **Calculation Methods**
- **VaR**: Historical simulation method
- **CVaR**: Expected shortfall calculation
- **Beta**: Linear regression against market
- **Correlation**: Pearson correlation coefficient

### **Annualization**
- Daily returns annualized using √252
- Risk metrics properly scaled for comparison

## 📈 **Usage Examples**

### **Example 1: Conservative Investor**
```
AAPL Analysis:
- Beta: 1.25 (High systematic risk)
- VaR (95%): 3.15% (Moderate daily risk)
- Sharpe: 0.08 (Poor risk-adjusted returns)
- Sortino: 1.80 (Good downside protection)
- Recommendation: HOLD (High risk, poor Sharpe)
```

### **Example 2: Growth Investor**
```
GOOGL Analysis:
- Beta: 1.25 (High systematic risk)
- VaR (95%): 3.40% (Moderate daily risk)
- Sharpe: 0.75 (Good risk-adjusted returns)
- Sortino: 17.12 (Excellent downside protection)
- Recommendation: BUY (High return, good risk metrics)
```

## 🎯 **Best Practices**

### **Risk Management**
1. **Diversification**: Mix high and low beta investments
2. **Position Sizing**: Use VaR for position limits
3. **Monitoring**: Track correlation changes
4. **Rebalancing**: Adjust based on risk drift

### **Performance Evaluation**
1. **Multiple Metrics**: Don't rely on single metric
2. **Time Horizon**: Consider different periods
3. **Benchmark Comparison**: Always compare to market
4. **Risk-Adjusted**: Focus on risk-adjusted returns

### **Decision Making**
1. **Risk Tolerance**: Match investments to risk profile
2. **Correlation**: Consider portfolio-level correlations
3. **Liquidity**: Factor in VaR for liquidity needs
4. **Monitoring**: Regular review of risk metrics

## 🔮 **Future Enhancements**

### **Planned Features**
- **Stress Testing**: Scenario analysis
- **Monte Carlo Simulation**: Probabilistic modeling
- **Real-time Updates**: Live risk monitoring
- **Custom Benchmarks**: User-defined comparisons
- **Risk Attribution**: Factor-based risk decomposition

### **Advanced Metrics**
- **Omega Ratio**: Probability-weighted returns
- **Kappa Ratio**: Downside risk measure
- **Gain-to-Pain Ratio**: Reward-to-risk ratio
- **Ulcer Index**: Drawdown severity measure

---

## 📞 **Support & Documentation**

For questions about specific metrics or implementation details, refer to:
- `test_enhanced_risk_metrics.py` - Test examples
- `agents/roi_calculator_agent.py` - Implementation details
- Web interface at `/roi-analysis` - Interactive analysis

The enhanced risk metrics provide professional-grade investment analysis capabilities suitable for institutional and retail investors alike.
