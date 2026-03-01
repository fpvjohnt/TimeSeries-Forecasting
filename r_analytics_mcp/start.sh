#!/bin/bash
# Quick start script for R Analytics MCP Server

set -e

echo "=== R Analytics MCP Server Setup ==="
echo ""

# Check if R is installed
if ! command -v Rscript &> /dev/null; then
    echo "❌ Error: R is not installed or not in PATH"
    echo "Please install R from https://www.r-project.org/"
    exit 1
fi

echo "✓ R is installed: $(R --version | head -n1)"
echo ""

# Check if packages need to be installed
echo "Checking R packages..."
Rscript -e "
required <- c('jsonlite', 'plumber', 'forecast', 'lme4', 'nlme', 'ggplot2')
missing <- required[!sapply(required, requireNamespace, quietly = TRUE)]
if (length(missing) > 0) {
  cat('Missing packages:', paste(missing, collapse=', '), '\n')
  cat('Installing packages...\n')
  quit(status = 1)
} else {
  cat('✓ All required packages are installed\n')
}
"

# If packages are missing, install them
if [ $? -ne 0 ]; then
    echo ""
    echo "Installing R packages..."
    Rscript install_packages.R
fi

echo ""
echo "=== Starting R Analytics MCP Server ==="
echo ""

# Set default port if not set
export R_ANALYTICS_PORT=${R_ANALYTICS_PORT:-8888}

echo "Port: $R_ANALYTICS_PORT"
echo "URL: http://localhost:$R_ANALYTICS_PORT"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run the server
Rscript run_server.R
