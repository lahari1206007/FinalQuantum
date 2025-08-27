// UI Controller for Quantum Fraud Detection 2D Interface

class UIController {
    constructor() {
        this.uploadedFiles = {
            transactions: null,
            urls: null
        };
        this.apiClient = new APIClient();
        
        this.init();
    }

    init() {
        this.setupFileUploads();
        this.setupDragAndDrop();
        this.setupChatInterface();
        this.checkAuth();
    }

    checkAuth() {
        const token = localStorage.getItem('authToken');
        const userData = localStorage.getItem('userData');
        
        if (!token || !userData) {
            window.location.href = '/login';
            return;
        }
        
        try {
            const user = JSON.parse(userData);
            document.getElementById('username').textContent = user.username;
        } catch (e) {
            console.error('Error parsing user data:', e);
            this.logout();
        }
    }

    setupFileUploads() {
        // Setup drag and drop for all upload areas
        const uploadAreas = document.querySelectorAll('.upload-area');
        uploadAreas.forEach(area => {
            area.addEventListener('dragover', (e) => {
                e.preventDefault();
                area.classList.add('dragover');
            });

            area.addEventListener('dragleave', (e) => {
                e.preventDefault();
                area.classList.remove('dragover');
            });

            area.addEventListener('drop', (e) => {
                e.preventDefault();
                area.classList.remove('dragover');
                
                const files = e.dataTransfer.files;
                if (files.length > 0) {
                    const file = files[0];
                    this.handleFileUpload(file, area);
                }
            });
        });
    }

    setupDragAndDrop() {
        // Additional drag and drop setup if needed
        document.addEventListener('dragover', (e) => e.preventDefault());
        document.addEventListener('drop', (e) => e.preventDefault());
    }

    setupChatInterface() {
        const chatInput = document.getElementById('chat-input');
        if (chatInput) {
            chatInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.sendChat();
                }
            });
        }
    }

    handleFileUpload(file, uploadArea) {
        console.log('File upload triggered:', file.name);
        
        const isTransactionUpload = uploadArea.closest('.sidebar-section').querySelector('h3').textContent.includes('Transaction');
        const type = isTransactionUpload ? 'transactions' : 'urls';
        
        console.log('File type detected:', type);
        
        if (!file.name.toLowerCase().endsWith('.csv')) {
            this.showAlert('Please upload a CSV file', 'error');
            return;
        }

        this.uploadedFiles[type] = file;
        console.log('File stored:', this.uploadedFiles);
        this.showAlert(`File "${file.name}" uploaded successfully`, 'success');
        
        // Update upload area to show selected file
        const uploadText = uploadArea.querySelector('p');
        if (uploadText) {
            uploadText.textContent = `📁 ${file.name}`;
        }
    }

    async analyzeTransactions() {
        console.log('=== ANALYZING TRANSACTIONS ===');
        console.log('Uploaded files:', this.uploadedFiles);
        
        if (!this.uploadedFiles.transactions) {
            this.showAlert('Please upload a transaction file first', 'error');
            return;
        }

        this.showLoading(true);
        chartManager.showLoading();

        try {
            // Check chart status before analysis
            console.log('Checking chart status...');
            const chartStatus = chartManager.checkChartStatus();
            console.log('Chart status result:', chartStatus);
            
            const result = await this.apiClient.uploadTransactions(this.uploadedFiles.transactions);
            console.log('API response:', result);

            if (result.status === 'success') {
                this.showAlert('Transaction analysis completed successfully', 'success');
                this.displayTransactionResults(result.data);
            } else {
                this.showAlert(result.message || 'Analysis failed', 'error');
            }
        } catch (error) {
            console.error('Error analyzing transactions:', error);
            this.showAlert('Failed to analyze transactions: ' + error.message, 'error');
        } finally {
            this.showLoading(false);
            chartManager.hideLoading();
        }
    }

    async analyzeUrls() {
        if (!this.uploadedFiles.urls) {
            this.showAlert('Please upload a URL file first', 'error');
            return;
        }

        this.showLoading(true);
        chartManager.showLoading();

        try {
            const result = await this.apiClient.uploadUrls(this.uploadedFiles.urls);

            if (result.status === 'success') {
                this.showAlert('URL analysis completed successfully', 'success');
                this.displayUrlResults(result.data);
            } else {
                this.showAlert(result.message || 'Analysis failed', 'error');
            }
        } catch (error) {
            console.error('Error analyzing URLs:', error);
            this.showAlert('Failed to analyze URLs: ' + error.message, 'error');
        } finally {
            this.showLoading(false);
            chartManager.hideLoading();
        }
    }

    async checkUrl() {
        const urlInput = document.getElementById('url-input');
        const url = urlInput.value.trim();

        if (!url) {
            this.showAlert('Please enter a URL to check', 'error');
            return;
        }

        this.showLoading(true);

        try {
            const result = await this.apiClient.checkUrl(url);

            if (result.status === 'success') {
                this.showAlert(`URL analysis: ${result.data.prediction} (Risk: ${(result.data.risk_score * 100).toFixed(1)}%)`, 'info');
                this.displayUrlCheckResult(result.data);
            } else {
                this.showAlert(result.message || 'URL check failed', 'error');
            }
        } catch (error) {
            console.error('Error checking URL:', error);
            this.showAlert('Failed to check URL: ' + error.message, 'error');
        } finally {
            this.showLoading(false);
        }
    }

    async sendChat() {
        const chatInput = document.getElementById('chat-input');
        const message = chatInput.value.trim();

        if (!message) {
            this.showAlert('Please enter a message', 'error');
            return;
        }

        this.showLoading(true);

        try {
            const result = await this.apiClient.sendChat(message);

            if (result.status === 'success') {
                this.displayChatResponse(result.data.response);
                chatInput.value = '';
            } else {
                this.showAlert(result.message || 'Chat failed', 'error');
            }
        } catch (error) {
            console.error('Error sending chat:', error);
            this.showAlert('Failed to send message: ' + error.message, 'error');
        } finally {
            this.showLoading(false);
        }
    }

    displayTransactionResults(data) {
        console.log('=== DISPLAYING TRANSACTION RESULTS ===');
        console.log('Raw data received:', data);
        
        const resultsSection = document.getElementById('results-section');
        const resultsContent = document.getElementById('results-content');

        // Prepare chart data with extensive logging
        console.log('Preparing chart data...');
        
        const networkData = this.prepareNetworkData(data);
        const fraudData = this.prepareFraudData(data);
        const quantumData = this.prepareQuantumData(data);
        const riskData = this.prepareRiskData(data);
        
        console.log('Prepared data:', {
            network: networkData,
            fraud: fraudData,
            quantum: quantumData,
            risk: riskData
        });

        // Force chart updates immediately
        console.log('Forcing immediate chart updates...');
        
        // Update each chart individually with error handling
        try {
            console.log('Updating network chart...');
            chartManager.updateNetworkChart(networkData);
        } catch (e) {
            console.error('Error updating network chart:', e);
        }
        
        try {
            console.log('Updating fraud chart...');
            chartManager.updateFraudChart(fraudData);
        } catch (e) {
            console.error('Error updating fraud chart:', e);
        }
        
        try {
            console.log('Updating quantum chart...');
            chartManager.updateQuantumChart(quantumData);
        } catch (e) {
            console.error('Error updating quantum chart:', e);
        }
        
        try {
            console.log('Updating risk chart...');
            chartManager.updateRiskChart(riskData);
        } catch (e) {
            console.error('Error updating risk chart:', e);
        }

        // Display enhanced fraud analysis
        const fraudAnalysis = data.fraud_analysis || {};
        const optimizationSummary = data.optimization_summary || {};
        const summary = data.summary || {};
        
        let fraudDetailsHTML = '';
        if (fraudAnalysis.fraud_details) {
            fraudDetailsHTML = Object.entries(fraudAnalysis.fraud_details).map(([account, details]) => `
                <div class="fraud-detail-item">
                    <h5>Account: ${account}</h5>
                    <p><strong>Risk Score:</strong> ${fraudAnalysis.risk_scores?.[account] || 'N/A'}</p>
                    <p><strong>Risk Factors:</strong> ${details.risk_factors?.join(', ') || 'None'}</p>
                    <p><strong>Total Amount:</strong> $${details.total_amount?.toFixed(2) || '0.00'}</p>
                    <p><strong>Connected Accounts:</strong> ${details.connected_accounts?.length || 0}</p>
                    <p><strong>Degree:</strong> ${details.degree || 'N/A'}</p>
                </div>
            `).join('');
        }

        resultsContent.innerHTML = `
            <div class="result-item">
                <h4>📊 Analysis Summary</h4>
                <p><strong>Clusters detected:</strong> ${data.clusters_detected}</p>
                <p><strong>Fraud nodes found:</strong> ${data.fraud_nodes.length}</p>
                <p><strong>Method used:</strong> ${data.method_used}</p>
                <p><strong>Total nodes analyzed:</strong> ${optimizationSummary.total_nodes_analyzed || summary?.num_nodes || 'N/A'}</p>
            </div>
            
            <div class="result-item">
                <h4>🎯 Risk Distribution</h4>
                <div class="risk-distribution">
                    <div class="risk-item low">
                        <span class="risk-label">Low Risk</span>
                        <span class="risk-count">${optimizationSummary.risk_distribution?.low || 0}</span>
                    </div>
                    <div class="risk-item medium">
                        <span class="risk-label">Medium Risk</span>
                        <span class="risk-count">${optimizationSummary.risk_distribution?.medium || 0}</span>
                    </div>
                    <div class="risk-item high">
                        <span class="risk-label">High Risk</span>
                        <span class="risk-count">${optimizationSummary.risk_distribution?.high || 0}</span>
                    </div>
                </div>
            </div>
            
            <div class="result-item">
                <h4>🚨 Fraud Categories</h4>
                <div class="fraud-categories">
                    <div class="category-item">
                        <span class="category-label">High Degree Nodes:</span>
                        <span class="category-count">${fraudAnalysis.high_degree_nodes?.size || 0}</span>
                    </div>
                    <div class="category-item">
                        <span class="category-label">High Value Nodes:</span>
                        <span class="category-count">${fraudAnalysis.high_value_nodes?.size || 0}</span>
                    </div>
                    <div class="category-item">
                        <span class="category-label">Suspicious Patterns:</span>
                        <span class="category-count">${fraudAnalysis.suspicious_patterns?.size || 0}</span>
                    </div>
                    <div class="category-item">
                        <span class="category-label">Community Anomalies:</span>
                        <span class="category-count">${fraudAnalysis.community_anomalies?.size || 0}</span>
                    </div>
                </div>
            </div>
            
            <div class="result-item">
                <h4>📋 Fraudulent Account Details</h4>
                <div class="fraud-details">
                    ${fraudDetailsHTML || '<p>No fraudulent accounts detected</p>'}
                </div>
            </div>
            
            <div class="result-item">
                <h4>🔗 Visualization</h4>
                <p><a href="${data.visual_graph_url}" target="_blank" class="btn btn-secondary">View Network Graph</a></p>
            </div>
        `;

        resultsSection.style.display = 'block';
        console.log('Transaction results displayed successfully');
        
        // Force another round of chart updates after a delay
        setTimeout(() => {
            console.log('=== FORCING DELAYED CHART UPDATES ===');
            try {
                chartManager.updateNetworkChart(networkData);
                chartManager.updateFraudChart(fraudData);
                chartManager.updateQuantumChart(quantumData);
                chartManager.updateRiskChart(riskData);
                console.log('Delayed chart updates completed');
            } catch (e) {
                console.error('Error in delayed chart updates:', e);
            }
        }, 1000);
    }

    displayUrlResults(data) {
        const resultsSection = document.getElementById('results-section');
        const resultsContent = document.getElementById('results-content');

        // Update charts with URL data
        const chartData = {
            phishing: {
                risk: this.preparePhishingRiskData(data.results)
            }
        };
        chartManager.updateAllCharts(chartData);

        // Display detailed results
        const phishingCount = data.results.filter(r => r.prediction === 'phishing').length;
        const legitCount = data.results.filter(r => r.prediction === 'legit').length;

        resultsContent.innerHTML = `
            <div class="result-item">
                <h4>URL Analysis Summary</h4>
                <p>Total URLs analyzed: ${data.results.length}</p>
                <p>Phishing URLs: ${phishingCount}</p>
                <p>Legitimate URLs: ${legitCount}</p>
            </div>
            <div class="result-item">
                <h4>Sample Results</h4>
                ${data.results.slice(0, 5).map(result => `
                    <p><strong>${result.url}</strong> - ${result.prediction} (${(result.risk_score * 100).toFixed(1)}%)</p>
                `).join('')}
            </div>
        `;

        resultsSection.style.display = 'block';
    }

    displayUrlCheckResult(data) {
        const resultsSection = document.getElementById('results-section');
        const resultsContent = document.getElementById('results-content');

        resultsContent.innerHTML = `
            <div class="result-item">
                <h4>URL Check Result</h4>
                <p><strong>URL:</strong> ${data.url}</p>
                <p><strong>Prediction:</strong> ${data.prediction}</p>
                <p><strong>Risk Score:</strong> ${(data.risk_score * 100).toFixed(1)}%</p>
                <p><strong>Explanation:</strong> ${data.explanation}</p>
            </div>
        `;

        resultsSection.style.display = 'block';
    }

    displayChatResponse(response) {
        const resultsSection = document.getElementById('results-section');
        const resultsContent = document.getElementById('results-content');

        resultsContent.innerHTML = `
            <div class="result-item">
                <h4>AI Assistant Response</h4>
                <p>${response}</p>
            </div>
        `;

        resultsSection.style.display = 'block';
    }

    prepareNetworkData(data) {
        console.log('Preparing network data from:', data);
        
        // Extract network data from the transaction analysis results
        const summary = data.summary || {};
        const fraudNodes = data.fraud_nodes || [];
        
        const networkData = {
            totalNodes: summary.num_nodes || 0,
            totalEdges: summary.num_edges || 0,
            fraudNodes: fraudNodes.length,
            clusters: data.clusters_detected || 0,
            method: data.method_used || 'unknown'
        };
        
        console.log('Prepared network data:', networkData);
        return networkData;
    }

    prepareFraudData(data) {
        console.log('Preparing fraud data from:', data);
        
        const fraudAnalysis = data.fraud_analysis || {};
        const summary = data.summary || {};
        
        const totalNodes = summary.num_nodes || 0;
        const fraudNodes = data.fraud_nodes?.length || 0;
        const highDegreeNodes = fraudAnalysis.high_degree_nodes?.size || 0;
        const highValueNodes = fraudAnalysis.high_value_nodes?.size || 0;
        const suspiciousNodes = highDegreeNodes + highValueNodes;
        const legitimateNodes = Math.max(0, totalNodes - fraudNodes - suspiciousNodes);

        const fraudData = {
            legitimate: legitimateNodes,
            suspicious: suspiciousNodes,
            fraudulent: fraudNodes,
            total: totalNodes
        };
        
        console.log('Prepared fraud data:', fraudData);
        return fraudData;
    }

    prepareQuantumData(data) {
        console.log('Preparing quantum data from:', data);
        
        const optimizationSummary = data.optimization_summary || {};
        const quantumViz = data.quantum_visualizations || {};
        
        // Extract real quantum optimization data if available
        if (optimizationSummary.optimization_progress && optimizationSummary.optimization_progress.length > 0) {
            const progress = optimizationSummary.optimization_progress;
            const quantumData = {
                iterations: progress.map((_, i) => i + 1),
                costs: progress.map(p => p.cost || p.value || 0.5),
                energy: progress.map(p => p.energy || 0.0),
                convergence: optimizationSummary.convergence_rate || 0.0
            };
            console.log('Prepared quantum data (real):', quantumData);
            return quantumData;
        }
        
        // Fallback to placeholder data
        const placeholderData = {
            iterations: [1, 2, 3, 4, 5],
            costs: [0.8, 0.6, 0.4, 0.3, 0.2],
            energy: [0.5, 0.4, 0.3, 0.2, 0.1],
            convergence: 0.85
        };
        
        console.log('Prepared quantum data (placeholder):', placeholderData);
        return placeholderData;
    }

    prepareRiskData(data) {
        console.log('Preparing risk data from:', data);
        
        const fraudAnalysis = data.fraud_analysis || {};
        const optimizationSummary = data.optimization_summary || {};
        const summary = data.summary || {};
        
        const totalNodes = summary.num_nodes || 0;
        const fraudNodes = data.fraud_nodes?.length || 0;
        
        // Use risk distribution from optimization summary if available
        if (optimizationSummary.risk_distribution) {
            const riskDist = optimizationSummary.risk_distribution;
            const riskData = {
                labels: ['Low', 'Medium', 'High', 'Critical'],
                values: [
                    riskDist.low || 0,
                    riskDist.medium || 0,
                    riskDist.high || 0,
                    riskDist.critical || fraudNodes
                ]
            };
            console.log('Prepared risk data (from optimization):', riskData);
            return riskData;
        }
        
        // Calculate risk distribution based on fraud analysis
        const highDegreeNodes = fraudAnalysis.high_degree_nodes?.size || 0;
        const highValueNodes = fraudAnalysis.high_value_nodes?.size || 0;
        const suspiciousPatterns = fraudAnalysis.suspicious_patterns?.size || 0;
        const communityAnomalies = fraudAnalysis.community_anomalies?.size || 0;
        
        const highRisk = fraudNodes;
        const mediumRisk = highDegreeNodes + highValueNodes;
        const lowRisk = Math.max(0, totalNodes - highRisk - mediumRisk);
        
        const calculatedRiskData = {
            labels: ['Low', 'Medium', 'High', 'Critical'],
            values: [lowRisk, mediumRisk, highRisk, fraudNodes]
        };
        
        console.log('Prepared risk data (calculated):', calculatedRiskData);
        return calculatedRiskData;
    }

    preparePhishingRiskData(results) {
        const riskLevels = { low: 0, medium: 0, high: 0, critical: 0 };
        
        results.forEach(result => {
            const score = result.risk_score;
            if (score < 0.25) riskLevels.low++;
            else if (score < 0.5) riskLevels.medium++;
            else if (score < 0.75) riskLevels.high++;
            else riskLevels.critical++;
        });

        return {
            labels: ['Low', 'Medium', 'High', 'Critical'],
            values: [riskLevels.low, riskLevels.medium, riskLevels.high, riskLevels.critical]
        };
    }

    showLoading(show) {
        const loading = document.getElementById('loading');
        if (show) {
            loading.classList.add('show');
        } else {
            loading.classList.remove('show');
        }
    }

    showAlert(message, type = 'info') {
        const alertsContainer = document.getElementById('alerts');
        const alert = document.createElement('div');
        alert.className = `alert alert-${type}`;
        alert.textContent = message;

        alertsContainer.appendChild(alert);

        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alert.parentNode) {
                alert.parentNode.removeChild(alert);
            }
        }, 5000);
    }

    logout() {
        localStorage.removeItem('authToken');
        localStorage.removeItem('userData');
        window.location.href = '/login';
    }

    // Debug method to test chart updates
    testChartUpdates() {
        console.log('Testing chart updates...');
        
        // Create test data
        const testData = {
            transactions: {
                network: {
                    totalNodes: 25,
                    totalEdges: 45,
                    fraudNodes: 3,
                    clusters: 5,
                    method: 'quantum_optimization'
                },
                fraud: {
                    legitimate: 18,
                    suspicious: 4,
                    fraudulent: 3,
                    total: 25
                },
                quantum: {
                    iterations: [1, 2, 3, 4, 5],
                    costs: [0.9, 0.7, 0.5, 0.3, 0.2],
                    energy: [0.8, 0.6, 0.4, 0.2, 0.1],
                    convergence: 0.85
                },
                risk: {
                    labels: ['Low', 'Medium', 'High', 'Critical'],
                    values: [18, 4, 3, 3]
                }
            }
        };
        
        console.log('Test data created:', testData);
        chartManager.updateAllCharts(testData);
        this.showAlert('Test chart updates completed', 'success');
    }

    // Debug method to reset charts
    resetCharts() {
        console.log('Resetting charts...');
        chartManager.ensureChartsInitialized();
        this.showAlert('Charts reset to initial state', 'info');
    }

    // Debug method to check chart status
    checkChartStatus() {
        console.log('Checking chart status...');
        const status = chartManager.checkChartStatus();
        console.log('Chart status:', status);
        this.showAlert(`Chart status: Network=${status.network}, Fraud=${status.fraud}, Quantum=${status.quantum}, Risk=${status.risk}`, 'info');
    }

    // Force complete chart refresh with simple test data
    forceChartRefresh() {
        console.log('=== FORCING COMPLETE CHART REFRESH ===');
        
        // Simple test data
        const testData = {
            network: {
                totalNodes: 15,
                totalEdges: 25,
                fraudNodes: 2,
                clusters: 3,
                method: 'test_method'
            },
            fraud: {
                legitimate: 12,
                suspicious: 1,
                fraudulent: 2,
                total: 15
            },
            quantum: {
                iterations: [1, 2, 3],
                costs: [0.9, 0.6, 0.3],
                energy: [0.7, 0.4, 0.1],
                convergence: 0.8
            },
            risk: {
                labels: ['Low', 'Medium', 'High', 'Critical'],
                values: [12, 1, 2, 2]
            }
        };
        
        console.log('Test data for refresh:', testData);
        
        // Force update each chart
        try {
            console.log('Refreshing network chart...');
            chartManager.updateNetworkChart(testData.network);
            
            console.log('Refreshing fraud chart...');
            chartManager.updateFraudChart(testData.fraud);
            
            console.log('Refreshing quantum chart...');
            chartManager.updateQuantumChart(testData.quantum);
            
            console.log('Refreshing risk chart...');
            chartManager.updateRiskChart(testData.risk);
            
            this.showAlert('All charts refreshed with test data', 'success');
        } catch (e) {
            console.error('Error during chart refresh:', e);
            this.showAlert('Chart refresh failed: ' + e.message, 'error');
        }
    }

    // Comprehensive chart test
    comprehensiveChartTest() {
        console.log('=== COMPREHENSIVE CHART TEST ===');
        
        // Step 1: Check if chart manager exists
        if (!chartManager) {
            console.error('❌ ChartManager not found!');
            this.showAlert('ChartManager not found!', 'error');
            return;
        }
        console.log('✅ ChartManager found');
        
        // Step 2: Ensure charts are initialized
        console.log('Step 2: Ensuring charts are initialized...');
        const reinitialized = chartManager.ensureChartsInitialized();
        console.log(`Reinitialized ${reinitialized} charts`);
        
        // Step 3: Check chart status
        console.log('Step 3: Checking chart status...');
        const status = chartManager.checkChartStatus();
        console.log('Chart status:', status);
        
        // Step 4: Test with simple data
        console.log('Step 4: Testing with simple data...');
        const testData = {
            network: {
                totalNodes: 10,
                totalEdges: 15,
                fraudNodes: 1,
                clusters: 2,
                method: 'test'
            },
            fraud: {
                legitimate: 8,
                suspicious: 1,
                fraudulent: 1,
                total: 10
            },
            quantum: {
                iterations: [1, 2, 3],
                costs: [0.8, 0.5, 0.2],
                energy: [0.6, 0.3, 0.1],
                convergence: 0.75
            },
            risk: {
                labels: ['Low', 'Medium', 'High'],
                values: [8, 1, 1]
            }
        };
        
        // Step 5: Update charts
        console.log('Step 5: Updating charts...');
        try {
            chartManager.updateNetworkChart(testData.network);
            chartManager.updateFraudChart(testData.fraud);
            chartManager.updateQuantumChart(testData.quantum);
            chartManager.updateRiskChart(testData.risk);
            console.log('✅ All charts updated successfully');
            this.showAlert('Comprehensive test completed successfully!', 'success');
        } catch (error) {
            console.error('❌ Error updating charts:', error);
            this.showAlert('Chart update failed: ' + error.message, 'error');
        }
        
        // Step 6: Final status check
        console.log('Step 6: Final status check...');
        setTimeout(() => {
            const finalStatus = chartManager.checkChartStatus();
            console.log('Final chart status:', finalStatus);
        }, 1000);
    }

    // Test chart updates with CSV-like data structure
    testCSVChartUpdates() {
        console.log('=== TESTING CSV CHART UPDATES ===');
        
        // Simulate the exact data structure that would come from CSV processing
        const csvTestData = {
            summary: {
                num_nodes: 25,
                num_edges: 45
            },
            fraud_nodes: ['A001', 'A005', 'A010'],
            clusters_detected: 4,
            method_used: 'quantum_enhanced',
            fraud_analysis: {
                high_degree_nodes: new Set(['A001', 'A005']),
                high_value_nodes: new Set(['A010']),
                suspicious_patterns: new Set(['A001', 'A005', 'A010']),
                community_anomalies: new Set(['A001'])
            },
            optimization_summary: {
                optimization_progress: [
                    { cost: 0.9, energy: 0.8 },
                    { cost: 0.7, energy: 0.6 },
                    { cost: 0.5, energy: 0.4 },
                    { cost: 0.3, energy: 0.2 },
                    { cost: 0.2, energy: 0.1 }
                ],
                convergence_rate: 0.85,
                risk_distribution: {
                    low: 18,
                    medium: 3,
                    high: 2,
                    critical: 2
                }
            }
        };
        
        console.log('CSV test data:', csvTestData);
        
        // Prepare chart data using the same methods
        const networkData = this.prepareNetworkData(csvTestData);
        const fraudData = this.prepareFraudData(csvTestData);
        const quantumData = this.prepareQuantumData(csvTestData);
        const riskData = this.prepareRiskData(csvTestData);
        
        console.log('Prepared chart data:', {
            network: networkData,
            fraud: fraudData,
            quantum: quantumData,
            risk: riskData
        });
        
        // Update charts
        try {
            console.log('Updating charts with CSV test data...');
            
            chartManager.updateNetworkChart(networkData);
            console.log('✅ Network chart updated');
            
            chartManager.updateFraudChart(fraudData);
            console.log('✅ Fraud chart updated');
            
            chartManager.updateQuantumChart(quantumData);
            console.log('✅ Quantum chart updated');
            
            chartManager.updateRiskChart(riskData);
            console.log('✅ Risk chart updated');
            
            this.showAlert('CSV chart test completed successfully!', 'success');
        } catch (error) {
            console.error('❌ CSV chart test failed:', error);
            this.showAlert('CSV chart test failed: ' + error.message, 'error');
        }
    }

    // Test basic backend connectivity without authentication
    async testBasicBackendConnection() {
        console.log('=== TESTING BASIC BACKEND CONNECTIVITY ===');
        
        try {
            const result = await this.apiClient.testBasicConnection();
            
            if (result.success) {
                console.log('✅ Basic backend connection successful:', result.data);
                this.showAlert('Basic backend connection successful! Backend is accessible.', 'success');
                return true;
            } else {
                console.log('❌ Basic backend connection failed:', result);
                this.showAlert(`Basic backend connection failed: Status ${result.status}`, 'error');
                return false;
            }
        } catch (error) {
            console.error('❌ Error testing basic backend connectivity:', error);
            this.showAlert('Error testing basic backend connectivity: ' + error.message, 'error');
            return false;
        }
    }

    // Test backend connectivity
    async testBackendConnectivity() {
        console.log('=== TESTING BACKEND CONNECTIVITY ===');
        
        try {
            const result = await this.apiClient.testBackendConnection();
            
            if (result.success) {
                console.log('✅ Backend connection successful:', result.data);
                this.showAlert('Backend connection successful! Backend is running and accessible.', 'success');
                return true;
            } else {
                console.log('❌ Backend connection failed:', result);
                this.showAlert(`Backend connection failed: ${result.error || 'Unknown error'}`, 'error');
                return false;
            }
        } catch (error) {
            console.error('❌ Error testing backend connectivity:', error);
            this.showAlert('Error testing backend connectivity: ' + error.message, 'error');
            return false;
        }
    }

    // Enhanced health check that tests both frontend and backend
    async performHealthCheck() {
        console.log('=== PERFORMING HEALTH CHECK ===');
        
        // Test backend connectivity
        const backendOk = await this.testBackendConnectivity();
        
        if (backendOk) {
            // Test chart functionality
            console.log('Testing chart functionality...');
            try {
                const chartStatus = chartManager.checkChartStatus();
                console.log('Chart status:', chartStatus);
                
                if (chartStatus.network && chartStatus.fraud && chartStatus.quantum && chartStatus.risk) {
                    this.showAlert('Health check passed! Backend and charts are working correctly.', 'success');
                } else {
                    this.showAlert('Backend is working but some charts may have issues. Check console for details.', 'warning');
                }
            } catch (error) {
                console.error('Chart functionality test failed:', error);
                this.showAlert('Backend is working but chart functionality test failed.', 'warning');
            }
        } else {
            this.showAlert('Health check failed! Backend is not accessible. Check if Flask app is running.', 'error');
        }
    }
}

// Initialize UI controller
const uiController = new UIController();

// Global functions for HTML onclick handlers
function analyzeTransactions() {
    uiController.analyzeTransactions();
}

function analyzeUrls() {
    uiController.analyzeUrls();
}

function checkUrl() {
    uiController.checkUrl();
}

function sendChat() {
    uiController.sendChat();
}

function logout() {
    uiController.logout();
}

function handleTransactionUpload(event) {
    const file = event.target.files[0];
    if (file) {
        uiController.handleFileUpload(file, event.target.parentElement);
    }
}

function handleUrlUpload(event) {
    const file = event.target.files[0];
    if (file) {
        uiController.handleFileUpload(file, event.target.parentElement);
    }
}

// Debug functions
function testChartUpdates() {
    uiController.testChartUpdates();
}

function resetCharts() {
    uiController.resetCharts();
}

function checkChartStatus() {
    uiController.checkChartStatus();
}

function forceChartRefresh() {
    uiController.forceChartRefresh();
}

function ensureChartsInitialized() {
    chartManager.ensureChartsInitialized();
}

function comprehensiveChartTest() {
    uiController.comprehensiveChartTest();
}

function testBasicBackendConnection() {
    uiController.testBasicBackendConnection();
}

function performHealthCheck() {
    uiController.performHealthCheck();
}

function runNetworkDiagnostics() {
    uiController.runNetworkDiagnostics();
}
