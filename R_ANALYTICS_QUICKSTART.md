# R Analytics MCP Quick Start Guide

This guide will help you get the R Analytics MCP server up and running quickly.

## Prerequisites

- **R** (>= 4.0.0) installed on your system
- **Python** (>= 3.8) for the orchestrator
- **Rscript** available in your PATH

### Check R Installation

```bash
R --version
Rscript --version
```

If R is not installed, download from: https://www.r-project.org/

## Quick Start (3 Steps)

### 1. Install R Packages

```bash
cd r_analytics_mcp
Rscript install_packages.R
```

This installs:
- jsonlite (JSON parsing)
- plumber (REST API framework)
- forecast (time series forecasting)
- lme4 (mixed models)
- nlme (nonlinear mixed models)
- ggplot2 (plotting)
- prophet (optional - Facebook's forecasting)

### 2. Start the R Analytics Server

```bash
./start.sh
```

Or manually:
```bash
Rscript run_server.R
```

The server will start on port **8888** by default.

### 3. Test the Integration

Open a new terminal and run:

```bash
cd ..  # Back to project root
python3 test_r_analytics.py
```

## Configuration

### Custom Port

```bash
export R_ANALYTICS_PORT=9999
export R_ANALYTICS_MCP_URL="http://localhost:9999"
./start.sh
```

### Running in Background

```bash
nohup ./start.sh > r_analytics.log 2>&1 &
```

### Stop Background Process

```bash
# Find the process
ps aux | grep run_server.R

# Kill it
kill <PID>
```

## Integration with Orchestrator

The R Analytics MCP is automatically integrated into the orchestrator's consistency check workflow.

### Run Consistency Check with R Analytics

```bash
python3 -m orchestrator.main run_consistency_check
```

The orchestrator will automatically:
1. ✅ Pull metrics from Jira
2. ✅ Query SQL database
3. ✅ Cross-validate data using R statistical tests
4. ✅ Generate forecasts when sufficient historical data exists
5. ✅ Detect statistical inconsistencies

### Disable R Analytics (Optional)

Set the environment variable:
```bash
export R_ANALYTICS_MCP_ENABLED=false
```

Or in Python code:
```python
from orchestrator.config import config
config.r_analytics_mcp_enabled = False
```

## What R Analytics Provides

### 1. Time Series Forecasting
- **ARIMA** - Auto-regressive integrated moving average
- **ETS** - Exponential smoothing state space model
- **TBATS** - Trigonometric seasonality, Box-Cox transformation, ARMA errors, Trend, and Seasonal components
- **Prophet** - Facebook's forecasting algorithm (optional)

### 2. Statistical Tests
- **t-test** - Compare means of two groups
- **ANOVA** - Compare means of multiple groups
- **chi-square** - Test independence in contingency tables
- **Wilcoxon** - Non-parametric alternative to t-test
- **Kruskal-Wallis** - Non-parametric alternative to ANOVA

### 3. Mixed Effects Models
- **lme4** - Linear mixed-effects models
- **nlme** - Nonlinear mixed-effects models
- Hierarchical/multilevel modeling
- Random effects estimation

### 4. Model Inference
- Linear regression
- Logistic regression
- Poisson regression
- Generalized linear models (GLM)
- Full coefficient statistics with p-values and confidence intervals

### 5. Cross-Validation
- Validate consistency across data sources
- Detect statistical discrepancies
- Correlation analysis
- Automated recommendations

### 6. Statistical Reporting
- Summary statistics
- Diagnostic plots
- Distribution analysis
- Q-Q plots, histograms, boxplots

## Example Usage

### From Python Orchestrator

```python
from orchestrator.mcp_clients import RAnalyticsMCPClient

client = RAnalyticsMCPClient()

# Forecast
result = client.forecast_timeseries(
    data=[100, 105, 110, 115, 120],
    periods=5,
    method="arima"
)
print(result.forecast_values)

# Statistical test
result = client.statistical_test(
    data={"before": [23, 25, 27], "after": [20, 22, 21]},
    test_type="t_test"
)
print(f"P-value: {result.p_value}")

# Cross-validate
result = client.cross_validate_data(
    source_data={"jira": 150, "sql": 148, "tableau": 152}
)
print(result.metadata['recommendations'])
```

### Direct API Calls

```bash
# Health check
curl http://localhost:8888/health

# Forecast
curl -X POST http://localhost:8888/forecast \
  -H "Content-Type: application/json" \
  -d '{
    "data": [100, 105, 110, 115, 120],
    "periods": 5,
    "method": "arima"
  }'

# Statistical test
curl -X POST http://localhost:8888/statistical_test \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "group1": [23, 25, 27, 29],
      "group2": [30, 32, 35, 38]
    },
    "test_type": "t_test"
  }'
```

## Troubleshooting

### Port Already in Use

```bash
# Check what's using the port
lsof -i :8888

# Change port
export R_ANALYTICS_PORT=9999
./start.sh
```

### Package Installation Fails

```bash
# Install manually in R
R
> install.packages("forecast")
> install.packages("lme4")
> q()
```

### Server Not Responding

1. Check if server is running: `ps aux | grep run_server.R`
2. Check logs: `tail -f r_analytics.log` (if running in background)
3. Verify port: `netstat -an | grep 8888`
4. Test health endpoint: `curl http://localhost:8888/health`

### Orchestrator Can't Connect

1. Verify R Analytics server is running
2. Check URL configuration: `echo $R_ANALYTICS_MCP_URL`
3. Test connection: `curl http://localhost:8888/health`
4. Check firewall settings (if remote)

## Performance Tips

### Memory Management

For large datasets, increase R memory limit in `run_server.R`:

```r
memory.limit(size = 8000)  # 8GB
```

### Timeout Configuration

Default timeout is 60 seconds. Adjust in orchestrator config:

```python
from orchestrator.config import config
config.r_analytics_timeout = 120  # 2 minutes
```

### Caching

R Analytics doesn't cache results by default. For repeated analyses, consider adding caching logic in your workflow.

## Next Steps

1. **Explore Examples**: Run `python3 test_r_analytics.py` to see all features
2. **Read API Documentation**: See `r_analytics_mcp/README.md`
3. **Customize Workflows**: Modify `orchestrator/agents.py` to add R analytics to other workflows
4. **Add New Endpoints**: Edit `r_analytics_mcp/server.R` to add custom R functions

## Support

For more information:
- R Analytics documentation: `r_analytics_mcp/README.md`
- Main project README: `README.md`
- Architecture details: `WARP.md`
- Test examples: `test_r_analytics.py`

## Summary

✅ R Analytics MCP adds powerful statistical capabilities to your orchestrator:
- **Forecasting** for predictive analytics
- **Statistical tests** for validation
- **Mixed models** for complex hierarchical data
- **Cross-validation** for data quality assurance
- **Automated reporting** for insights

The integration is seamless - just start the server and run your consistency checks!
