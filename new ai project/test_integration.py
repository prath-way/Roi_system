#!/usr/bin/env python3
"""
Test script for real-time data integration features.
"""

import os
import sys
import json
from datetime import datetime

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

def test_financial_data_agent():
    """Test the financial data agent."""
    print("🔍 Testing Financial Data Agent...")
    
    try:
        from agents.financial_data_agent import FinancialDataAgent
        
        agent = FinancialDataAgent()
        result = agent.run()
        
        print(f"✅ Agent: {result['agent']}")
        print(f"📊 Insight: {result['insight']}")
        print(f"🎯 Confidence: {result['confidence']:.2f}")
        
        if 'market_data' in result:
            print(f"📈 Market Data: {len(result['market_data'])} symbols")
            for item in result['market_data'][:3]:  # Show first 3
                print(f"   {item['symbol']}: ${item['price']:.2f} ({item['change_percent']:+.2f}%)")
        
        if 'sentiment_analysis' in result:
            sentiment = result['sentiment_analysis']
            print(f"😊 Sentiment: {sentiment['sentiment']} (confidence: {sentiment['confidence']:.2f})")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing financial data agent: {e}")
        return False

def test_news_agent():
    """Test the news agent."""
    print("\n📰 Testing News Agent...")
    
    try:
        from agents.real_time_news_agent import RealTimeNewsAgent
        
        agent = RealTimeNewsAgent()
        result = agent.run()
        
        print(f"✅ Agent: {result['agent']}")
        print(f"📊 Insight: {result['insight']}")
        print(f"🎯 Confidence: {result['confidence']:.2f}")
        
        if 'news_data' in result:
            print(f"📰 News Articles: {len(result['news_data'])} articles")
            for item in result['news_data'][:2]:  # Show first 2
                print(f"   📄 {item['title'][:60]}...")
                print(f"      Source: {item['source']}, Sentiment: {item['sentiment_score']:.2f}")
        
        if 'sentiment_analysis' in result:
            sentiment = result['sentiment_analysis']
            print(f"😊 News Sentiment: {sentiment['sentiment']} (confidence: {sentiment['confidence']:.2f})")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing news agent: {e}")
        return False

def test_roi_calculator_agent():
    """Test the ROI calculator agent."""
    print("\n🧮 Testing ROI Calculator Agent...")
    
    try:
        from agents.roi_calculator_agent import RoiCalculatorAgent
        
        agent = RoiCalculatorAgent()
        result = agent.run()
        
        print(f"✅ Agent: {result['agent']}")
        print(f"📊 Insight: {result['insight']}")
        print(f"🎯 Confidence: {result['confidence']:.2f}")
        
        if 'portfolio_summary' in result:
            summary = result['portfolio_summary']
            print(f"📈 Portfolio Return: {summary['portfolio_return']:.1%}")
            print(f"💰 Total Value: ${summary['total_current_value']:,.0f}")
            print(f"⚠️ Average Risk: {summary['average_risk_score']:.0f}")
            print(f"🎯 Recommendations: {summary['recommendation_breakdown']['buy']} Buy, {summary['recommendation_breakdown']['hold']} Hold, {summary['recommendation_breakdown']['sell']} Sell")
        
        if 'investment_analysis' in result:
            investments = result['investment_analysis']
            print(f"📊 Analyzed {len(investments)} investments")
            for inv in investments[:2]:  # Show first 2
                metrics = inv['metrics']
                print(f"   📈 {inv['symbol']}: {metrics['annualized_roi']:.1%} ROI, Risk: {metrics['risk_score']:.0f}, {metrics['recommendation']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing ROI calculator agent: {e}")
        return False

def test_config():
    """Test configuration."""
    print("\n⚙️ Testing Configuration...")
    
    try:
        from config import Config
        
        print(f"✅ Configuration loaded successfully")
        
        # Check API keys
        api_keys = Config.get_api_keys()
        missing_keys = Config.get_missing_api_keys()
        
        if missing_keys:
            print(f"⚠️ Missing API keys: {', '.join(missing_keys)}")
            print("   The system will use mock data for missing APIs")
        else:
            print("✅ All API keys are configured")
        
        print(f"📊 Default symbols: {Config.DEFAULT_SYMBOLS}")
        print(f"📰 News query: {Config.NEWS_QUERY}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing configuration: {e}")
        return False

def test_orchestrator():
    """Test the orchestrator with new agents."""
    print("\n🎼 Testing Orchestrator with New Agents...")
    
    try:
        from main import _build_agents
        from core.orchestrator import MultiAgentOrchestrator
        
        agents = _build_agents()
        print(f"✅ Built {len(agents)} agents")
        
        # Check if new agents are included
        agent_names = [agent.name for agent in agents]
        new_agents = [
            "Real-time Financial Data Agent",
            "Real-time News & Sentiment Agent",
            "ROI Calculator & Investment Analyzer"
        ]
        
        for agent_name in new_agents:
            if agent_name in agent_names:
                print(f"✅ {agent_name} is included")
            else:
                print(f"❌ {agent_name} is missing")
        
        # Test orchestrator
        orchestrator = MultiAgentOrchestrator(agents=agents[:2])  # Test with first 2 agents
        results = orchestrator.run_all()
        
        print(f"✅ Orchestrator ran {len(results)} agents successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing orchestrator: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Testing Real-time Data Integration Features")
    print("=" * 50)
    
    tests = [
        test_config,
        test_financial_data_agent,
        test_news_agent,
        test_roi_calculator_agent,
        test_orchestrator
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Real-time integration is working.")
        print("\n💡 Next steps:")
        print("   1. Set up API keys in environment variables (optional)")
        print("   2. Run 'python web_app.py' to start the enhanced dashboard")
        print("   3. Visit http://localhost:5000 to see real-time data")
    else:
        print("⚠️ Some tests failed. Check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
