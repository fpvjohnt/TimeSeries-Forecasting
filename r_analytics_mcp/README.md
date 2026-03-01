# R Analytics MCP Server

R-based statistical analysis server providing classical statistical tests, mixed models, forecasting, and reporting capabilities for the AI Analytics Orchestrator.

## Features

- **Time Series Forecasting**: ARIMA, ETS, TBATS, Prophet
- **Statistical Tests**: t-tests, ANOVA, chi-square, Wilcoxon, Kruskal-Wallis
- **Mixed Effects Models**: Linear and nonlinear mixed models (lme4, nlme)
- **Model Inference**: Linear, logistic, Poisson regression with detailed statistics
- **Statistical Reporting**: Automated report generation with visualizations
- **Cross-Validation**: Data consistency checks across multiple sources

## Installation

### Prerequisites

- R (>= 4.0.0)
- Rscript available in PATH

### Install Dependencies

```bash
cd r_analytics_mcp
Rscript install_packages.R
```

This will install all required and optional packages:
- jsonlite
- plumber
- forecast
- lme4
- nlme
- ggplot2
- prophet (optional)

## Running the Server

### Default (port 8888)
```bash
Rscript run_server.R
```

### Custom Port
```bash
export R_ANALYTICS_PORT=9999
Rscript run_server.R
```

### Background Process
```bash
nohup Rscript run_server.R > r_analytics.log 2>&1 &
```

## API Endpoints

### Health Check
```bash
curl http://localhost:8888/health
```

### Forecasting
```bash
curl -X POST http://localhost:8888/forecast \
  -H "Content-Type: application/json" \
  -d '{
    "data": [10, 12, 15, 18, 22, 25, 28, 30],
    "periods": 5,
    "method": "arima",
    "metric_name": "sales_forecast"
  }'
```

**Methods**: `arima`, `ets`, `prophet`, `tbats`

### Statistical Test
```bash
curl -X POST http://localhost:8888/statistical_test \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "group1": [23, 25, 27, 29],
      "group2": [30, 32, 35, 38]
    },
    "test_type": "t_test",
    "metric_name": "conversion_rate"
  }'
```

**Test Types**: `t_test`, `anova`, `wilcoxon`, `kruskal`, `chi_square`

### Mixed Model
```bash
curl -X POST http://localhost:8888/mixed_model \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "y": [1.2, 1.5, 2.3, 2.8],
      "x": [10, 20, 30, 40],
      "group": ["A", "A", "B", "B"]
    },
    "formula": "y ~ x",
    "random_effects": "(1|group)",
    "method": "lme4"
  }'
```

### Model Inference
```bash
curl -X POST http://localhost:8888/inference \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "y": [1.2, 1.5, 2.3, 2.8, 3.1],
      "x1": [10, 20, 30, 40, 50],
      "x2": [5, 15, 25, 35, 45]
    },
    "model_type": "linear",
    "formula": "y ~ x1 + x2"
  }'
```

**Model Types**: `linear`, `logistic`, `poisson`, `glm`

### Generate Report
```bash
curl -X POST http://localhost:8888/report \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "metric": [100, 120, 115, 130, 125, 140]
    },
    "report_type": "summary",
    "metric_name": "weekly_sales",
    "include_plots": true
  }'
```

### Cross-Validate
```bash
curl -X POST http://localhost:8888/cross_validate \
  -H "Content-Type: application/json" \
  -d '{
    "source_data": {
      "jira": 150,
      "sql": 148,
      "tableau": 152
    },
    "metric_name": "ticket_count"
  }'
```

## Integration with Orchestrator

The R Analytics MCP is automatically integrated into the orchestrator's consistency check workflow. Configure the endpoint:

```bash
export R_ANALYTICS_MCP_URL="http://localhost:8888"
```

The orchestrator will automatically:
1. Cross-validate data across sources using R statistical tests
2. Generate forecasts when sufficient historical data is available
3. Perform statistical significance testing on inconsistencies

## Development

### Adding New Endpoints

Edit `server.R` and add new Plumber endpoints:

```r
#* Your endpoint description
#* @post /your_endpoint
function(req, res) {
  # Your R code here
}
```

### Testing

```bash
# Test health endpoint
curl http://localhost:8888/health

# Test with sample data
curl -X POST http://localhost:8888/forecast \
  -H "Content-Type: application/json" \
  -d '{"data": [1,2,3,4,5], "periods": 2}'
```

## Troubleshooting

### Port Already in Use
```bash
# Change port
export R_ANALYTICS_PORT=9999
Rscript run_server.R
```

### Package Installation Issues
```bash
# Install packages manually
R
> install.packages("forecast")
> install.packages("lme4")
```

### Memory Issues with Large Datasets
Increase R memory limit in `run_server.R`:
```r
memory.limit(size = 8000)  # 8GB
```

## References

- [forecast package](https://pkg.robjhyndman.com/forecast/)
- [lme4 package](https://github.com/lme4/lme4)
- [plumber documentation](https://www.rplumber.io/)
- [prophet forecasting](https://facebook.github.io/prophet/)
