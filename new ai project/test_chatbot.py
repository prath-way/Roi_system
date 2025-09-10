#!/usr/bin/env python3
"""
Test script for the Investment Chatbot Agent.
"""

import json
from datetime import datetime

def test_chatbot_basic():
    """Test basic chatbot functionality."""
    print("🧪 Testing Basic Chatbot Functionality...")
    
    try:
        from agents.chatbot_agent import InvestmentChatbotAgent
        
        chatbot = InvestmentChatbotAgent()
        
        # Test default response
        result = chatbot.run()
        
        if result.get('response') and 'Hello' in result.get('response', ''):
            print("✅ Default response working")
        else:
            print("❌ Default response failed")
            return False
        
        # Test suggestions
        suggestions = result.get('suggestions', [])
        if len(suggestions) > 0:
            print(f"✅ Suggestions generated: {len(suggestions)}")
        else:
            print("❌ No suggestions generated")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing basic functionality: {e}")
        return False

def test_investment_questions():
    """Test various investment questions."""
    print("\n📊 Testing Investment Questions...")
    
    try:
        from agents.chatbot_agent import InvestmentChatbotAgent
        
        chatbot = InvestmentChatbotAgent()
        
        test_questions = [
            "What is ROI?",
            "What is Beta?",
            "What is a good Sharpe ratio?",
            "How should I diversify my portfolio?",
            "What is conservative investing?",
            "What is aggressive investing?",
            "How to start investing?",
            "What is value investing?"
        ]
        
        passed = 0
        total = len(test_questions)
        
        for question in test_questions:
            result = chatbot.run(user_message=question)
            response = result.get('response', '')
            
            if response and len(response) > 20:  # Reasonable response length
                print(f"✅ '{question}' - Response length: {len(response)} chars")
                passed += 1
            else:
                print(f"❌ '{question}' - Poor response")
        
        print(f"\n📊 Investment Questions: {passed}/{total} passed")
        return passed == total
        
    except Exception as e:
        print(f"❌ Error testing investment questions: {e}")
        return False

def test_risk_metrics():
    """Test risk metrics explanations."""
    print("\n📈 Testing Risk Metrics Explanations...")
    
    try:
        from agents.chatbot_agent import InvestmentChatbotAgent
        
        chatbot = InvestmentChatbotAgent()
        
        risk_metrics = [
            "beta",
            "sharpe",
            "var",
            "sortino",
            "jensen"
        ]
        
        passed = 0
        total = len(risk_metrics)
        
        for metric in risk_metrics:
            result = chatbot.run(user_message=f"What is {metric}?")
            response = result.get('response', '').lower()
            
            if metric in response and ('formula' in response or 'measure' in response):
                print(f"✅ {metric.upper()} - Detailed explanation provided")
                passed += 1
            else:
                print(f"❌ {metric.upper()} - Missing detailed explanation")
        
        print(f"\n📈 Risk Metrics: {passed}/{total} passed")
        return passed == total
        
    except Exception as e:
        print(f"❌ Error testing risk metrics: {e}")
        return False

def test_investment_strategies():
    """Test investment strategy advice."""
    print("\n🎯 Testing Investment Strategies...")
    
    try:
        from agents.chatbot_agent import InvestmentChatbotAgent
        
        chatbot = InvestmentChatbotAgent()
        
        strategies = [
            "conservative",
            "moderate", 
            "aggressive",
            "value",
            "growth"
        ]
        
        passed = 0
        total = len(strategies)
        
        for strategy in strategies:
            result = chatbot.run(user_message=f"What is {strategy} investing?")
            response = result.get('response', '').lower()
            
            if strategy in response and len(response) > 30:
                print(f"✅ {strategy.title()} - Strategy advice provided")
                passed += 1
            else:
                print(f"❌ {strategy.title()} - Missing strategy advice")
        
        print(f"\n🎯 Investment Strategies: {passed}/{total} passed")
        return passed == total
        
    except Exception as e:
        print(f"❌ Error testing investment strategies: {e}")
        return False

def test_personalized_advice():
    """Test personalized investment advice."""
    print("\n👤 Testing Personalized Advice...")
    
    try:
        from agents.chatbot_agent import InvestmentChatbotAgent
        
        chatbot = InvestmentChatbotAgent()
        
        personalized_questions = [
            "I'm 25 years old, what should I invest in?",
            "I'm planning for retirement, what's the best strategy?",
            "I want to buy a house in 5 years, how should I invest?",
            "I'm a young investor, what's your advice?"
        ]
        
        passed = 0
        total = len(personalized_questions)
        
        for question in personalized_questions:
            result = chatbot.run(user_message=question)
            response = result.get('response', '')
            
            if response and ('young' in response.lower() or 'retirement' in response.lower() or 'house' in response.lower()):
                print(f"✅ Personalized advice for: {question[:30]}...")
                passed += 1
            else:
                print(f"❌ Missing personalized advice for: {question[:30]}...")
        
        print(f"\n👤 Personalized Advice: {passed}/{total} passed")
        return passed == total
        
    except Exception as e:
        print(f"❌ Error testing personalized advice: {e}")
        return False

def test_suggestions():
    """Test follow-up suggestions."""
    print("\n💡 Testing Follow-up Suggestions...")
    
    try:
        from agents.chatbot_agent import InvestmentChatbotAgent
        
        chatbot = InvestmentChatbotAgent()
        
        test_questions = [
            "What is Beta?",
            "How to diversify my portfolio?",
            "What's a good Sharpe ratio?"
        ]
        
        passed = 0
        total = len(test_questions)
        
        for question in test_questions:
            result = chatbot.run(user_message=question)
            suggestions = result.get('suggestions', [])
            
            if len(suggestions) >= 3:  # Should have at least 3 suggestions
                print(f"✅ '{question[:20]}...' - {len(suggestions)} suggestions")
                passed += 1
            else:
                print(f"❌ '{question[:20]}...' - Only {len(suggestions)} suggestions")
        
        print(f"\n💡 Follow-up Suggestions: {passed}/{total} passed")
        return passed == total
        
    except Exception as e:
        print(f"❌ Error testing suggestions: {e}")
        return False

def test_chatbot_knowledge():
    """Test chatbot knowledge base."""
    print("\n📚 Testing Knowledge Base...")
    
    try:
        from agents.chatbot_agent import InvestmentChatbotAgent
        
        chatbot = InvestmentChatbotAgent()
        
        # Test knowledge base access
        if hasattr(chatbot, 'investment_knowledge'):
            knowledge = chatbot.investment_knowledge
            
            # Check risk metrics knowledge
            if 'risk_metrics' in knowledge and len(knowledge['risk_metrics']) >= 5:
                print("✅ Risk metrics knowledge base complete")
            else:
                print("❌ Risk metrics knowledge base incomplete")
                return False
            
            # Check investment strategies knowledge
            if 'investment_strategies' in knowledge and len(knowledge['investment_strategies']) >= 3:
                print("✅ Investment strategies knowledge base complete")
            else:
                print("❌ Investment strategies knowledge base incomplete")
                return False
            
            # Check FAQ responses
            if hasattr(chatbot, 'faq_responses') and len(chatbot.faq_responses) >= 5:
                print("✅ FAQ responses knowledge base complete")
            else:
                print("❌ FAQ responses knowledge base incomplete")
                return False
            
            return True
        else:
            print("❌ Knowledge base not found")
            return False
        
    except Exception as e:
        print(f"❌ Error testing knowledge base: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Investment Chatbot Tests...\n")
    
    tests = [
        ("Basic Functionality", test_chatbot_basic),
        ("Investment Questions", test_investment_questions),
        ("Risk Metrics", test_risk_metrics),
        ("Investment Strategies", test_investment_strategies),
        ("Personalized Advice", test_personalized_advice),
        ("Follow-up Suggestions", test_suggestions),
        ("Knowledge Base", test_chatbot_knowledge)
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
    print(f"Chatbot Test Results: {passed}/{total} tests passed")
    print(f"{'='*60}")
    
    if passed == total:
        print("🎉 All chatbot tests passed!")
        print("\n🤖 Chatbot Features Available:")
        print("• Investment Q&A with detailed explanations")
        print("• Risk metrics explanations with formulas")
        print("• Investment strategy recommendations")
        print("• Personalized advice based on user context")
        print("• Follow-up question suggestions")
        print("• Comprehensive knowledge base")
        print("• Interactive web interface")
        print("\n💬 Access the chatbot at: http://localhost:5000/chat")
    else:
        print("⚠️ Some tests failed. Please check the implementation.")
