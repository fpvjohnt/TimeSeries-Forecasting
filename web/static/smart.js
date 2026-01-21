// Smart Interface Functions for AI Analytics Orchestrator

// Global state
let currentProject = null;
let currentEpic = null;
let parsedSQLQuery = null;
let selectedLookerMetrics = [];

// Initialize smart interface on page load
document.addEventListener('DOMContentLoaded', function() {
    loadProjects();
    loadTableauDashboards();
    loadLookerMetrics();
});

// === JIRA FUNCTIONS ===

async function loadProjects() {
    try {
        const response = await fetch('/api/jira/projects');
        const data = await response.json();
        
        const select = document.getElementById('projectSelect');
        data.projects.forEach(project => {
            const option = document.createElement('option');
            option.value = project.key;
            option.textContent = `${project.key} - ${project.name}`;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading projects:', error);
    }
}

async function loadEpics() {
    const select = document.getElementById('projectSelect');
    currentProject = select.value;
    
    if (!currentProject) {
        document.getElementById('epicGroup').style.display = 'none';
        document.getElementById('ticketPreview').style.display = 'none';
        return;
    }
    
    try {
        const response = await fetch(`/api/jira/epics?project=${currentProject}`);
        const data = await response.json();
        
        const epicSelect = document.getElementById('epicSelect');
        epicSelect.innerHTML = '<option value="">-- Select Epic --</option>';
        
        data.epics.forEach(epic => {
            const option = document.createElement('option');
            option.value = epic.key;
            option.textContent = `${epic.name} - ${epic.summary}`;
            epicSelect.appendChild(option);
        });
        
        document.getElementById('epicGroup').style.display = 'block';
    } catch (error) {
        console.error('Error loading epics:', error);
    }
}

async function loadTickets() {
    const epicSelect = document.getElementById('epicSelect');
    currentEpic = epicSelect.value;
    
    if (!currentEpic) {
        document.getElementById('ticketPreview').style.display = 'none';
        return;
    }
    
    try {
        const response = await fetch(
            `/api/jira/tickets?project=${currentProject}&epic=${currentEpic}&status=active`
        );
        const data = await response.json();
        
        // Display stats
        const statsDiv = document.getElementById('ticketStats');
        statsDiv.innerHTML = `
            <div class="stat-item">
                <div class="stat-value">${data.total_tickets}</div>
                <div class="stat-label">Total Active</div>
            </div>
            ${Object.entries(data.status_breakdown).map(([status, count]) => `
                <div class="stat-item">
                    <div class="stat-value">${count}</div>
                    <div class="stat-label">${status}</div>
                </div>
            `).join('')}
        `;
        
        // Display ticket list
        const listDiv = document.getElementById('ticketList');
        listDiv.innerHTML = `
            <table class="ticket-table">
                <thead>
                    <tr>
                        <th>Key</th>
                        <th>Summary</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    ${data.tickets.slice(0, 10).map(ticket => `
                        <tr>
                            <td><strong>${ticket.key}</strong></td>
                            <td>${ticket.summary.substring(0, 60)}${ticket.summary.length > 60 ? '...' : ''}</td>
                            <td><span class="status-badge">${ticket.status}</span></td>
                        </tr>
                    `).join('')}
                    ${data.tickets.length > 10 ? `
                        <tr>
                            <td colspan="3" class="text-center">
                                <em>...and ${data.tickets.length - 10} more tickets</em>
                            </td>
                        </tr>
                    ` : ''}
                </tbody>
            </table>
        `;
        
        document.getElementById('ticketPreview').style.display = 'block';
    } catch (error) {
        console.error('Error loading tickets:', error);
    }
}

// === SQL NATURAL LANGUAGE FUNCTIONS ===

async function parseNLQuery() {
    const query = document.getElementById('nlQuery').value.trim();
    
    if (!query) {
        alert('Please enter a question');
        return;
    }
    
    try {
        const response = await fetch('/api/sql/parse-nl', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: query })
        });
        
        parsedSQLQuery = await response.json();
        
        // Display generated SQL
        document.getElementById('generatedSQL').textContent = parsedSQLQuery.sql;
        
        // Display parameters
        const paramsDiv = document.getElementById('parsedParams');
        let paramsHTML = '';
        
        if (Object.keys(parsedSQLQuery.parameters).length > 0) {
            paramsHTML += `
                <strong>Detected Parameters:</strong>
                <ul>
                    ${Object.entries(parsedSQLQuery.parameters).map(([key, value]) => 
                        `<li><strong>${key}:</strong> ${value}</li>`
                    ).join('')}
                </ul>
            `;
        }
        
        // Display execution results
        if (parsedSQLQuery.execution_result) {
            const execResult = parsedSQLQuery.execution_result;
            
            if (execResult.status === "success" && execResult.metric_value !== undefined) {
                paramsHTML += `
                    <div class="execution-results success">
                        <strong>✅ Query Results:</strong>
                        <div class="result-value">Total: ${execResult.metric_value}</div>
                        ${execResult.row_count > 0 ? `<div class="result-info">Rows returned: ${execResult.row_count}</div>` : ''}
                        ${execResult.data_sample && execResult.data_sample.length > 0 ? `
                            <div class="result-sample">
                                <strong>Sample Data:</strong>
                                <pre>${JSON.stringify(execResult.data_sample, null, 2)}</pre>
                            </div>
                        ` : ''}
                    </div>
                `;
            } else if (execResult.status === "not_executed") {
                paramsHTML += `
                    <div class="execution-results warning">
                        <strong>ℹ️ SQL Generated Successfully</strong>
                        <div class="result-info">${execResult.message || 'SQL MCP server not available. Copy SQL above to run manually.'}</div>
                    </div>
                `;
            } else if (execResult.status === "error" || execResult.error) {
                paramsHTML += `
                    <div class="execution-results error">
                        <strong>⚠️ SQL Generated (Execution Error)</strong>
                        <div class="result-info">SQL is valid but couldn't execute: ${execResult.error || 'Connection failed'}</div>
                        <div class="result-info">Copy SQL above to run manually on ServiceNow database (sndm.nordstrom.net)</div>
                    </div>
                `;
            }
        }
        
        paramsDiv.innerHTML = paramsHTML;
        
        document.getElementById('sqlPreview').style.display = 'block';
    } catch (error) {
        console.error('Error parsing query:', error);
        alert('Error parsing your question. Please try rephrasing it.');
    }
}

// === TABLEAU FUNCTIONS ===

async function loadTableauDashboards() {
    try {
        const response = await fetch('/api/tableau/dashboards');
        const data = await response.json();
        
        const select = document.getElementById('dashboardSelect');
        data.dashboards.forEach(dashboard => {
            const option = document.createElement('option');
            option.value = dashboard.name;
            option.textContent = dashboard.title;
            select.appendChild(option);
        });
        
        // Select first dashboard by default
        if (data.dashboards.length > 0) {
            select.value = data.dashboards[0].name;
        }
    } catch (error) {
        console.error('Error loading dashboards:', error);
    }
}

// === LOOKER FUNCTIONS ===

async function loadLookerMetrics() {
    try {
        const response = await fetch('/api/looker/metrics');
        const data = await response.json();
        
        const container = document.getElementById('lookerMetrics');
        container.innerHTML = data.metrics.map(metric => `
            <label class="metric-checkbox">
                <input type="checkbox" value="${metric.name}" onchange="toggleMetric('${metric.name}')">
                <span class="metric-info">
                    <strong>${metric.description}</strong>
                    <span class="metric-type">${metric.type}</span>
                </span>
            </label>
        `).join('');
    } catch (error) {
        console.error('Error loading metrics:', error);
    }
}

function toggleMetric(metricName) {
    const index = selectedLookerMetrics.indexOf(metricName);
    if (index > -1) {
        selectedLookerMetrics.splice(index, 1);
    } else {
        selectedLookerMetrics.push(metricName);
    }
}

// === RUN SMART CHECK ===

async function runSmartCheck() {
    const btn = event.target;
    btn.disabled = true;
    btn.innerHTML = '⏳ Running...';
    
    const statusDiv = document.getElementById('checkStatus');
    statusDiv.style.display = 'none';
    
    try {
        // Build smart check parameters
        const params = {};
        
        // Jira parameters
        if (currentProject && currentEpic) {
            params.jql = `project = ${currentProject} AND "Epic Link" = ${currentEpic} AND status IN ('Open', 'In Progress', 'To Do')`;
        } else if (currentProject) {
            params.jql = `project = ${currentProject}`;
        }
        
        // SQL parameters
        if (parsedSQLQuery && parsedSQLQuery.sql) {
            params.sql_query = parsedSQLQuery.sql;
        }
        
        // Tableau parameters
        const dashboard = document.getElementById('dashboardSelect').value;
        if (dashboard) {
            params.tableau_dashboard = dashboard;
        }
        
        // Looker parameters
        if (selectedLookerMetrics.length > 0) {
            params.looker_metrics = selectedLookerMetrics;
        }
        
        // Run the check
        const response = await fetch('/api/checks/run', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(params)
        });
        
        if (!response.ok) {
            throw new Error('Failed to run check');
        }
        
        const result = await response.json();
        
        statusDiv.className = 'status-message success';
        statusDiv.innerHTML = `
            ✅ <strong>Check completed successfully!</strong><br>
            ${result.message}<br>
            <small>Redirecting to history...</small>
        `;
        statusDiv.style.display = 'block';
        
        setTimeout(() => {
            window.location.href = '/history';
        }, 2000);
        
    } catch (error) {
        console.error('Error running check:', error);
        statusDiv.className = 'status-message error';
        statusDiv.textContent = `❌ Error: ${error.message}`;
        statusDiv.style.display = 'block';
        
        btn.disabled = false;
        btn.innerHTML = '🚀 Run Smart Check';
    }
}
