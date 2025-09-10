#!/usr/bin/env python3
"""
Test script for PDF export functionality.
"""

import json
import base64
import tempfile
import os
from datetime import datetime

def test_pdf_export():
    """Test the PDF export functionality with sample data."""
    print("🧪 Testing PDF Export Functionality...")
    
    # Sample investment data
    sample_data = {
        "investments": [
            {
                "symbol": "AAPL",
                "metrics": {
                    "current_price": 150.25,
                    "total_return": 0.25,
                    "annualized_roi": 0.18,
                    "sharpe_ratio": 1.2,
                    "risk_score": 35,
                    "recommendation": "STRONG BUY",
                    "confidence": 0.85
                },
                "explainability": {
                    "rationale": {
                        "metric_weights": {
                            "annualized_roi": 0.35,
                            "sharpe_ratio": 0.25,
                            "inverse_risk": 0.20,
                            "inverse_drawdown": 0.15,
                            "inverse_volatility": 0.05
                        },
                        "metric_values": {
                            "annualized_roi": 0.18,
                            "sharpe_ratio": 1.2,
                            "risk_score": 35,
                            "max_drawdown": 0.12,
                            "volatility": 0.15
                        },
                        "decision": "STRONG BUY"
                    },
                    "thesis": {
                        "bull_points": [
                            "Strong revenue growth in services segment",
                            "Innovative product pipeline with AI integration",
                            "Robust balance sheet with significant cash reserves"
                        ],
                        "bear_points": [
                            "Supply chain risks in China",
                            "Regulatory scrutiny on App Store practices",
                            "Market saturation in smartphone segment"
                        ],
                        "news": {
                            "sentiment": "positive",
                            "confidence": 0.75,
                            "positive_count": 8,
                            "negative_count": 2
                        }
                    },
                    "counterfactuals": [
                        {
                            "metric": "annualized_roi",
                            "current": 0.18,
                            "target": 0.12,
                            "delta": -0.06,
                            "description": "Already exceeds BUY threshold"
                        }
                    ]
                }
            },
            {
                "symbol": "GOOGL",
                "metrics": {
                    "current_price": 2750.50,
                    "total_return": 0.15,
                    "annualized_roi": 0.12,
                    "sharpe_ratio": 0.8,
                    "risk_score": 45,
                    "recommendation": "BUY",
                    "confidence": 0.72
                },
                "explainability": {
                    "rationale": {
                        "metric_weights": {
                            "annualized_roi": 0.30,
                            "sharpe_ratio": 0.20,
                            "inverse_risk": 0.25,
                            "inverse_drawdown": 0.15,
                            "inverse_volatility": 0.10
                        },
                        "metric_values": {
                            "annualized_roi": 0.12,
                            "sharpe_ratio": 0.8,
                            "risk_score": 45,
                            "max_drawdown": 0.18,
                            "volatility": 0.20
                        },
                        "decision": "BUY"
                    },
                    "thesis": {
                        "bull_points": [
                            "Dominant position in search and advertising",
                            "Strong cloud computing growth",
                            "AI leadership with Gemini models"
                        ],
                        "bear_points": [
                            "Antitrust regulatory challenges",
                            "Competition from Microsoft in AI",
                            "Ad market cyclicality"
                        ],
                        "news": {
                            "sentiment": "neutral",
                            "confidence": 0.60,
                            "positive_count": 5,
                            "negative_count": 5
                        }
                    },
                    "counterfactuals": []
                }
            }
        ],
        "portfolio_summary": {
            "total_current_value": 125000.00,
            "portfolio_return": 0.20,
            "average_risk_score": 40.0,
            "recommendation_breakdown": {
                "buy": 8,
                "hold": 3,
                "sell": 1
            }
        }
    }
    
    try:
        # Test the PDF generation function
        from web_app import export_investment_memo
        from flask import Flask, request
        
        # Create a test Flask app
        app = Flask(__name__)
        
        with app.test_request_context(
            '/api/export-investment-memo',
            method='POST',
            json=sample_data
        ):
            response = export_investment_memo()
            
            if response.status_code == 200:
                result = json.loads(response.get_data(as_text=True))
                
                if result.get('success'):
                    print("✅ PDF generation successful!")
                    print(f"📄 Filename: {result.get('filename')}")
                    
                    # Test PDF content
                    pdf_data = result.get('pdf_data')
                    if pdf_data:
                        # Decode and save PDF for inspection
                        pdf_bytes = base64.b64decode(pdf_data)
                        
                        # Save to temporary file
                        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp_file:
                            tmp_file.write(pdf_bytes)
                            tmp_path = tmp_file.name
                        
                        print(f"📁 PDF saved to: {tmp_path}")
                        print(f"📊 PDF size: {len(pdf_bytes)} bytes")
                        
                        # Check if PDF is valid (starts with PDF header)
                        if pdf_bytes.startswith(b'%PDF'):
                            print("✅ PDF format is valid")
                        else:
                            print("❌ PDF format appears invalid")
                        
                        # Clean up
                        os.unlink(tmp_path)
                        
                        return True
                    else:
                        print("❌ No PDF data in response")
                        return False
                else:
                    print(f"❌ PDF generation failed: {result.get('error')}")
                    return False
            else:
                print(f"❌ HTTP error: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Error testing PDF export: {e}")
        return False

def test_roi_agent_integration():
    """Test that ROI agent includes explainability data."""
    print("\n🔍 Testing ROI Agent Explainability Integration...")
    
    try:
        from agents.roi_calculator_agent import RoiCalculatorAgent
        
        agent = RoiCalculatorAgent()
        result = agent.run()
        
        if 'investment_analysis' in result:
            investments = result['investment_analysis']
            
            # Check if explainability data is present
            explainability_count = 0
            for investment in investments:
                if 'explainability' in investment:
                    explainability_count += 1
                    
                    # Check for required explainability components
                    exp = investment['explainability']
                    has_rationale = 'rationale' in exp
                    has_thesis = 'thesis' in exp
                    has_counterfactuals = 'counterfactuals' in exp
                    
                    if has_rationale and has_thesis and has_counterfactuals:
                        print(f"✅ {investment['symbol']}: Complete explainability data")
                    else:
                        print(f"⚠️ {investment['symbol']}: Missing explainability components")
                        print(f"   Rationale: {has_rationale}, Thesis: {has_thesis}, Counterfactuals: {has_counterfactuals}")
            
            print(f"📊 {explainability_count}/{len(investments)} investments have explainability data")
            return explainability_count > 0
        else:
            print("❌ No investment analysis in ROI agent result")
            return False
            
    except Exception as e:
        print(f"❌ Error testing ROI agent integration: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting PDF Export Tests...\n")
    
    tests = [
        ("PDF Export Functionality", test_pdf_export),
        ("ROI Agent Explainability", test_roi_agent_integration)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"Testing: {test_name}")
        print(f"{'='*50}")
        
        if test_func():
            passed += 1
            print(f"✅ {test_name}: PASSED")
        else:
            print(f"❌ {test_name}: FAILED")
    
    print(f"\n{'='*50}")
    print(f"Test Results: {passed}/{total} tests passed")
    print(f"{'='*50}")
    
    if passed == total:
        print("🎉 All tests passed! PDF export functionality is working correctly.")
    else:
        print("⚠️ Some tests failed. Please check the implementation.")
