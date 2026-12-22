const CONFIG = {
    getApiUrl() {
        const customUrl = localStorage.getItem('api_url');
        if (customUrl) {
            return customUrl;
        }

        // Auto-detect localhost
        if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
            return 'http://localhost:5002';
        }

        // Same-origin Kubernetes Ingress / reverse-proxy hostnames
        if (window.location.hostname.endsWith('.local')) {
            return window.location.origin;
        }
        
        // Default Render server URL
        return 'https://job-recommendation-system-ml-nlp.onrender.com';
    }
};

// Check API health
async function checkApiHealth() {
    const url = CONFIG.getApiUrl();
    try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 4000); // 4s timeout
        
        // We ping /api/health endpoint which responds fast and safely
        const response = await fetch(`${url}/api/health`, { 
            method: 'GET', 
            signal: controller.signal 
        });
        clearTimeout(timeoutId);
        // Any response code signifies the server is up and CORS is configured
        return response.status >= 200 && response.status < 500;
    } catch (e) {
        console.warn('API health check failed:', e);
        return false;
    }
}

