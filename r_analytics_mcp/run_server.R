#!/usr/bin/env Rscript
# Run script for R Analytics MCP Server

library(plumber)

# Get port from environment or default to 8888
port <- as.integer(Sys.getenv("R_ANALYTICS_PORT", "8888"))

cat("Starting R Analytics MCP Server on port", port, "...\n")
cat("Available endpoints:\n")
cat("  GET  /health           - Health check\n")
cat("  POST /forecast         - Time series forecasting\n")
cat("  POST /statistical_test - Statistical tests\n")
cat("  POST /mixed_model      - Mixed effects models\n")
cat("  POST /inference        - Model inference\n")
cat("  POST /report           - Generate reports\n")
cat("  POST /cross_validate   - Cross-validate data\n")
cat("\n")

# Load the API definition
pr <- plumb("server.R")

# Run the server
pr$run(host = "0.0.0.0", port = port)
