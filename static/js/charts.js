// Chart.js configuration
Chart.defaults.font.family = "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif";
Chart.defaults.color = '#6c757d';

// Global charts variables
let trafficChart, typeChart, historyChart;

// Initialize all charts
function initCharts() {
    initTrafficChart();
    initTypeChart();
    initHistoryChart();
    updateAllData();
}

// Real-time Traffic Chart
function initTrafficChart() {
    const ctx = document.getElementById('trafficChart').getContext('2d');
    trafficChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['IPv4 Queries', 'IPv6 Queries'],
            datasets: [{
                data: [0, 0],
                backgroundColor: [
                    '#4361ee',
                    '#4cc9f0'
                ],
                borderWidth: 0,
                hoverOffset: 15
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        usePointStyle: true,
                        pointStyle: 'circle'
                    }
                },
                title: {
                    display: true,
                    text: 'Query Distribution by Protocol',
                    font: {
                        size: 16,
                        weight: 'bold'
                    }
                }
            },
            animation: {
                animateRotate: true,
                easing: 'easeOutQuart'
            }
        }
    });
}

// Query Type Chart
function initTypeChart() {
    const ctx = document.getElementById('typeChart').getContext('2d');
    typeChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: [],
            datasets: [{
                label: 'Query Count',
                data: [],
                backgroundColor: [
                    '#f72585',
                    '#7209b7',
                    '#3a0ca3',
                    '#4361ee',
                    '#4895ef',
                    '#4cc9f0',
                    '#2ec4b6',
                    '#06d6a0'
                ],
                borderWidth: 0,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                },
                title: {
                    display: true,
                    text: 'Query Types Distribution',
                    font: {
                        size: 16,
                        weight: 'bold'
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0,0,0,0.05)'
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// History Line Chart
function initHistoryChart() {
    const ctx = document.getElementById('historyChart').getContext('2d');
    historyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Total Queries',
                    data: [],
                    borderColor: '#4361ee',
                    backgroundColor: 'rgba(67, 97, 238, 0.1)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 3
                },
                {
                    label: 'IPv4 Queries',
                    data: [],
                    borderColor: '#4cc9f0',
                    backgroundColor: 'rgba(76, 201, 240, 0.1)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 2
                },
                {
                    label: 'IPv6 Queries',
                    data: [],
                    borderColor: '#f72585',
                    backgroundColor: 'rgba(247, 37, 133, 0.1)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 2
                }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        usePointStyle: true,
                        pointStyle: 'circle'
                    }
                },
                title: {
                    display: true,
                    text: 'Query Trend (Last 30 Minutes)',
                    font: {
                        size: 16,
                        weight: 'bold'
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0,0,0,0.05)'
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index'
            }
        }
    });
}

// Update all data from API
async function updateAllData() {
    try {
        // Update current stats
        const currentResponse = await fetch('/api/current');
        const currentData = await currentResponse.json();
        updateCurrentStats(currentData);

        // Update traffic chart
        if (currentData.queries_total > 0 && trafficChart) {
            trafficChart.data.datasets[0].data = [
                currentData.ipv4_queries,
                currentData.ipv6_queries
            ];
            trafficChart.update();
        }

        // Update type chart
        const typeResponse = await fetch('/api/type-stats');
        const typeData = await typeResponse.json();
        updateTypeChart(typeData);

        // Update history chart
        const historyResponse = await fetch('/api/history');
        const historyData = await historyResponse.json();
        updateHistoryChart(historyData);

    } catch (error) {
        console.error('Error updating data:', error);
    }
}

// Update current stats cards
function updateCurrentStats(data) {
    document.getElementById('totalQueries').textContent = formatNumber(data.queries_total || 0);
    document.getElementById('ipv4Queries').textContent = formatNumber(data.ipv4_queries || 0);
    document.getElementById('ipv6Queries').textContent = formatNumber(data.ipv6_queries || 0);
    document.getElementById('cacheHits').textContent = formatNumber(data.cache_hits || 0);
    
    const cacheRatio = data.cache_hits + data.cache_misses > 0 ? 
        ((data.cache_hits / (data.cache_hits + data.cache_misses)) * 100).toFixed(1) : 0;
    document.getElementById('cacheRatio').textContent = cacheRatio + '%';
}

// Update type chart
function updateTypeChart(data) {
    if (!typeChart) return;
    
    const labels = data.map(item => item.type);
    const values = data.map(item => item.count);
    
    typeChart.data.labels = labels;
    typeChart.data.datasets[0].data = values;
    typeChart.update();
}

// Update history chart
function updateHistoryChart(data) {
    if (!historyChart) return;
    
    const labels = data.map(item => item.timestamp);
    const totalQueries = data.map(item => item.queries_total);
    const ipv4Queries = data.map(item => item.ipv4_queries);
    const ipv6Queries = data.map(item => item.ipv6_queries);
    
    historyChart.data.labels = labels;
    historyChart.data.datasets[0].data = totalQueries;
    historyChart.data.datasets[1].data = ipv4Queries;
    historyChart.data.datasets[2].data = ipv6Queries;
    historyChart.update();
}

// Format large numbers
function formatNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M';
    }
    if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
}

// Manual refresh
async function manualRefresh() {
    const btn = document.querySelector('.refresh-btn');
    const originalText = btn.innerHTML;
    btn.innerHTML = '<span class="loading-spinner" style="width: 20px; height: 20px; border-width: 2px;"></span>';
    btn.disabled = true;
    
    try {
        await fetch('/api/manual-collect');
        await updateAllData();
    } catch (error) {
        console.error('Refresh failed:', error);
    }
    
    setTimeout(() => {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }, 1000);
}

// Auto-refresh every 30 seconds
setInterval(updateAllData, 30000);

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    initCharts();
});