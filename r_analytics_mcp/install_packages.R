#!/usr/bin/env Rscript
# Install required R packages for R Analytics MCP Server

cat("Installing required R packages...\n\n")

# List of required packages
required_packages <- c(
  "jsonlite",     # JSON parsing
  "plumber",      # REST API framework
  "forecast",     # Time series forecasting (ARIMA, ETS, etc.)
  "lme4",         # Linear mixed-effects models
  "nlme",         # Nonlinear mixed-effects models
  "ggplot2"       # Plotting
)

# Optional packages
optional_packages <- c(
  "prophet",      # Facebook's forecasting library
  "tseries",      # Time series analysis
  "car",          # Companion to Applied Regression
  "lmerTest",     # Tests for mixed models
  "emmeans"       # Estimated marginal means
)

# Install required packages
for (pkg in required_packages) {
  if (!require(pkg, character.only = TRUE, quietly = TRUE)) {
    cat(paste("Installing", pkg, "...\n"))
    install.packages(pkg, repos = "https://cloud.r-project.org/", dependencies = TRUE)
  } else {
    cat(paste("✓", pkg, "already installed\n"))
  }
}

cat("\n")

# Install optional packages
for (pkg in optional_packages) {
  if (!require(pkg, character.only = TRUE, quietly = TRUE)) {
    cat(paste("Installing optional package", pkg, "...\n"))
    tryCatch({
      install.packages(pkg, repos = "https://cloud.r-project.org/", dependencies = TRUE)
      cat(paste("✓", pkg, "installed successfully\n"))
    }, error = function(e) {
      cat(paste("⚠", pkg, "installation failed (optional):", e$message, "\n"))
    })
  } else {
    cat(paste("✓", pkg, "already installed\n"))
  }
}

cat("\n✅ Package installation complete!\n")
