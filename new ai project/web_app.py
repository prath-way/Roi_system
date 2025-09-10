import os
import sys
import json
from datetime import datetime
from typing import Dict, Any, List

from flask import Flask, render_template, jsonify, request, send_from_directory, url_for, redirect
from flask_cors import CORS
from datetime import datetime
import json
import os
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
import base64

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
	sys.path.insert(0, PROJECT_ROOT)

# Import our orchestrator
from core.orchestrator import MultiAgentOrchestrator
from main import _build_agents

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# Global orchestrator instance
orchestrator = None

def get_orchestrator():
	"""Get or create orchestrator instance."""
	global orchestrator
	if orchestrator is None:
		agents = _build_agents()
		orchestrator = MultiAgentOrchestrator(agents=agents, output_dir="output")
	return orchestrator

# Page routes
@app.route('/')
def dashboard():
	return render_template('index.html')

@app.route('/agents')
def agents_page():
	return render_template('agents.html')

@app.route('/budget')

def budget_page():
	return render_template('budget.html')

@app.route('/explainability')
def explainability():
    """Explainability page."""
    return render_template('explainability.html')

@app.route('/chat')
def chat():
    """AI Investment Advisor Chat page."""
    return render_template('chat.html')

@app.route('/roi-analysis')
def roi_analysis_page():
	return render_template('roi_analysis.html')

# API routes
@app.route('/api/run-agents', methods=['POST'])
def run_agents():
	"""Run all agents and return results."""
	try:
		orch = get_orchestrator()
		results = orch.run_all()
		response_data = {
			'timestamp': datetime.now().isoformat(),
			'results': results,
			'summary': {
				'total_agents': len(results),
				'avg_confidence': sum(r.get('confidence', 0) for r in results) / len(results) if results else 0,
				'has_sentiment': any('sentiment_avg' in r for r in results)
			}
		}
		return jsonify(response_data)
	except Exception as e:
		return jsonify({'error': str(e)}), 500

@app.route('/api/export', methods=['POST'])
def export_results():
	"""Export results to JSON/CSV."""
	try:
		data = request.get_json()
		format_type = data.get('format', 'json') if isinstance(data, dict) else 'json'
		orch = get_orchestrator()
		results = orch.run_all()
		if format_type == 'json':
			filepath = orch.save_json(results)
		elif format_type == 'csv':
			filepath = orch.save_csv(results)
		else:
			return jsonify({'error': 'Invalid format'}), 400
		return jsonify({'success': True, 'filepath': filepath, 'filename': os.path.basename(filepath)})
	except Exception as e:
		return jsonify({'error': str(e)}), 500

@app.route('/api/agent/<agent_name>', methods=['POST'])
def run_single_agent(agent_name):
	"""Run a specific agent by name. Matches robustly ignoring symbols."""
	try:
		def _norm(n: str) -> str:
			return ''.join(ch for ch in n.lower() if ch.isalnum())

		orch = get_orchestrator()
		agents = orch.agents
		target_agent = None

		target_norm = _norm(agent_name)

		for agent in agents:
			compare_norm = _norm(agent.name)
			if target_norm == compare_norm or target_norm in compare_norm or compare_norm in target_norm:
				target_agent = agent
				break

		if not target_agent:
			return jsonify({'error': f'Agent {agent_name} not found'}), 404

		result = target_agent.run()
		return jsonify({'timestamp': datetime.now().isoformat(), 'result': result})
	except Exception as e:
		return jsonify({'error': str(e)}), 500

@app.route('/api/run-single-agent/<agent_name>', methods=['POST'])
def run_single_agent_alt(agent_name):
	"""Alternative endpoint for running a specific agent by name."""
	return run_single_agent(agent_name)

@app.route('/api/roi-analysis', methods=['POST'])
def roi_analysis_api():
	"""Dedicated endpoint for the ROI Analysis page."""
	try:
		orch = get_orchestrator()
		# Try to reuse an existing ROI calculator if present
		target_agent = None
		for agent in orch.agents:
			if 'roi calculator' in agent.name.lower():
				target_agent = agent
				break
		if target_agent is None:
			from agents.roi_calculator_agent import RoiCalculatorAgent
			target_agent = RoiCalculatorAgent()
		result = target_agent.run()
		return jsonify({'timestamp': datetime.now().isoformat(), 'result': result})
	except Exception as e:
		return jsonify({'error': str(e)}), 500

@app.route('/api/export-investment-memo', methods=['POST'])
def export_investment_memo():
	"""Export investment analysis as PDF memo."""
	try:
		data = request.get_json()
		if not data or 'investments' not in data:
			return jsonify({'error': 'No investment data provided'}), 400
		
		investments = data['investments']
		portfolio_summary = data.get('portfolio_summary', {})
		
		# Create PDF
		buffer = BytesIO()
		doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
		
		# Get styles
		styles = getSampleStyleSheet()
		title_style = ParagraphStyle(
			'CustomTitle',
			parent=styles['Heading1'],
			fontSize=24,
			spaceAfter=30,
			alignment=TA_CENTER,
			textColor=colors.darkblue
		)
		heading_style = ParagraphStyle(
			'CustomHeading',
			parent=styles['Heading2'],
			fontSize=16,
			spaceAfter=12,
			spaceBefore=20,
			textColor=colors.darkblue
		)
		normal_style = styles['Normal']
		small_style = ParagraphStyle(
			'Small',
			parent=styles['Normal'],
			fontSize=10,
			spaceAfter=6
		)
		
		# Build story
		story = []
		
		# Title page
		story.append(Paragraph("Investment Analysis Memo", title_style))
		story.append(Spacer(1, 20))
		story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", normal_style))
		story.append(Spacer(1, 30))
		
		# Portfolio Summary
		if portfolio_summary:
			story.append(Paragraph("Portfolio Summary", heading_style))
			summary_data = [
				['Metric', 'Value'],
				['Total Portfolio Value', f"${portfolio_summary.get('total_current_value', 0):,.2f}"],
				['Total Return', f"{portfolio_summary.get('portfolio_return', 0):.2%}"],
				['Average Risk Score', f"{portfolio_summary.get('average_risk_score', 0):.1f}"],
				['Buy Recommendations', str(portfolio_summary.get('recommendation_breakdown', {}).get('buy', 0))],
				['Hold Recommendations', str(portfolio_summary.get('recommendation_breakdown', {}).get('hold', 0))],
				['Sell Recommendations', str(portfolio_summary.get('recommendation_breakdown', {}).get('sell', 0))]
			]
			summary_table = Table(summary_data, colWidths=[2*inch, 3*inch])
			summary_table.setStyle(TableStyle([
				('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
				('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
				('ALIGN', (0, 0), (-1, -1), 'LEFT'),
				('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
				('FONTSIZE', (0, 0), (-1, 0), 12),
				('BOTTOMPADDING', (0, 0), (-1, 0), 12),
				('BACKGROUND', (0, 1), (-1, -1), colors.beige),
				('GRID', (0, 0), (-1, -1), 1, colors.black)
			]))
			story.append(summary_table)
			story.append(PageBreak())
		
		# Investment Analysis
		story.append(Paragraph("Investment Analysis & Recommendations", heading_style))
		
		for i, investment in enumerate(investments[:10]):  # Limit to top 10
			symbol = investment.get('symbol', 'Unknown')
			metrics = investment.get('metrics', {})
			explainability = investment.get('explainability', {})
			
			# Investment header
			story.append(Paragraph(f"{i+1}. {symbol} - {metrics.get('recommendation', 'N/A')}", heading_style))
			
			# Key metrics table
			metrics_data = [
				['Metric', 'Value'],
				['Current Price', f"${metrics.get('current_price', 0):.2f}"],
				['Total Return', f"{metrics.get('total_return', 0):.2%}"],
				['Annualized ROI', f"{metrics.get('annualized_roi', 0):.2%}"],
				['Sharpe Ratio', f"{metrics.get('sharpe_ratio', 0):.2f}"],
				['Risk Score', f"{metrics.get('risk_score', 0):.1f}"],
				['Confidence', f"{metrics.get('confidence', 0):.1%}"]
			]
			metrics_table = Table(metrics_data, colWidths=[1.5*inch, 1.5*inch])
			metrics_table.setStyle(TableStyle([
				('BACKGROUND', (0, 0), (-1, 0), colors.grey),
				('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
				('ALIGN', (0, 0), (-1, -1), 'LEFT'),
				('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
				('FONTSIZE', (0, 0), (-1, 0), 10),
				('BOTTOMPADDING', (0, 0), (-1, 0), 8),
				('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
				('GRID', (0, 0), (-1, -1), 0.5, colors.black)
			]))
			story.append(metrics_table)
			story.append(Spacer(1, 12))
			
			# Investment Thesis
			thesis = explainability.get('thesis', {})
			if thesis:
				story.append(Paragraph("Investment Thesis", ParagraphStyle('SubHeading', parent=styles['Heading3'], fontSize=14, spaceAfter=8)))
				
				# Bull points
				bull_points = thesis.get('bull_points', [])
				if bull_points:
					story.append(Paragraph("Bull Case:", ParagraphStyle('Bold', parent=normal_style, fontSize=12, spaceAfter=6)))
					for point in bull_points[:3]:  # Limit to top 3
						story.append(Paragraph(f"• {point}", small_style))
					story.append(Spacer(1, 8))
				
				# Bear points
				bear_points = thesis.get('bear_points', [])
				if bear_points:
					story.append(Paragraph("Bear Case:", ParagraphStyle('Bold', parent=normal_style, fontSize=12, spaceAfter=6)))
					for point in bear_points[:3]:  # Limit to top 3
						story.append(Paragraph(f"• {point}", small_style))
					story.append(Spacer(1, 8))
			
			# Decision Rationale
			rationale = explainability.get('rationale', {})
			if rationale and rationale.get('metric_weights'):
				story.append(Paragraph("Decision Rationale", ParagraphStyle('SubHeading', parent=styles['Heading3'], fontSize=14, spaceAfter=8)))
				weights = rationale.get('metric_weights', {})
				weights_data = [['Metric', 'Weight']]
				for metric, weight in sorted(weights.items(), key=lambda x: x[1], reverse=True):
					metric_name = metric.replace('_', ' ').title()
					weights_data.append([metric_name, f"{weight:.1%}"])
				
				weights_table = Table(weights_data, colWidths=[2*inch, 1*inch])
				weights_table.setStyle(TableStyle([
					('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
					('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
					('ALIGN', (0, 0), (-1, -1), 'LEFT'),
					('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
					('FONTSIZE', (0, 0), (-1, 0), 10),
					('BOTTOMPADDING', (0, 0), (-1, 0), 8),
					('BACKGROUND', (0, 1), (-1, -1), colors.white),
					('GRID', (0, 0), (-1, -1), 0.5, colors.black)
				]))
				story.append(weights_table)
				story.append(Spacer(1, 12))
			
			# Counterfactuals
			counterfactuals = explainability.get('counterfactuals', [])
			if counterfactuals:
				story.append(Paragraph("What Needs to Change for BUY Recommendation:", ParagraphStyle('SubHeading', parent=styles['Heading3'], fontSize=14, spaceAfter=8)))
				for cf in counterfactuals[:3]:  # Limit to top 3
					story.append(Paragraph(f"• {cf.get('description', '')}", small_style))
				story.append(Spacer(1, 12))
			
			# Add page break between investments (except last one)
			if i < len(investments[:10]) - 1:
				story.append(PageBreak())
		
		# Build PDF
		doc.build(story)
		buffer.seek(0)
		
		# Return PDF as base64
		pdf_data = base64.b64encode(buffer.getvalue()).decode()
		
		return jsonify({
			'success': True,
			'pdf_data': pdf_data,
			'filename': f"investment_memo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
		})
		
	except Exception as e:
		return jsonify({'error': str(e)}), 500


@app.route('/api/chat', methods=['POST'])
def chat_with_bot():
    """Chat with the investment AI chatbot."""
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'No message provided'}), 400

        user_message = data['message']
        user_context = data.get('context', {})
        user_id = data.get('user_id', 'anonymous')

        # Initialize chatbot agent
        from agents.chatbot_agent import InvestmentChatbotAgent
        chatbot = InvestmentChatbotAgent()
        
        # Get response from chatbot
        result = chatbot.run(user_message=user_message, user_context=user_context)
        
        return jsonify({
            'success': True,
            'response': result.get('response', 'I apologize, but I couldn\'t process your request.'),
            'suggestions': result.get('suggestions', []),
            'confidence': result.get('confidence', 0.0),
            'keywords': result.get('keywords', []),
            'timestamp': result.get('timestamp', datetime.now().isoformat())
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/static/<path:filename>')
def static_files(filename):
	return send_from_directory('static', filename)

if __name__ == '__main__':
	app.run(debug=True, host='0.0.0.0', port=5000)
