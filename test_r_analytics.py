#!/usr/bin/env python3
"""
Test script to demonstrate R Analytics MCP integration.
This script tests the R Analytics client independently.
"""

import sys
from orchestrator.mcp_clients import RAnalyticsMCPClient
import json

def test_forecast():
    """Test time series forecasting."""
    print("\n=== Testing Time Series Forecasting ===")
    client = RAnalyticsMCPClient()
    
    # Sample time series data (e.g., weekly ticket counts)
    data = [100, 105, 110, 108, 115, 120, 118, 125, 130, 128]
    
    result = client.forecast_timeseries(
        data=data,
        periods=5,
        method="arima",
        metric_name="weekly_tickets"
    )
    
    print(f"Analysis Type: {result.analysis_type}")
    print(f"Metric: {result.metric_name}")
    print(f"Status: {result.metadata.get('status')}")
    
    if result.forecast_values:
        print(f"Forecast values: {result.forecast_values}")
        print(f"Confidence intervals: {result.confidence_intervals}")
    else:
        print(f"Error: {result.metadata}")
    
    return result

def test_statistical_test():
    """Test statistical hypothesis testing."""
    print("\n=== Testing Statistical Test (t-test) ===")
    client = RAnalyticsMCPClient()
    
    # Compare two groups (e.g., response times before and after change)
    data = {
        "before": [23.5, 25.1, 24.8, 26.2, 23.9],
        "after": [20.1, 19.8, 21.2, 20.5, 19.9]
    }
    
    result = client.statistical_test(
        data=data,
        test_type="t_test",
        metric_name="response_time_comparison"
    )
    
    print(f"Analysis Type: {result.analysis_type}")
    print(f"Test Type: {result.metadata.get('test_type')}")
    print(f"Status: {result.metadata.get('status')}")
    
    if result.test_statistic:
        print(f"Test Statistic: {result.test_statistic}")
        print(f"P-value: {result.p_value}")
        print(f"Interpretation: {result.metadata.get('interpretation')}")
    else:
        print(f"Error: {result.metadata}")
    
    return result

def test_cross_validation():
    """Test cross-validation across data sources."""
    print("\n=== Testing Cross-Validation ===")
    client = RAnalyticsMCPClient()
    
    # Simulate metrics from different sources
    source_data = {
        "jira": 150,
        "sql_database": 148,
        "tableau": 152,
        "looker": 149
    }
    
    result = client.cross_validate_data(
        source_data=source_data,
        metric_name="ticket_count_validation"
    )
    
    print(f"Analysis Type: {result.analysis_type}")
    print(f"Metric: {result.metric_name}")
    print(f"Status: {result.metadata.get('status')}")
    
    if result.metadata.get('status') == 'success':
        print(f"Correlations: {result.metadata.get('correlation_matrix')}")
        discrepancies = result.metadata.get('discrepancies', [])
        print(f"Discrepancies found: {len(discrepancies)}")
        for disc in discrepancies:
            print(f"  - {disc}")
        recommendations = result.metadata.get('recommendations', [])
        print(f"Recommendations:")
        for rec in recommendations:
            print(f"  - {rec}")
    else:
        print(f"Error/Status: {result.metadata}")
    
    return result

def test_model_inference():
    """Test linear model inference."""
    print("\n=== Testing Model Inference ===")
    client = RAnalyticsMCPClient()
    
    # Sample data for linear regression
    data = {
        "y": [10, 15, 20, 25, 30, 35],
        "x1": [1, 2, 3, 4, 5, 6],
        "x2": [2, 4, 6, 8, 10, 12]
    }
    
    result = client.model_inference(
        data=data,
        model_type="linear",
        formula="y ~ x1 + x2",
        metric_name="metric_prediction"
    )
    
    print(f"Analysis Type: {result.analysis_type}")
    print(f"Model Type: {result.metadata.get('model_type')}")
    print(f"Status: {result.metadata.get('status')}")
    
    if result.metadata.get('status') == 'success':
        print(f"R-squared: {result.metadata.get('r_squared')}")
        print(f"Adjusted R-squared: {result.metadata.get('adj_r_squared')}")
        print(f"Coefficients: {result.metadata.get('coefficients')}")
    else:
        print(f"Error: {result.metadata}")
    
    return result

def test_report_generation():
    """Test statistical report generation."""
    print("\n=== Testing Report Generation ===")
    client = RAnalyticsMCPClient()
    
    # Sample data
    data = {
        "values": [100, 105, 110, 95, 120, 115, 130, 125, 140, 135]
    }
    
    result = client.generate_report(
        data=data,
        report_type="summary",
        metric_name="performance_metrics",
        include_plots=True
    )
    
    print(f"Analysis Type: {result.analysis_type}")
    print(f"Report Type: {result.metadata.get('report_type')}")
    print(f"Status: {result.metadata.get('status')}")
    
    if result.metadata.get('status') == 'success':
        stats = result.metadata.get('statistics', {})
        print(f"Statistics:")
        for key, value in stats.items():
            print(f"  {key}: {value}")
        if result.plot_path:
            print(f"Plot saved to: {result.plot_path}")
    else:
        print(f"Error: {result.metadata}")
    
    return result

def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("R Analytics MCP Client Test Suite")
    print("="*60)
    
    try:
        # Test each functionality
        test_forecast()
        test_statistical_test()
        test_cross_validation()
        test_model_inference()
        test_report_generation()
        
        print("\n" + "="*60)
        print("✅ All tests completed!")
        print("="*60 + "\n")
        
        print("NOTE: If you see 'disabled' or 'error' status, make sure:")
        print("  1. R Analytics MCP server is running (cd r_analytics_mcp && ./start.sh)")
        print("  2. R_ANALYTICS_MCP_URL is set correctly (default: http://localhost:8888)")
        print("  3. Required R packages are installed (Rscript r_analytics_mcp/install_packages.R)")
        
    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
