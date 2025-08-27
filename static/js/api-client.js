// API Client for Quantum Fraud Detection Backend
class APIClient {
    constructor() {
        this.baseURL = 'http://localhost:5000';
        this.endpoints = {
            uploadTransactions: '/api/upload-transactions',
            uploadUrls: '/api/upload-url-file',
            checkUrl: '/api/check-url',
            chat: '/api/chat',
            quantumDashboard: '/api/quantum-dashboard',
            quantumAnimation: '/api/quantum-animation'
        };
    }

    // Utility method to get authentication headers
    getAuthHeaders(contentType = null) {
        const headers = {};
        
        if (contentType) {
            headers['Content-Type'] = contentType;
        }
        
        const token = localStorage.getItem('authToken');
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
            console.log('API Client: Authentication token found and added to headers');
        } else {
            console.log('API Client: No authentication token found');
        }
        
        return headers;
    }

    async uploadTransactions(file) {
        try {
            const formData = new FormData();
            formData.append('file', file);

            // For FormData, don't set Content-Type header - let browser set it automatically
            const headers = this.getAuthHeaders(); // Only Authorization header, no Content-Type

            const response = await fetch(this.baseURL + this.endpoints.uploadTransactions, {
                method: 'POST',
                headers: headers,
                body: formData
            });

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();
            return this.handleResponse(data);
        } catch (error) {
            throw new Error(`Upload failed: ${error.message}`);
        }
    }

    async uploadUrls(file) {
        try {
            const formData = new FormData();
            formData.append('file', file);

            // For FormData, don't set Content-Type header - let browser set it automatically
            const headers = this.getAuthHeaders(); // Only Authorization header, no Content-Type

            const response = await fetch(this.baseURL + this.endpoints.uploadUrls, {
                method: 'POST',
                headers: headers,
                body: formData
            });

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();
            return this.handleResponse(data);
        } catch (error) {
            throw new Error(`Upload failed: ${error.message}`);
        }
    }

    async checkUrl(url) {
        try {
            const headers = this.getAuthHeaders('application/json');

            const response = await fetch(this.baseURL + this.endpoints.checkUrl, {
                method: 'POST',
                headers: headers,
                body: JSON.stringify({ url: url })
            });

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();
            return this.handleResponse(data);
        } catch (error) {
            throw new Error(`URL check failed: ${error.message}`);
        }
    }

    async sendChat(message) {
        try {
            const headers = this.getAuthHeaders('application/json');

            const response = await fetch(this.baseURL + this.endpoints.chat, {
                method: 'POST',
                headers: headers,
                body: JSON.stringify({ message: message })
            });

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();
            return this.handleResponse(data);
        } catch (error) {
            throw new Error(`Chat failed: ${error.message}`);
        }
    }

    async getQuantumDashboard(runId) {
        try {
            const headers = this.getAuthHeaders();

            const response = await fetch(this.baseURL + `${this.endpoints.quantumDashboard}/${runId}`, {
                method: 'GET',
                headers: headers
            });

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();
            return this.handleResponse(data);
        } catch (error) {
            throw new Error(`Quantum dashboard failed: ${error.message}`);
        }
    }

    async getQuantumAnimation(runId) {
        try {
            const headers = this.getAuthHeaders();

            const response = await fetch(this.baseURL + `${this.endpoints.quantumAnimation}/${runId}`, {
                method: 'GET',
                headers: headers
            });

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();
            return this.handleResponse(data);
        } catch (error) {
            throw new Error(`Quantum animation failed: ${error.message}`);
        }
    }

    handleResponse(data) {
        if (data.status === 'success') {
            return {
                success: true,
                data: data.data,
                message: data.message
            };
        } else {
            throw new Error(data.message || 'Unknown error occurred');
        }
    }

    // Utility method to check if backend is available
    async checkHealth() {
        try {
            const response = await fetch('/', {
                method: 'GET',
                timeout: 5000
            });

            if (response.ok) {
                const data = await response.json();
                return data.status === 'ok';
            }
            return false;
        } catch (error) {
            return false;
        }
    }

    // Method to handle file validation
    validateFile(file, allowedTypes = ['.csv']) {
        const errors = [];

        // Check file size (25MB limit)
        const maxSize = 25 * 1024 * 1024; // 25MB
        if (file.size > maxSize) {
            errors.push(`File size (${(file.size / 1024 / 1024).toFixed(2)}MB) exceeds limit of 25MB`);
        }

        // Check file type
        const fileName = file.name.toLowerCase();
        const isValidType = allowedTypes.some(type => fileName.endsWith(type));
        if (!isValidType) {
            errors.push(`File type not supported. Allowed types: ${allowedTypes.join(', ')}`);
        }

        return {
            isValid: errors.length === 0,
            errors: errors
        };
    }

    // Method to create sample data for testing
    createSampleTransactionData() {
        const sampleData = [
            'from_account,to_account,amount,timestamp',
            'account_001,account_002,1000.00,2024-01-01T10:00:00',
            'account_002,account_003,500.00,2024-01-01T10:05:00',
            'account_003,account_004,750.00,2024-01-01T10:10:00',
            'account_001,account_005,2000.00,2024-01-01T10:15:00',
            'account_005,account_006,300.00,2024-01-01T10:20:00'
        ].join('\n');

        return new Blob([sampleData], { type: 'text/csv' });
    }

    createSampleUrlData() {
        const sampleData = [
            'url',
            'https://example.com/login',
            'https://secure-bank.com/verify',
            'http://suspicious-site.com/update',
            'https://legitimate-site.com',
            'http://192.168.1.1/login'
        ].join('\n');

        return new Blob([sampleData], { type: 'text/csv' });
    }

    // Test basic backend connectivity without authentication
    async testBasicConnection() {
        try {
            console.log('Testing basic backend connection to:', this.baseURL);
            const response = await fetch(this.baseURL + '/api/test', {
                method: 'GET'
            });
            
            if (response.ok) {
                const data = await response.json();
                console.log('✅ Basic backend connection successful:', data);
                return { success: true, data: data };
            } else {
                console.log('⚠️ Basic connection failed with status:', response.status);
                return { success: false, status: response.status };
            }
        } catch (error) {
            console.error('❌ Basic backend connection failed:', error);
            return { success: false, error: error.message };
        }
    }

    // Test backend connectivity
    async testBackendConnection() {
        try {
            console.log('Testing backend connection to:', this.baseURL);
            const response = await fetch(this.baseURL + '/api/health', {
                method: 'GET',
                headers: this.getAuthHeaders()
            });
            
            if (response.ok) {
                const data = await response.json();
                console.log('✅ Backend connection successful:', data);
                return { success: true, data: data };
            } else {
                console.log('⚠️ Backend responded with status:', response.status);
                return { success: false, status: response.status };
            }
        } catch (error) {
            console.error('❌ Backend connection failed:', error);
            return { success: false, error: error.message };
            }
    }
}

// Global API client instance
let apiClient;

// Initialize API client when page loads
document.addEventListener('DOMContentLoaded', () => {
    apiClient = new APIClient();
    
    // Check backend health on startup
    apiClient.checkHealth().then(isHealthy => {
        const statusIndicator = document.querySelector('.status-indicator');
        const statusDot = document.querySelector('.status-dot');
        
        if (isHealthy) {
            statusIndicator.style.background = 'rgba(0, 255, 0, 0.1)';
            statusIndicator.style.borderColor = '#00ff00';
            statusDot.style.background = '#00ff00';
            statusIndicator.querySelector('span').textContent = 'System Online';
        } else {
            statusIndicator.style.background = 'rgba(255, 0, 0, 0.1)';
            statusIndicator.style.borderColor = '#ff0000';
            statusDot.style.background = '#ff0000';
            statusIndicator.querySelector('span').textContent = 'System Offline';
        }
    });
});

// Enhanced upload functions with better error handling
async function uploadTransactions() {
    if (!uiController.uploadedFiles.transactions) {
        uiController.showNotification('Please upload a transaction file first', 'error');
        return;
    }

    const file = uiController.uploadedFiles.transactions;
    const validation = apiClient.validateFile(file);
    
    if (!validation.isValid) {
        uiController.showNotification(validation.errors.join(', '), 'error');
        return;
    }

    uiController.showLoading(true);
    
    try {
        const result = await apiClient.uploadTransactions(file);
        
        uiController.showLoading(false);
        uiController.showNotification('Transaction analysis completed!', 'success');
        uiController.updateResultsPanel(result.data);
        uiController.showPanel('results');
        
        // Update 3D scene with results
        if (scene3D) {
            scene3D.updateWithResults(result.data);
        }
    } catch (error) {
        uiController.showLoading(false);
        uiController.showNotification(error.message, 'error');
    }
}

async function uploadUrls() {
    if (!uiController.uploadedFiles.urls) {
        uiController.showNotification('Please upload a URL file first', 'error');
        return;
    }

    const file = uiController.uploadedFiles.urls;
    const validation = apiClient.validateFile(file);
    
    if (!validation.isValid) {
        uiController.showNotification(validation.errors.join(', '), 'error');
        return;
    }

    uiController.showLoading(true);
    
    try {
        const result = await apiClient.uploadUrls(file);
        
        uiController.showLoading(false);
        uiController.showNotification('URL analysis completed!', 'success');
        uiController.updateResultsPanel(result.data);
        uiController.showPanel('results');
    } catch (error) {
        uiController.showLoading(false);
        uiController.showNotification(error.message, 'error');
    }
}

async function sendChat() {
    const chatInput = document.getElementById('chat-input');
    const message = chatInput.value.trim();
    
    if (!message) return;
    
    // Add user message
    uiController.addChatMessage(message, true);
    chatInput.value = '';
    
    try {
        const result = await apiClient.sendChat(message);
        uiController.addChatMessage(result.data.response);
    } catch (error) {
        uiController.addChatMessage('Sorry, I encountered an error. Please try again.');
    }
}

// Sample data functions for testing
function loadSampleTransactionData() {
    const sampleData = apiClient.createSampleTransactionData();
    const file = new File([sampleData], 'sample_transactions.csv', { type: 'text/csv' });
    
    uiController.uploadedFiles.transactions = file;
    uiController.updateUploadArea('transactions', 'sample_transactions.csv');
    uiController.showNotification('Sample transaction data loaded', 'success');
}

function loadSampleUrlData() {
    const sampleData = apiClient.createSampleUrlData();
    const file = new File([sampleData], 'sample_urls.csv', { type: 'text/csv' });
    
    uiController.uploadedFiles.urls = file;
    uiController.updateUploadArea('urls', 'sample_urls.csv');
    uiController.showNotification('Sample URL data loaded', 'success');
}

// Add sample data buttons to the interface
document.addEventListener('DOMContentLoaded', () => {
    // Add sample data buttons to upload panel
    const uploadPanel = document.getElementById('upload-panel');
    const sampleButtonsDiv = document.createElement('div');
    sampleButtonsDiv.style.marginTop = '1rem';
    sampleButtonsDiv.style.paddingTop = '1rem';
    sampleButtonsDiv.style.borderTop = '1px solid #333';
    
    sampleButtonsDiv.innerHTML = `
        <h4 style="margin-bottom: 0.5rem; color: #00d4ff;">Sample Data</h4>
        <button class="btn" style="margin-bottom: 0.5rem;" onclick="loadSampleTransactionData()">
            Load Sample Transactions
        </button>
        <button class="btn secondary" onclick="loadSampleUrlData()">
            Load Sample URLs
        </button>
    `;
    
    uploadPanel.appendChild(sampleButtonsDiv);
});
