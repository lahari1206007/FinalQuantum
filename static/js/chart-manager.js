// Chart Manager for 2D Visualizations
class ChartManager {
    constructor() {
        this.charts = {};
        this.currentData = null;
        this.init();
    }

    init() {
        // Initialize placeholder charts
        this.createNetworkChart();
        this.createFraudChart();
        this.createQuantumChart();
        this.createRiskChart();
    }

    createNetworkChart() {
        const ctx = document.getElementById('network-chart');
        if (!ctx) return;

        // Create a placeholder network visualization using D3
        const width = ctx.clientWidth;
        const height = ctx.clientHeight;

        // Clear existing content
        ctx.innerHTML = '';

        // Create SVG
        const svg = d3.select(ctx)
            .append('svg')
            .attr('width', width)
            .attr('height', height);

        // Add placeholder text
        svg.append('text')
            .attr('x', width / 2)
            .attr('y', height / 2)
            .attr('text-anchor', 'middle')
            .attr('fill', '#00d4ff')
            .style('font-size', '16px')
            .text('Upload transaction data to see network visualization');

        this.charts.network = svg;
    }

    createFraudChart() {
        const ctx = document.getElementById('fraud-chart');
        if (!ctx) return;

        // Create placeholder chart using Chart.js
        const canvas = document.createElement('canvas');
        ctx.innerHTML = '';
        ctx.appendChild(canvas);

        this.charts.fraud = new Chart(canvas, {
            type: 'doughnut',
            data: {
                labels: ['Legitimate', 'Suspicious', 'Fraudulent'],
                datasets: [{
                    data: [70, 20, 10],
                    backgroundColor: ['#00ff00', '#ffa500', '#ff0000'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: '#ffffff'
                        }
                    }
                }
            }
        });
    }

    createQuantumChart() {
        const ctx = document.getElementById('quantum-chart');
        if (!ctx) return;

        // Create placeholder quantum optimization chart
        const trace = {
            x: [1, 2, 3, 4, 5],
            y: [0.8, 0.6, 0.4, 0.3, 0.2],
            type: 'scatter',
            mode: 'lines+markers',
            line: { color: '#00d4ff', width: 3 },
            marker: { color: '#ff6b6b', size: 8 },
            name: 'Optimization Progress'
        };

        const layout = {
            title: 'Quantum Optimization Progress',
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: '#ffffff' },
            xaxis: { title: 'Iteration' },
            yaxis: { title: 'Cost Function' },
            margin: { t: 50, b: 50, l: 50, r: 20 }
        };

        Plotly.newPlot(ctx, [trace], layout, { responsive: true });
        this.charts.quantum = ctx;
    }

    createRiskChart() {
        const ctx = document.getElementById('risk-chart');
        if (!ctx) return;

        // Create placeholder risk distribution chart
        const trace = {
            x: ['Low', 'Medium', 'High', 'Critical'],
            y: [40, 30, 20, 10],
            type: 'bar',
            marker: {
                color: ['#00ff00', '#ffa500', '#ff6b6b', '#ff0000']
            }
        };

        const layout = {
            title: 'Risk Distribution',
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: '#ffffff' },
            xaxis: { title: 'Risk Level' },
            yaxis: { title: 'Count' },
            margin: { t: 50, b: 50, l: 50, r: 20 }
        };

        Plotly.newPlot(ctx, [trace], layout, { responsive: true });
        this.charts.risk = ctx;
    }

    updateNetworkChart(data) {
        if (!this.charts.network) return;

        // Clear existing content
        this.charts.network.selectAll('*').remove();

        if (!data || !data.totalNodes) {
            // Show placeholder
            this.charts.network.append('text')
                .attr('x', '50%')
                .attr('y', '50%')
                .attr('text-anchor', 'middle')
                .attr('fill', '#00d4ff')
                .style('font-size', '16px')
                .text('Upload transaction data to see network visualization');
            return;
        }

        // Create network statistics visualization
        const width = this.charts.network.node().clientWidth;
        const height = this.charts.network.node().clientHeight;

        // Add title
        this.charts.network.append('text')
            .attr('x', width / 2)
            .attr('y', 30)
            .attr('text-anchor', 'middle')
            .attr('fill', '#00d4ff')
            .style('font-size', '18px')
            .style('font-weight', 'bold')
            .text('Transaction Network Analysis');

        // Create statistics grid
        const stats = [
            { label: 'Total Nodes', value: data.totalNodes, color: '#00d4ff' },
            { label: 'Total Edges', value: data.totalEdges, color: '#ff6b6b' },
            { label: 'Fraud Nodes', value: data.fraudNodes, color: '#ff0000' },
            { label: 'Clusters', value: data.clusters, color: '#00ff00' },
            { label: 'Method', value: data.method, color: '#ffa500' }
        ];

        const gridSize = 120;
        const cols = Math.floor(width / gridSize);
        const startX = (width - (cols * gridSize)) / 2;
        const startY = 80;

        stats.forEach((stat, index) => {
            const col = index % cols;
            const row = Math.floor(index / cols);
            const x = startX + col * gridSize;
            const y = startY + row * 80;

            // Create stat box
            const statGroup = this.charts.network.append('g')
                .attr('transform', `translate(${x}, ${y})`);

            // Background rectangle
            statGroup.append('rect')
                .attr('width', gridSize - 10)
                .attr('height', 60)
                .attr('rx', 8)
                .attr('fill', 'rgba(0, 212, 255, 0.1)')
                .attr('stroke', stat.color)
                .attr('stroke-width', 2);

            // Label
            statGroup.append('text')
                .attr('x', (gridSize - 10) / 2)
                .attr('y', 20)
                .attr('text-anchor', 'middle')
                .attr('fill', '#ffffff')
                .style('font-size', '12px')
                .text(stat.label);

            // Value
            statGroup.append('text')
                .attr('x', (gridSize - 10) / 2)
                .attr('y', 45)
                .attr('text-anchor', 'middle')
                .attr('fill', stat.color)
                .style('font-size', '16px')
                .style('font-weight', 'bold')
                .text(stat.value);
        });
    }

    updateFraudChart(data) {
        if (!this.charts.fraud) {
            console.warn('ChartManager: Fraud chart not initialized');
            return;
        }

        try {
            if (!data) {
                // Reset to placeholder data
                this.charts.fraud.data.datasets[0].data = [70, 20, 10];
                this.charts.fraud.data.labels = ['Legitimate', 'Suspicious', 'Fraudulent'];
            } else {
                // Update with real data
                const legitimate = data.legitimate || 0;
                const suspicious = data.suspicious || 0;
                const fraudulent = data.fraudulent || 0;

                this.charts.fraud.data.datasets[0].data = [legitimate, suspicious, fraudulent];
                this.charts.fraud.data.labels = [
                    `Legitimate (${legitimate})`, 
                    `Suspicious (${suspicious})`, 
                    `Fraudulent (${fraudulent})`
                ];
                
                // Update colors based on data
                const colors = ['#00ff00', '#ffa500', '#ff0000'];
                this.charts.fraud.data.datasets[0].backgroundColor = colors;
            }

            this.charts.fraud.update('none'); // Use 'none' mode for better performance
            console.log('ChartManager: Fraud chart updated successfully');
        } catch (error) {
            console.error('ChartManager: Error updating fraud chart:', error);
        }
    }

    updateQuantumChart(data) {
        if (!this.charts.quantum) {
            console.warn('ChartManager: Quantum chart not initialized');
            return;
        }

        try {
            if (!data || !data.iterations || data.iterations.length === 0) {
                // Show placeholder data
                const trace = {
                    x: [1, 2, 3, 4, 5],
                    y: [0.8, 0.6, 0.4, 0.3, 0.2],
                    type: 'scatter',
                    mode: 'lines+markers',
                    line: { color: '#00d4ff', width: 3 },
                    marker: { color: '#ff6b6b', size: 8 },
                    name: 'Optimization Progress'
                };

                const layout = {
                    title: 'Quantum Optimization Progress (Placeholder)',
                    paper_bgcolor: 'rgba(0,0,0,0)',
                    plot_bgcolor: 'rgba(0,0,0,0)',
                    font: { color: '#ffffff', size: 12 },
                    xaxis: { 
                        title: 'Iteration',
                        gridcolor: 'rgba(255,255,255,0.1)',
                        showgrid: true
                    },
                    yaxis: { 
                        title: 'Cost Function',
                        gridcolor: 'rgba(255,255,255,0.1)',
                        showgrid: true
                    },
                    legend: {
                        x: 0.02,
                        y: 0.98,
                        bgcolor: 'rgba(0,0,0,0.5)',
                        bordercolor: '#00d4ff',
                        font: { size: 10 }
                    },
                    margin: { t: 40, b: 40, l: 50, r: 30 },
                    showlegend: true,
                    hovermode: 'closest'
                };

                const config = {
                    displayModeBar: false,
                    responsive: true,
                    displaylogo: false
                };

                Plotly.react(this.charts.quantum, [trace], layout, config);
                return;
            }

            // Create multiple traces for comprehensive quantum data
            const traces = [];

            // Cost function trace
            if (data.costs && data.costs.length > 0) {
                traces.push({
                    x: data.iterations,
                    y: data.costs,
                    type: 'scatter',
                    mode: 'lines+markers',
                    line: { color: '#00d4ff', width: 3 },
                    marker: { color: '#ff6b6b', size: 8 },
                    name: 'Cost Function',
                    yaxis: 'y'
                });
            }

            // Energy trace (if available)
            if (data.energy && data.energy.length > 0) {
                traces.push({
                    x: data.iterations,
                    y: data.energy,
                    type: 'scatter',
                    mode: 'lines+markers',
                    line: { color: '#00ff00', width: 2, dash: 'dash' },
                    marker: { color: '#00ff00', size: 6 },
                    name: 'Energy',
                    yaxis: 'y2'
                });
            }

            // Layout with dual y-axes
            const layout = {
                title: 'Quantum Optimization Progress',
                paper_bgcolor: 'rgba(0,0,0,0)',
                plot_bgcolor: 'rgba(0,0,0,0)',
                font: { color: '#ffffff', size: 12 },
                xaxis: { 
                    title: 'Iteration',
                    gridcolor: 'rgba(255,255,255,0.1)',
                    showgrid: true
                },
                yaxis: { 
                    title: 'Cost Function',
                    gridcolor: 'rgba(255,255,255,0.1)',
                    side: 'left'
                },
                yaxis2: {
                    title: 'Energy',
                    gridcolor: 'rgba(255,255,255,0.1)',
                    side: 'right',
                    overlaying: 'y'
                },
                legend: {
                    x: 0.02,
                    y: 0.98,
                    bgcolor: 'rgba(0,0,0,0.5)',
                    bordercolor: '#00d4ff',
                    font: { size: 10 }
                },
                margin: { t: 40, b: 40, l: 50, r: 50 }
            };

            // Add convergence info if available
            if (data.convergence !== undefined) {
                layout.annotations = [{
                    x: 0.02,
                    y: 0.02,
                    xref: 'paper',
                    yref: 'paper',
                    text: `Convergence: ${(data.convergence * 100).toFixed(1)}%`,
                    showarrow: false,
                    bgcolor: 'rgba(0,0,0,0.7)',
                    bordercolor: '#00d4ff',
                    borderwidth: 1,
                    font: { color: '#ffffff', size: 10 }
                }];
            }

            const config = {
                displayModeBar: false,
                responsive: true,
                displaylogo: false
            };

            Plotly.react(this.charts.quantum, traces, layout, config);
            console.log('ChartManager: Quantum chart updated successfully');
        } catch (error) {
            console.error('ChartManager: Error updating quantum chart:', error);
        }
    }

    updateRiskChart(data) {
        if (!this.charts.risk) {
            console.warn('ChartManager: Risk chart not initialized');
            return;
        }

        try {
            if (!data) {
                // Show placeholder data
                const trace = {
                    x: ['Low', 'Medium', 'High', 'Critical'],
                    y: [40, 30, 20, 10],
                    type: 'bar',
                    marker: {
                        color: ['#00ff00', '#ffa500', '#ff6b6b', '#ff0000']
                    }
                };

                const layout = {
                    title: 'Risk Distribution (Placeholder)',
                    paper_bgcolor: 'rgba(0,0,0,0)',
                    plot_bgcolor: 'rgba(0,0,0,0)',
                    font: { color: '#ffffff', size: 12 },
                    xaxis: { 
                        title: 'Risk Level',
                        gridcolor: 'rgba(255,255,255,0.1)',
                        showgrid: false
                    },
                    yaxis: { 
                        title: 'Number of Accounts',
                        gridcolor: 'rgba(255,255,255,0.1)',
                        showgrid: true
                    },
                    margin: { t: 40, b: 40, l: 50, r: 30 },
                    showlegend: false,
                    hovermode: 'closest'
                };

                const config = {
                    displayModeBar: false,
                    responsive: true,
                    displaylogo: false
                };

                Plotly.react(this.charts.risk, [trace], layout, config);
                return;
            }

            // Update with real risk data
            const labels = data.labels || ['Low', 'Medium', 'High', 'Critical'];
            const values = data.values || [40, 30, 20, 10];
            
            // Create labels with actual values
            const labelsWithValues = labels.map((label, i) => `${label} (${values[i]})`);
            
            const trace = {
                x: labelsWithValues,
                y: values,
                type: 'bar',
                marker: {
                    color: ['#00ff00', '#ffa500', '#ff6b6b', '#ff0000']
                },
                text: values,
                textposition: 'auto'
            };

            const layout = {
                title: 'Risk Distribution',
                paper_bgcolor: 'rgba(0,0,0,0)',
                plot_bgcolor: 'rgba(0,0,0,0)',
                font: { color: '#ffffff', size: 12 },
                xaxis: { 
                    title: 'Risk Level',
                    gridcolor: 'rgba(255,255,255,0.1)',
                    showgrid: false
                },
                yaxis: { 
                    title: 'Number of Accounts',
                    gridcolor: 'rgba(255,255,255,0.1)',
                    showgrid: true
                },
                margin: { t: 40, b: 40, l: 50, r: 30 },
                showlegend: false,
                hovermode: 'closest'
            };

            const config = {
                displayModeBar: false,
                responsive: true,
                displaylogo: false
            };

            Plotly.react(this.charts.risk, [trace], layout, config);
            console.log('ChartManager: Risk chart updated successfully');
        } catch (error) {
            console.error('ChartManager: Error updating risk chart:', error);
        }
    }

    updateAllCharts(data) {
        try {
            console.log('ChartManager: Updating all charts with data:', data);
            
            // Store current data for potential refresh operations
            this.currentData = data;
            
            // Update each chart individually
            this.updateNetworkChart(data.network);
            this.updateFraudChart(data.fraud);
            this.updateQuantumChart(data.quantum);
            this.updateRiskChart(data.risk);
            
            console.log('ChartManager: All charts updated successfully');
        } catch (error) {
            console.error('ChartManager: Error updating all charts:', error);
        }
    }

    showLoading() {
        // Show loading state on charts
        const chartContainers = document.querySelectorAll('.chart-container');
        chartContainers.forEach(container => {
            container.style.opacity = '0.5';
        });
    }

    hideLoading() {
        // Hide loading state on charts
        const chartContainers = document.querySelectorAll('.chart-container');
        chartContainers.forEach(container => {
            container.style.opacity = '1';
        });
    }

    // Check chart status and ensure they're properly initialized
    checkChartStatus() {
        console.log('=== CHECKING CHART STATUS ===');
        
        const status = {
            network: !!this.charts.network,
            fraud: !!this.charts.fraud,
            quantum: !!this.charts.quantum,
            risk: !!this.charts.risk
        };
        
        console.log('Chart status:', status);
        
        // Check if chart containers exist in DOM
        const networkContainer = document.getElementById('network-chart');
        const fraudContainer = document.getElementById('fraud-chart');
        const quantumContainer = document.getElementById('quantum-chart');
        const riskContainer = document.getElementById('risk-chart');
        
        console.log('DOM containers:', {
            network: !!networkContainer,
            fraud: !!fraudContainer,
            quantum: !!quantumContainer,
            risk: !!riskContainer
        });
        
        // Reinitialize missing charts
        if (!this.charts.network && networkContainer) {
            console.log('Reinitializing network chart...');
            this.createNetworkChart();
        }
        if (!this.charts.fraud && fraudContainer) {
            console.log('Reinitializing fraud chart...');
            this.createFraudChart();
        }
        if (!this.charts.quantum && quantumContainer) {
            console.log('Reinitializing quantum chart...');
            this.createQuantumChart();
        }
        if (!this.charts.risk && riskContainer) {
            console.log('Reinitializing risk chart...');
            this.createRiskChart();
        }
        
        return status;
    }

    // Ensure all charts are properly initialized
    ensureChartsInitialized() {
        console.log('=== ENSURING CHARTS ARE INITIALIZED ===');
        
        const containers = {
            network: document.getElementById('network-chart'),
            fraud: document.getElementById('fraud-chart'),
            quantum: document.getElementById('quantum-chart'),
            risk: document.getElementById('risk-chart')
        };
        
        let reinitialized = 0;
        
        // Check and reinitialize network chart
        if (!this.charts.network && containers.network) {
            console.log('Reinitializing network chart...');
            this.createNetworkChart();
            reinitialized++;
        }
        
        // Check and reinitialize fraud chart
        if (!this.charts.fraud && containers.fraud) {
            console.log('Reinitializing fraud chart...');
            this.createFraudChart();
            reinitialized++;
        }
        
        // Check and reinitialize quantum chart
        if (!this.charts.quantum && containers.quantum) {
            console.log('Reinitializing quantum chart...');
            this.createQuantumChart();
            reinitialized++;
        }
        
        // Check and reinitialize risk chart
        if (!this.charts.risk && containers.risk) {
            console.log('Reinitializing risk chart...');
            this.createRiskChart();
            reinitialized++;
        }
        
        if (reinitialized > 0) {
            console.log(`Reinitialized ${reinitialized} charts`);
        } else {
            console.log('All charts are already initialized');
        }
        
        return reinitialized;
    }

    // Force refresh all charts with current data
    forceRefreshCharts() {
        console.log('=== FORCING CHART REFRESH ===');
        
        // First ensure charts are initialized
        this.ensureChartsInitialized();
        
        // Then force update with current data
        if (this.currentData) {
            console.log('Updating charts with current data:', this.currentData);
            this.updateAllCharts(this.currentData);
        } else {
            console.log('No current data available for refresh');
        }
    }

    resizeCharts() {
        // Resize all charts when window is resized
        if (this.charts.quantum) {
            Plotly.Plots.resize(this.charts.quantum);
        }
        if (this.charts.risk) {
            Plotly.Plots.resize(this.charts.risk);
        }
        if (this.charts.fraud) {
            this.charts.fraud.resize();
        }
    }
}

// Initialize chart manager
const chartManager = new ChartManager();

// Handle window resize
window.addEventListener('resize', () => {
    chartManager.resizeCharts();
});

