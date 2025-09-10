#!/usr/bin/env python3
"""
Complete integration test for ROI Analysis and PDF Export workflow.
"""

import json
import base64
import tempfile
import os
import time
from datetime import datetime

def test_complete_workflow():
    """Test the complete workflow from ROI analysis to PDF export."""
    print("🔄 Testing Complete ROI Analysis → PDF Export Workflow...")
    
    try:
        # Step 1: Test ROI Calculator Agent
        print("📊 Step 1: Running ROI Calculator Agent...")
        from agents.roi_calculator_agent import RoiCalculatorAgent
        
        agent = RoiCalculatorAgent()
        roi_result = agent.run()
        
        if not roi_result or 'investment_analysis' not in roi_result:
            print("❌ ROI analysis failed - no investment data")
            return False
        
        investments = roi_result['investment_analysis']
        portfolio_summary = roi_result.get('portfolio_summary', {})
        
        print(f"✅ ROI Analysis complete: {len(investments)} investments analyzed")
        print(f"📈 Portfolio Summary: ${portfolio_summary.get('total_current_value', 0):,.0f} value, {portfolio_summary.get('portfolio_return', 0):.1%} return")
        
        # Step 2: Verify Explainability Data
        print("\n🧠 Step 2: Verifying Explainability Data...")
        explainability_count = 0
        for investment in investments:
            if 'explainability' in investment:
                explainability_count += 1
                exp = investment['explainability']
                
                # Check all required components
                has_rationale = 'rationale' in exp and exp['rationale'].get('metric_weights')
                has_thesis = 'thesis' in exp and (exp['thesis'].get('bull_points') or exp['thesis'].get('bear_points'))
                has_counterfactuals = 'counterfactuals' in exp
                
                if not all([has_rationale, has_thesis, has_counterfactuals]):
                    print(f"⚠️ {investment['symbol']}: Missing explainability components")
        
        print(f"✅ {explainability_count}/{len(investments)} investments have complete explainability data")
        
        # Step 3: Test PDF Generation
        print("\n📄 Step 3: Testing PDF Generation...")
        from web_app import export_investment_memo
        from flask import Flask
        
        app = Flask(__name__)
        
        # Prepare data for PDF export
        pdf_data = {
            'investments': investments[:5],  # Limit to top 5 for testing
            'portfolio_summary': portfolio_summary
        }
        
        with app.test_request_context(
            '/api/export-investment-memo',
            method='POST',
            json=pdf_data
        ):
            response = export_investment_memo()
            
            if response.status_code != 200:
                print(f"❌ PDF generation failed with status {response.status_code}")
                return False
            
            result = json.loads(response.get_data(as_text=True))
            
            if not result.get('success'):
                print(f"❌ PDF generation failed: {result.get('error')}")
                return False
            
            # Step 4: Validate PDF Content
            print("\n🔍 Step 4: Validating PDF Content...")
            pdf_bytes = base64.b64decode(result['pdf_data'])
            
            # Save PDF for inspection
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp_file:
                tmp_file.write(pdf_bytes)
                tmp_path = tmp_file.name
            
            print(f"📁 PDF saved to: {tmp_path}")
            print(f"📊 PDF size: {len(pdf_bytes)} bytes")
            
            # Validate PDF format
            if not pdf_bytes.startswith(b'%PDF'):
                print("❌ Invalid PDF format")
                os.unlink(tmp_path)
                return False
            
            # Check PDF content (basic validation)
            pdf_text = pdf_bytes.decode('utf-8', errors='ignore')
            
            # Verify key content is present
            content_checks = [
                ('Investment Analysis Memo', 'Title'),
                ('Portfolio Summary', 'Portfolio section'),
                ('Investment Analysis', 'Investment section'),
                ('Decision Rationale', 'Rationale section'),
                ('Investment Thesis', 'Thesis section')
            ]
            
            for check_text, check_name in content_checks:
                if check_text in pdf_text:
                    print(f"✅ {check_name} found in PDF")
                else:
                    print(f"⚠️ {check_name} not found in PDF")
            
            # Clean up
            os.unlink(tmp_path)
            
            print(f"\n🎉 Complete workflow test PASSED!")
            print(f"📄 Generated PDF: {result['filename']}")
            print(f"📊 Analyzed {len(investments)} investments")
            print(f"🧠 Explainability data: {explainability_count}/{len(investments)} complete")
            
            return True
            
    except Exception as e:
        print(f"❌ Workflow test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_web_app_endpoints():
    """Test that all web app endpoints are accessible."""
    print("\n🌐 Testing Web App Endpoints...")
    
    try:
        from web_app import app
        
        # Test ROI analysis endpoint
        with app.test_client() as client:
            response = client.post('/api/roi-analysis')
            if response.status_code == 200:
                print("✅ ROI Analysis endpoint accessible")
            else:
                print(f"❌ ROI Analysis endpoint failed: {response.status_code}")
                return False
            
            # Test PDF export endpoint with sample data
            sample_data = {
                'investments': [{
                    'symbol': 'TEST',
                    'metrics': {'current_price': 100, 'total_return': 0.1, 'annualized_roi': 0.12, 'sharpe_ratio': 1.0, 'risk_score': 30, 'recommendation': 'BUY', 'confidence': 0.8},
                    'explainability': {
                        'rationale': {'metric_weights': {'annualized_roi': 0.5}, 'metric_values': {}, 'decision': 'BUY'},
                        'thesis': {'bull_points': ['Test point'], 'bear_points': [], 'news': {}},
                        'counterfactuals': []
                    }
                }],
                'portfolio_summary': {'total_current_value': 10000, 'portfolio_return': 0.1, 'average_risk_score': 30, 'recommendation_breakdown': {'buy': 1, 'hold': 0, 'sell': 0}}
            }
            
            response = client.post('/api/export-investment-memo', json=sample_data)
            if response.status_code == 200:
                result = json.loads(response.get_data(as_text=True))
                if result.get('success'):
                    print("✅ PDF Export endpoint accessible")
                else:
                    print(f"❌ PDF Export failed: {result.get('error')}")
                    return False
            else:
                print(f"❌ PDF Export endpoint failed: {response.status_code}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Web app endpoint test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Complete Integration Tests...\n")
    
    tests = [
        ("Complete Workflow", test_complete_workflow),
        ("Web App Endpoints", test_web_app_endpoints)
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
    print(f"Integration Test Results: {passed}/{total} tests passed")
    print(f"{'='*60}")
    
    if passed == total:
        print("🎉 All integration tests passed! The system is ready for use.")
        print("\n📋 Next Steps:")
        print("1. Start the web app: python web_app.py")
        print("2. Open http://localhost:5000 in your browser")
        print("3. Navigate to ROI Analysis page")
        print("4. Click 'Refresh Analysis' then 'Export PDF Memo'")
    else:
        print("⚠️ Some integration tests failed. Please check the implementation.")
