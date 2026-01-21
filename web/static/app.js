// API base URL
const API_BASE = '/api';

// Fetch status overview
async function loadStatus() {
    try {
        const response = await fetch(`${API_BASE}/status`);
        if (!response.ok) throw new Error('Failed to fetch status');
        
        const data = await response.json();
        
        // Update last check time
        const lastCheckEl = document.getElementById('lastCheckTime');
        if (lastCheckEl) {
            if (data.last_check_time) {
                const date = new Date(data.last_check_time);
                lastCheckEl.textContent = date.toLocaleString();
            } else {
                lastCheckEl.textContent = 'No checks yet';
            }
        }
        
        // Update quality scores and status badges
        const sources = ['jira', 'sql', 'tableau', 'looker'];
        sources.forEach(source => {
            const qualityEl = document.getElementById(`${source}Quality`);
            const statusEl = document.getElementById(`${source}Status`);
            
            if (qualityEl && statusEl) {
                const score = data.quality_scores[source];
                if (score !== undefined) {
                    qualityEl.textContent = `${score}%`;
                    
                    // Update status badge
                    if (score >= 95) {
                        statusEl.textContent = '✓';
                        statusEl.className = 'status-badge ok';
                    } else {
                        statusEl.textContent = '⚠';
                        statusEl.className = 'status-badge warning';
                    }
                } else {
                    qualityEl.textContent = '—%';
                    statusEl.textContent = '—';
                    statusEl.className = 'status-badge';
                }
            }
        });
        
        // Update summary
        const totalChecksEl = document.getElementById('totalChecks');
        const inconsistenciesEl = document.getElementById('inconsistencies');
        const sourcesCheckedEl = document.getElementById('sourcesChecked');
        
        if (totalChecksEl) totalChecksEl.textContent = data.total_checks || 0;
        if (inconsistenciesEl) inconsistenciesEl.textContent = data.inconsistencies_count || 0;
        if (sourcesCheckedEl) sourcesCheckedEl.textContent = data.sources_checked.length || 0;
        
    } catch (error) {
        console.error('Error loading status:', error);
    }
}

// Run consistency check
async function runConsistencyCheck(jql, sqlQuery, dashboard, lookerMetrics) {
    const payload = {};
    
    if (jql) payload.jql = jql;
    if (sqlQuery) payload.sql_query = sqlQuery;
    if (dashboard) payload.tableau_dashboard = dashboard;
    if (lookerMetrics) payload.looker_metrics = lookerMetrics.split(',').map(m => m.trim());
    
    const response = await fetch(`${API_BASE}/checks/run`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to run check');
    }
    
    return await response.json();
}

// Get check history
async function getCheckHistory(limit = 50) {
    const response = await fetch(`${API_BASE}/checks/history?limit=${limit}`);
    
    if (!response.ok) {
        throw new Error('Failed to fetch history');
    }
    
    return await response.json();
}

// Get check details
async function getCheckDetails(checkId) {
    const response = await fetch(`${API_BASE}/checks/${checkId}`);
    
    if (!response.ok) {
        throw new Error('Failed to fetch check details');
    }
    
    return await response.json();
}

// Format timestamp
function formatTimestamp(timestamp) {
    const date = new Date(timestamp);
    return date.toLocaleString();
}
