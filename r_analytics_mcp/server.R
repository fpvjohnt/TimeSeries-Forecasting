# R Analytics MCP Server
# Provides statistical analysis, forecasting, mixed models, and reporting
# via HTTP API for integration with AI Analytics Orchestrator

library(jsonlite)
library(plumber)
library(forecast)
library(lme4)
library(nlme)
library(ggplot2)

# Load additional packages quietly
suppressPackageStartupMessages({
  if (require("prophet", quietly = TRUE)) {
    library(prophet)
  }
})

#* @apiTitle R Analytics MCP Server
#* @apiDescription Statistical analysis server providing forecasting, testing, mixed models, and reporting
#* @apiVersion 1.0.0

#* Health check endpoint
#* @get /health
function() {
  list(
    status = "healthy",
    timestamp = Sys.time(),
    server = "R Analytics MCP",
    version = "1.0.0"
  )
}

#* Time series forecasting
#* @param data:list Historical time series data
#* @param periods:int Number of periods to forecast
#* @param method:string Forecasting method (arima, ets, prophet, tbats)
#* @param metric_name:string Name of the metric
#* @post /forecast
function(req, res, data = NULL, periods = 7, method = "arima", metric_name = "forecast") {
  tryCatch({
    body <- jsonlite::fromJSON(req$postBody)
    data <- body$data
    periods <- as.integer(body$periods %||% 7)
    method <- body$method %||% "arima"
    metric_name <- body$metric_name %||% "forecast"
    
    if (is.null(data) || length(data) < 3) {
      res$status <- 400
      return(list(
        error = "Insufficient data for forecasting. Need at least 3 data points.",
        status = "error"
      ))
    }
    
    # Convert to time series
    ts_data <- ts(data)
    
    # Perform forecast based on method
    forecast_obj <- switch(
      tolower(method),
      "arima" = forecast(auto.arima(ts_data), h = periods),
      "ets" = forecast(ets(ts_data), h = periods),
      "tbats" = forecast(tbats(ts_data), h = periods),
      "prophet" = {
        if (require("prophet", quietly = TRUE)) {
          df <- data.frame(
            ds = seq.Date(from = Sys.Date() - length(data) + 1, to = Sys.Date(), by = "day"),
            y = data
          )
          m <- prophet(df, daily.seasonality = FALSE)
          future <- make_future_dataframe(m, periods = periods)
          predict(m, future)
        } else {
          forecast(auto.arima(ts_data), h = periods)
        }
      },
      forecast(auto.arima(ts_data), h = periods)
    )
    
    # Extract forecast values and confidence intervals
    if (method == "prophet" && is.data.frame(forecast_obj)) {
      forecast_values <- tail(forecast_obj$yhat, periods)
      lower_80 <- tail(forecast_obj$yhat_lower, periods)
      upper_80 <- tail(forecast_obj$yhat_upper, periods)
      lower_95 <- lower_80  # Prophet doesn't provide 95% CI by default
      upper_95 <- upper_80
    } else {
      forecast_values <- as.numeric(forecast_obj$mean)
      lower_80 <- as.numeric(forecast_obj$lower[, "80%"])
      upper_80 <- as.numeric(forecast_obj$upper[, "80%"])
      lower_95 <- as.numeric(forecast_obj$lower[, "95%"])
      upper_95 <- as.numeric(forecast_obj$upper[, "95%"])
    }
    
    # Generate plot
    plot_path <- tempfile(fileext = ".png")
    png(plot_path, width = 800, height = 600)
    plot(forecast_obj, main = paste("Forecast:", metric_name))
    dev.off()
    
    list(
      forecast = forecast_values,
      confidence_intervals = list(
        lower_80 = lower_80,
        upper_80 = upper_80,
        lower_95 = lower_95,
        upper_95 = upper_95
      ),
      method = method,
      model_info = list(
        data_points = length(data),
        forecast_periods = periods
      ),
      plot_path = plot_path,
      status = "success"
    )
  }, error = function(e) {
    res$status <- 500
    list(
      error = as.character(e$message),
      status = "error"
    )
  })
}

#* Perform statistical test
#* @post /statistical_test
function(req, res) {
  tryCatch({
    body <- jsonlite::fromJSON(req$postBody)
    data <- body$data
    test_type <- body$test_type %||% "t_test"
    metric_name <- body$metric_name %||% "test"
    params <- body$params %||% list()
    
    # Extract data groups
    groups <- names(data)
    if (length(groups) < 1) {
      res$status <- 400
      return(list(error = "No data groups provided", status = "error"))
    }
    
    # Perform test based on type
    test_result <- switch(
      tolower(test_type),
      "t_test" = {
        if (length(groups) == 1) {
          # One-sample t-test
          t.test(data[[1]], alternative = params$alternative %||% "two.sided")
        } else {
          # Two-sample t-test
          t.test(data[[1]], data[[2]], 
                 alternative = params$alternative %||% "two.sided",
                 paired = params$paired %||% FALSE)
        }
      },
      "anova" = {
        # Prepare data for ANOVA
        df <- data.frame(
          value = unlist(data),
          group = rep(groups, times = sapply(data, length))
        )
        aov_result <- aov(value ~ group, data = df)
        summary(aov_result)[[1]]
      },
      "wilcoxon" = {
        if (length(groups) == 1) {
          wilcox.test(data[[1]], alternative = params$alternative %||% "two.sided")
        } else {
          wilcox.test(data[[1]], data[[2]], 
                      alternative = params$alternative %||% "two.sided",
                      paired = params$paired %||% FALSE)
        }
      },
      "kruskal" = {
        df <- data.frame(
          value = unlist(data),
          group = rep(groups, times = sapply(data, length))
        )
        kruskal.test(value ~ group, data = df)
      },
      "chi_square" = {
        # Convert data to contingency table
        table_data <- as.table(do.call(rbind, data))
        chisq.test(table_data)
      },
      # Default to t-test
      t.test(data[[1]], data[[2]])
    )
    
    # Extract relevant statistics
    result_list <- list(
      test_type = test_type,
      metric_name = metric_name,
      status = "success"
    )
    
    if (test_type == "anova") {
      result_list$statistic <- test_result["F value", 1]
      result_list$p_value <- test_result["Pr(>F)", 1]
      result_list$df <- test_result["Df", 1]
    } else {
      result_list$statistic <- as.numeric(test_result$statistic)
      result_list$p_value <- as.numeric(test_result$p.value)
      if (!is.null(test_result$conf.int)) {
        result_list$confidence_intervals <- list(
          lower = test_result$conf.int[1],
          upper = test_result$conf.int[2]
        )
      }
      if (!is.null(test_result$parameter)) {
        result_list$df <- as.numeric(test_result$parameter)
      }
    }
    
    # Add interpretation
    alpha <- 0.05
    result_list$interpretation <- if (result_list$p_value < alpha) {
      "Statistically significant at alpha = 0.05"
    } else {
      "Not statistically significant at alpha = 0.05"
    }
    
    result_list
  }, error = function(e) {
    res$status <- 500
    list(
      error = as.character(e$message),
      status = "error"
    )
  })
}

#* Fit mixed effects model
#* @post /mixed_model
function(req, res) {
  tryCatch({
    body <- jsonlite::fromJSON(req$postBody)
    data <- as.data.frame(body$data)
    formula_str <- body$formula
    random_effects <- body$random_effects
    metric_name <- body$metric_name %||% "mixed_model"
    method <- body$method %||% "lme4"
    
    # Construct full formula
    full_formula <- as.formula(paste(formula_str, "+", random_effects))
    
    # Fit model based on method
    model <- if (tolower(method) == "lme4") {
      lmer(full_formula, data = data)
    } else {
      # Use nlme
      lme(as.formula(formula_str), random = as.formula(paste("~", random_effects)), data = data)
    }
    
    # Extract model information
    model_summary <- summary(model)
    coefs <- fixef(model)
    
    # Get confidence intervals
    ci <- tryCatch(confint(model), error = function(e) NULL)
    
    # Generate diagnostic plots
    plot_path <- tempfile(fileext = ".png")
    png(plot_path, width = 800, height = 600)
    par(mfrow = c(2, 2))
    plot(model)
    dev.off()
    
    list(
      summary = capture.output(model_summary),
      coefficients = as.list(coefs),
      confidence_intervals = if (!is.null(ci)) as.list(as.data.frame(ci)) else list(),
      variance_components = as.list(VarCorr(model)),
      aic = AIC(model),
      bic = BIC(model),
      diagnostic_plots = plot_path,
      method = method,
      formula = formula_str,
      random_effects = random_effects,
      status = "success"
    )
  }, error = function(e) {
    res$status <- 500
    list(
      error = as.character(e$message),
      status = "error"
    )
  })
}

#* Model inference
#* @post /inference
function(req, res) {
  tryCatch({
    body <- jsonlite::fromJSON(req$postBody)
    data <- as.data.frame(body$data)
    model_type <- body$model_type %||% "linear"
    formula_str <- body$formula
    metric_name <- body$metric_name %||% "inference"
    
    if (is.null(formula_str)) {
      res$status <- 400
      return(list(error = "Formula is required", status = "error"))
    }
    
    # Fit model based on type
    model <- switch(
      tolower(model_type),
      "linear" = lm(as.formula(formula_str), data = data),
      "logistic" = glm(as.formula(formula_str), data = data, family = binomial()),
      "poisson" = glm(as.formula(formula_str), data = data, family = poisson()),
      "glm" = glm(as.formula(formula_str), data = data),
      lm(as.formula(formula_str), data = data)
    )
    
    # Get model summary
    model_summary <- summary(model)
    
    # Extract coefficients with p-values
    coef_table <- coef(model_summary)
    coefficients <- list()
    for (i in 1:nrow(coef_table)) {
      coefficients[[rownames(coef_table)[i]]] <- list(
        estimate = coef_table[i, "Estimate"],
        std_error = coef_table[i, "Std. Error"],
        t_value = if ("t value" %in% colnames(coef_table)) coef_table[i, "t value"] else coef_table[i, "z value"],
        p_value = coef_table[i, ncol(coef_table)]
      )
    }
    
    # Get confidence intervals
    ci <- confint(model)
    ci_list <- list()
    for (i in 1:nrow(ci)) {
      ci_list[[rownames(ci)[i]]] <- list(lower = ci[i, 1], upper = ci[i, 2])
    }
    
    # Model fit statistics
    result_list <- list(
      summary = capture.output(model_summary),
      coefficients = coefficients,
      confidence_intervals = ci_list,
      model_type = model_type,
      formula = formula_str,
      status = "success"
    )
    
    # Add R-squared for linear models
    if (model_type %in% c("linear", "glm")) {
      result_list$r_squared <- model_summary$r.squared
      result_list$adj_r_squared <- model_summary$adj.r.squared
      result_list$residual_se <- model_summary$sigma
      result_list$model_p_value <- pf(
        model_summary$fstatistic[1],
        model_summary$fstatistic[2],
        model_summary$fstatistic[3],
        lower.tail = FALSE
      )
    }
    
    result_list
  }, error = function(e) {
    res$status <- 500
    list(
      error = as.character(e$message),
      status = "error"
    )
  })
}

#* Generate statistical report
#* @post /report
function(req, res) {
  tryCatch({
    body <- jsonlite::fromJSON(req$postBody)
    data <- body$data
    report_type <- body$report_type %||% "summary"
    metric_name <- body$metric_name %||% "report"
    include_plots <- body$include_plots %||% TRUE
    
    # Convert to data frame if needed
    if (is.list(data) && !is.data.frame(data)) {
      data <- as.data.frame(data)
    }
    
    # Generate report based on type
    report_lines <- c()
    statistics <- list()
    
    if (report_type == "summary") {
      report_lines <- c(
        paste("Statistical Summary Report:", metric_name),
        paste("Generated:", Sys.time()),
        "",
        "Descriptive Statistics:",
        capture.output(summary(data))
      )
      
      # Calculate additional statistics
      if (is.numeric(data[[1]])) {
        statistics$mean <- mean(data[[1]], na.rm = TRUE)
        statistics$median <- median(data[[1]], na.rm = TRUE)
        statistics$sd <- sd(data[[1]], na.rm = TRUE)
        statistics$variance <- var(data[[1]], na.rm = TRUE)
        statistics$min <- min(data[[1]], na.rm = TRUE)
        statistics$max <- max(data[[1]], na.rm = TRUE)
        statistics$iqr <- IQR(data[[1]], na.rm = TRUE)
      }
    }
    
    # Generate plots if requested
    plot_path <- NULL
    if (include_plots && is.data.frame(data)) {
      plot_path <- tempfile(fileext = ".png")
      png(plot_path, width = 1000, height = 800)
      par(mfrow = c(2, 2))
      
      # Histogram
      if (is.numeric(data[[1]])) {
        hist(data[[1]], main = "Histogram", xlab = names(data)[1], col = "lightblue")
        boxplot(data[[1]], main = "Boxplot", ylab = names(data)[1], col = "lightgreen")
        qqnorm(data[[1]], main = "Q-Q Plot")
        qqline(data[[1]], col = "red")
        plot(data[[1]], main = "Time Series", type = "l", ylab = names(data)[1])
      }
      
      dev.off()
    }
    
    list(
      report_text = paste(report_lines, collapse = "\n"),
      report_type = report_type,
      metric_name = metric_name,
      statistics = statistics,
      report_path = plot_path,
      timestamp = as.character(Sys.time()),
      status = "success"
    )
  }, error = function(e) {
    res$status <- 500
    list(
      error = as.character(e$message),
      status = "error"
    )
  })
}

#* Cross-validate data from multiple sources
#* @post /cross_validate
function(req, res) {
  tryCatch({
    body <- jsonlite::fromJSON(req$postBody)
    source_data <- body$source_data
    metric_name <- body$metric_name %||% "validation"
    
    # Convert to numeric vectors
    sources <- names(source_data)
    values <- as.numeric(unlist(source_data))
    
    # Calculate correlations if multiple sources
    correlations <- list()
    if (length(sources) > 1) {
      cor_matrix <- cor(matrix(values, ncol = length(sources)))
      colnames(cor_matrix) <- sources
      rownames(cor_matrix) <- sources
      correlations <- as.list(as.data.frame(cor_matrix))
    }
    
    # Calculate basic statistics
    mean_val <- mean(values, na.rm = TRUE)
    sd_val <- sd(values, na.rm = TRUE)
    
    # Detect discrepancies
    discrepancies <- list()
    for (i in seq_along(sources)) {
      deviation <- abs(values[i] - mean_val)
      if (deviation > 2 * sd_val) {
        discrepancies[[length(discrepancies) + 1]] <- list(
          source = sources[i],
          value = values[i],
          mean = mean_val,
          deviation = deviation,
          z_score = (values[i] - mean_val) / sd_val
        )
      }
    }
    
    # Perform chi-square test if applicable
    test_result <- NULL
    p_value <- NULL
    if (all(values >= 0) && length(values) > 1) {
      test_result <- tryCatch({
        chisq.test(values)
      }, error = function(e) NULL)
      
      if (!is.null(test_result)) {
        p_value <- test_result$p.value
      }
    }
    
    # Generate recommendations
    recommendations <- list()
    if (length(discrepancies) > 0) {
      recommendations[[1]] <- "Significant discrepancies detected between data sources"
      recommendations[[2]] <- "Review data collection and aggregation processes"
    } else {
      recommendations[[1]] <- "Data sources show good consistency"
    }
    
    list(
      metric_name = metric_name,
      correlations = correlations,
      mean = mean_val,
      standard_deviation = sd_val,
      discrepancies = discrepancies,
      test_statistic = if (!is.null(test_result)) as.numeric(test_result$statistic) else NULL,
      p_value = p_value,
      recommendations = recommendations,
      status = "success"
    )
  }, error = function(e) {
    res$status <- 500
    list(
      error = as.character(e$message),
      status = "error"
    )
  })
}

# Helper function for null coalescing
`%||%` <- function(a, b) if (is.null(a)) b else a
