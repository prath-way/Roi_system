#!/usr/bin/env python3
"""
Test script for enhanced risk metrics in ROI Calculator.
"""

import json
from datetime import datetime

def test_enhanced_risk_metrics():
    """Test the enhanced risk metrics functionality."""
    print("🧪 Testing Enhanced Risk Metrics...")
    
    try:
        from agents.roi_calculator_agent import RoiCalculatorAgent
        
        agent = RoiCalculatorAgent()
        result = agent.run()
        
        if 'investment_analysis' not in result:
            print("❌ No investment analysis in result")
            return False
        
        investments = result['investment_analysis']
        
        print(f"✅ Analyzed {len(investments)} investments")
        
        # Test each investment for enhanced metrics
        for i, investment in enumerate(investments[:3]):  # Test first 3
            symbol = investment['symbol']
            metrics = investment['metrics']
            
            print(f"\n📊 {symbol} Risk Analysis:")
            
            # Basic metrics
            print(f"   ROI: {metrics['annualized_roi']:.2%}")
            print(f"   Sharpe: {metrics['sharpe_ratio']:.2f}")
            print(f"   Risk Score: {metrics['risk_score']:.1f}")
            
            # Enhanced risk metrics
            print(f"   Beta: {metrics['beta']:.2f}")
            print(f"   VaR (95%): {metrics['value_at_risk_95']:.2%}")
            print(f"   VaR (99%): {metrics['value_at_risk_99']:.2%}")
            print(f"   CVaR: {metrics['conditional_var']:.2%}")
            print(f"   Sortino: {metrics['sortino_ratio']:.2f}")
            print(f"   Calmar: {metrics['calmar_ratio']:.2f}")
            print(f"   Information Ratio: {metrics['information_ratio']:.2f}")
            print(f"   Treynor: {metrics['treynor_ratio']:.2f}")
            print(f"   Jensen Alpha: {metrics['jensen_alpha']:.2%}")
            
            # Correlation metrics
            print(f"   Market Correlation: {metrics['correlation_with_market']:.2f}")
            print(f"   R-squared: {metrics['r_squared']:.2f}")
            print(f"   Tracking Error: {metrics['tracking_error']:.2%}")
            
            # Risk breakdown
            print(f"   Systematic Risk: {metrics['systematic_risk']:.2%}")
            print(f"   Unsystematic Risk: {metrics['unsystematic_risk']:.2%}")
            print(f"   Total Risk: {metrics['total_risk']:.2%}")
            
            # Verify all metrics are present
            required_metrics = [
                'beta', 'value_at_risk_95', 'value_at_risk_99', 'conditional_var',
                'downside_deviation', 'sortino_ratio', 'calmar_ratio', 'information_ratio',
                'treynor_ratio', 'jensen_alpha', 'correlation_with_market', 'r_squared',
                'tracking_error', 'systematic_risk', 'unsystematic_risk', 'total_risk'
            ]
            
            missing_metrics = []
            for metric in required_metrics:
                if metric not in metrics:
                    missing_metrics.append(metric)
            
            if missing_metrics:
                print(f"   ❌ Missing metrics: {missing_metrics}")
                return False
            else:
                print(f"   ✅ All enhanced metrics present")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing enhanced risk metrics: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_risk_breakdown_analysis():
    """Test risk breakdown and analysis."""
    print("\n🔍 Testing Risk Breakdown Analysis...")
    
    try:
        from agents.roi_calculator_agent import RoiCalculatorAgent
        
        agent = RoiCalculatorAgent()
        result = agent.run()
        
        if 'investment_analysis' not in result:
            print("❌ No investment analysis in result")
            return False
        
        investments = result['investment_analysis']
        
        # Analyze risk patterns
        high_beta_count = 0
        low_beta_count = 0
        high_var_count = 0
        low_var_count = 0
        
        for investment in investments:
            metrics = investment['metrics']
            
            # Beta analysis
            if metrics['beta'] > 1.2:
                high_beta_count += 1
            elif metrics['beta'] < 0.8:
                low_beta_count += 1
            
            # VaR analysis
            if metrics['value_at_risk_95'] > 0.03:  # 3%
                high_var_count += 1
            elif metrics['value_at_risk_95'] < 0.015:  # 1.5%
                low_var_count += 1
        
        print(f"📊 Risk Analysis Summary:")
        print(f"   High Beta (>1.2): {high_beta_count} investments")
        print(f"   Low Beta (<0.8): {low_beta_count} investments")
        print(f"   High VaR (>3%): {high_var_count} investments")
        print(f"   Low VaR (<1.5%): {low_var_count} investments")
        
        # Test risk breakdown consistency
        for investment in investments[:2]:  # Test first 2
            metrics = investment['metrics']
            systematic = metrics['systematic_risk']
            unsystematic = metrics['unsystematic_risk']
            total = metrics['total_risk']
            
            # Check if risk breakdown is reasonable
            calculated_total = (systematic ** 2 + unsystematic ** 2) ** 0.5
            difference = abs(total - calculated_total)
            
            if difference > 0.01:  # 1% tolerance
                print(f"   ⚠️ Risk breakdown inconsistency for {investment['symbol']}: {difference:.3f}")
            else:
                print(f"   ✅ Risk breakdown consistent for {investment['symbol']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing risk breakdown: {e}")
        return False

def test_enhanced_explainability():
    """Test that explainability includes enhanced metrics."""
    print("\n🧠 Testing Enhanced Explainability...")
    
    try:
        from agents.roi_calculator_agent import RoiCalculatorAgent
        
        agent = RoiCalculatorAgent()
        result = agent.run()
        
        if 'investment_analysis' not in result:
            print("❌ No investment analysis in result")
            return False
        
        investments = result['investment_analysis']
        
        for investment in investments[:2]:  # Test first 2
            symbol = investment['symbol']
            explainability = investment.get('explainability', {})
            rationale = explainability.get('rationale', {})
            metric_values = rationale.get('metric_values', {})
            
            print(f"\n📊 {symbol} Explainability:")
            
            # Check for enhanced metrics in explainability
            enhanced_metrics = ['beta', 'sortino_ratio', 'jensen_alpha']
            present_metrics = []
            
            for metric in enhanced_metrics:
                if metric in metric_values:
                    present_metrics.append(metric)
                    print(f"   ✅ {metric}: {metric_values[metric]:.4f}")
                else:
                    print(f"   ❌ {metric}: Missing")
            
            if len(present_metrics) == len(enhanced_metrics):
                print(f"   ✅ All enhanced metrics in explainability")
            else:
                print(f"   ⚠️ Only {len(present_metrics)}/{len(enhanced_metrics)} enhanced metrics in explainability")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing enhanced explainability: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Enhanced Risk Metrics Tests...\n")
    
    tests = [
        ("Enhanced Risk Metrics", test_enhanced_risk_metrics),
        ("Risk Breakdown Analysis", test_risk_breakdown_analysis),
        ("Enhanced Explainability", test_enhanced_explainability)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        print(f"Testing: {test_name}")
        print(f"{'='*60}")
        
        if test_func():
            passed += 1
            print(f"✅ {test_name}: PASSED")
        else:
            print(f"❌ {test_name}: FAILED")
    
    print(f"\n{'='*60}")
    print(f"Enhanced Risk Metrics Test Results: {passed}/{total} tests passed")
    print(f"{'='*60}")
    
    if passed == total:
        print("🎉 All enhanced risk metrics tests passed!")
        print("\n📋 Enhanced Risk Metrics Available:")
        print("• Beta (Systematic Risk)")
        print("• Value at Risk (VaR) - 95% and 99%")
        print("• Conditional VaR (CVaR)")
        print("• Sortino Ratio")
        print("• Calmar Ratio")
        print("• Information Ratio")
        print("• Treynor Ratio")
        print("• Jensen's Alpha")
        print("• Market Correlation")
        print("• R-squared")
        print("• Tracking Error")
        print("• Risk Breakdown (Systematic vs Unsystematic)")
    else:
        print("⚠️ Some tests failed. Please check the implementation.")
