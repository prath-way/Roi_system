# PDF Export Guide - Investment Memo Generation

## Overview

The PDF export functionality allows users to generate professional investment memos containing comprehensive analysis, explainability data, and investment recommendations. This feature creates detailed PDF reports that can be shared with stakeholders, clients, or used for record-keeping.

## Features

### 📄 **Investment Memo Content**

The generated PDF includes:

1. **Title Page**
   - Professional header with generation timestamp
   - Clean, business-ready formatting

2. **Portfolio Summary**
   - Total portfolio value and return
   - Average risk score
   - Recommendation breakdown (Buy/Hold/Sell counts)

3. **Individual Investment Analysis**
   - Key metrics for each investment
   - Investment thesis (Bull/Bear cases)
   - Decision rationale with metric weights
   - Counterfactual analysis

### 🎯 **Explainability Integration**

The PDF incorporates all explainability features:

- **Investment Thesis Cards**: Auto-generated bull/bear theses
- **Recommendation Rationale**: Metric weights showing what drove decisions
- **Counterfactuals**: What needs to change for BUY recommendations

## How to Use

### 1. **Generate ROI Analysis**
   - Navigate to the ROI Analysis page
   - Click "Refresh Analysis" to load current data
   - Wait for the analysis to complete

### 2. **Export PDF Memo**
   - Once analysis is loaded, the "Export PDF Memo" button becomes enabled
   - Click the button to generate the PDF
   - The file will automatically download with timestamped filename

### 3. **File Naming Convention**
   - Format: `investment_memo_YYYYMMDD_HHMMSS.pdf`
   - Example: `investment_memo_20241221_143052.pdf`

## Technical Implementation

### Backend Components

#### **PDF Generation Endpoint**
```python
@app.route('/api/export-investment-memo', methods=['POST'])
def export_investment_memo():
    # Generates PDF using ReportLab
    # Returns base64-encoded PDF data
```

#### **Dependencies**
- `reportlab>=4.0` - PDF generation library
- `flask` - Web framework
- `base64` - Data encoding

### Frontend Components

#### **JavaScript Functions**
```javascript
// Export PDF memo
async function exportPDFMemo() {
    // Sends data to backend
    // Handles PDF download
    // Shows success/error messages
}
```

#### **UI Elements**
- Export button (enabled after data load)
- Loading states during generation
- Success toast notifications

## PDF Structure

### Page Layout
- **Page Size**: A4 (210mm × 297mm)
- **Margins**: 72 points (1 inch) on all sides
- **Font**: Helvetica family

### Content Sections

#### **1. Title Page**
```
Investment Analysis Memo
Generated on: December 21, 2024 at 2:30 PM
```

#### **2. Portfolio Summary Table**
| Metric | Value |
|--------|-------|
| Total Portfolio Value | $125,000.00 |
| Total Return | 20.0% |
| Average Risk Score | 40.0 |
| Buy Recommendations | 8 |
| Hold Recommendations | 3 |
| Sell Recommendations | 1 |

#### **3. Investment Analysis**
For each investment (top 10 by confidence):

**Header**: `1. AAPL - STRONG BUY`

**Metrics Table**:
| Metric | Value |
|--------|-------|
| Current Price | $150.25 |
| Total Return | 25.0% |
| Annualized ROI | 18.0% |
| Sharpe Ratio | 1.20 |
| Risk Score | 35 |
| Confidence | 85% |

**Investment Thesis**:
- **Bull Case**: Key positive factors
- **Bear Case**: Key risk factors

**Decision Rationale**:
- Metric weights showing contribution to decision
- Sorted by importance

**Counterfactuals**:
- What needs to change for BUY recommendation
- Specific metric targets

## Customization Options

### **Content Limits**
- Maximum 10 investments per PDF
- Top 3 bull/bear points per investment
- Top 3 counterfactuals per investment

### **Styling**
- Professional color scheme (dark blue headers)
- Consistent typography hierarchy
- Clean table formatting

### **Data Sources**
- Real-time ROI analysis data
- Explainability components from ROI agent
- Portfolio summary statistics

## Error Handling

### **Common Issues**
1. **No Data Available**: Button remains disabled until analysis is loaded
2. **Generation Failures**: Error messages displayed to user
3. **Download Issues**: Automatic cleanup of temporary files

### **Fallback Behavior**
- Graceful degradation if explainability data is missing
- Default values for incomplete metrics
- Error logging for debugging

## Testing

### **Test Script**
Run the test script to verify functionality:
```bash
python test_pdf_export.py
```

### **Test Coverage**
- PDF generation with sample data
- ROI agent explainability integration
- File format validation
- Error handling scenarios

## Future Enhancements

### **Potential Additions**
1. **Custom Templates**: User-selectable PDF layouts
2. **Email Integration**: Direct email sending
3. **Batch Export**: Multiple time periods
4. **Interactive Elements**: Clickable charts in PDF
5. **Watermarking**: Company branding options

### **Advanced Features**
- **Executive Summary**: High-level overview page
- **Risk Assessment**: Detailed risk analysis section
- **Performance Attribution**: Factor analysis breakdown
- **Scenario Analysis**: What-if scenarios

## Troubleshooting

### **PDF Won't Generate**
1. Check if ROI analysis is loaded
2. Verify browser supports blob downloads
3. Check console for JavaScript errors

### **PDF Content Issues**
1. Ensure explainability data is present
2. Verify investment data completeness
3. Check ReportLab installation

### **Performance Issues**
1. Limit number of investments in analysis
2. Reduce chart complexity
3. Optimize data processing

## Security Considerations

### **Data Privacy**
- PDFs contain sensitive financial data
- Temporary files are automatically cleaned up
- No data persistence on server

### **Access Control**
- PDF generation requires valid session
- Data validation on all inputs
- Error messages don't expose sensitive information

---

## Quick Start Checklist

- [ ] Install `reportlab>=4.0` dependency
- [ ] Load ROI analysis data
- [ ] Click "Export PDF Memo" button
- [ ] Verify PDF download and content
- [ ] Test with different investment scenarios

The PDF export feature provides a professional way to share investment analysis and explainability insights with stakeholders, making complex AI-driven decisions more accessible and actionable.
