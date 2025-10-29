// Trading Helper - Main JavaScript
// Global Socket.io connection
let socket = null;
let connectionRetryCount = 0;
const MAX_RETRY_COUNT = 5;

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', function() {
    initializeSocket();
    initializeTheme();
    initializeEventListeners();
    updateConnectionStatus(false);
});

// Socket.io Connection Management
function initializeSocket() {
    try {
        socket = io.connect(location.protocol + '//' + document.domain + ':' + location.port, {
            reconnection: true,
            reconnectionDelay: 1000,
            reconnectionDelayMax: 5000,
            reconnectionAttempts: MAX_RETRY_COUNT
        });

        socket.on('connect', function() {
            console.log('? Connected to server');
            connectionRetryCount = 0;
            updateConnectionStatus(true);
            showNotification('Connected to Trading System', 'success');
        });

        socket.on('disconnect', function() {
            console.log('? Disconnected from server');
            updateConnectionStatus(false);
            showNotification('Disconnected from server', 'warning');
        });

        socket.on('connect_error', function(error) {
            console.error('Connection error:', error);
            connectionRetryCount++;
            updateConnectionStatus(false);
            
            if (connectionRetryCount >= MAX_RETRY_COUNT) {
                showNotification('Failed to connect to server', 'error');
            }
        });

        socket.on('reconnect', function(attemptNumber) {
            console.log('?? Reconnected after', attemptNumber, 'attempts');
            updateConnectionStatus(true);
            showNotification('Reconnected to Trading System', 'success');
        });

        // Listen for custom events
        socket.on('training_complete', function(data) {
            console.log('Training completed:', data);
            showNotification('Model training completed successfully', 'success');
            if (typeof loadDashboardData === 'function') {
                loadDashboardData();
            }
        });

        socket.on('training_error', function(data) {
            console.error('Training error:', data);
            showNotification('Model training failed: ' + data.error, 'error');
        });

        socket.on('alert', function(data) {
            console.log('Alert received:', data);
            showNotification(data.message || 'New alert received', 'warning');
        });

        socket.on('status_update', function(data) {
            console.log('Status update:', data);
            if (typeof updateDashboardUI === 'function') {
                updateDashboardUI(data);
            }
        });

    } catch (error) {
        console.error('Failed to initialize socket:', error);
        updateConnectionStatus(false);
    }
}

// Connection Status Update
function updateConnectionStatus(isConnected) {
    const statusDot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');
    const connectionStatus = document.getElementById('connectionStatus');

    if (statusDot) {
        if (isConnected) {
            statusDot.classList.remove('disconnected');
            statusDot.style.background = 'var(--success-color)';
        } else {
            statusDot.classList.add('disconnected');
            statusDot.style.background = 'var(--danger-color)';
        }
    }

    if (statusText) {
        statusText.textContent = isConnected ? 'Connected' : 'Disconnected';
    }

    if (connectionStatus) {
        if (isConnected) {
            connectionStatus.style.background = 'rgba(16, 185, 129, 0.1)';
            connectionStatus.style.borderColor = 'rgba(16, 185, 129, 0.3)';
        } else {
            connectionStatus.style.background = 'rgba(239, 68, 68, 0.1)';
            connectionStatus.style.borderColor = 'rgba(239, 68, 68, 0.3)';
        }
    }
}

// Theme Management
function initializeTheme() {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-theme', savedTheme);
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
}

// Event Listeners
function initializeEventListeners() {
    // Mobile menu toggle
    const mobileToggle = document.getElementById('mobileToggle');
    const sidebar = document.getElementById('sidebar');
    
    if (mobileToggle && sidebar) {
        mobileToggle.addEventListener('click', function() {
            sidebar.classList.toggle('active');
        });

        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', function(event) {
            if (window.innerWidth <= 992) {
                if (!sidebar.contains(event.target) && !mobileToggle.contains(event.target)) {
                    sidebar.classList.remove('active');
                }
            }
        });
    }

    // Close alert banner
    const alertClose = document.querySelector('#alertBanner .btn-close');
    if (alertClose) {
        alertClose.addEventListener('click', closeAlertBanner);
    }
}

// Notification System
function showNotification(message, type = 'info') {
    const banner = document.getElementById('alertBanner');
    const messageEl = document.getElementById('alertMessage');
    
    if (!banner || !messageEl) return;

    // Set message
    messageEl.textContent = message;
    
    // Set color based on type
    let bgColor, borderColor;
    switch(type) {
        case 'success':
            bgColor = 'rgba(16, 185, 129, 0.1)';
            borderColor = 'rgba(16, 185, 129, 0.3)';
            break;
        case 'error':
        case 'danger':
            bgColor = 'rgba(239, 68, 68, 0.1)';
            borderColor = 'rgba(239, 68, 68, 0.3)';
            break;
        case 'warning':
            bgColor = 'rgba(245, 158, 11, 0.1)';
            borderColor = 'rgba(245, 158, 11, 0.3)';
            break;
        default:
            bgColor = 'rgba(59, 130, 246, 0.1)';
            borderColor = 'rgba(59, 130, 246, 0.3)';
    }
    
    banner.style.background = bgColor;
    banner.style.border = `1px solid ${borderColor}`;
    banner.classList.remove('d-none');
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        closeAlertBanner();
    }, 5000);
}

function closeAlertBanner() {
    const banner = document.getElementById('alertBanner');
    if (banner) {
        banner.classList.add('d-none');
    }
}

// Loading Overlay
function showLoading() {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) {
        spinner.classList.remove('d-none');
    }
}

function hideLoading() {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) {
        spinner.classList.add('d-none');
    }
}

// API Helper Functions
async function apiRequest(url, options = {}) {
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
        },
    };

    const config = { ...defaultOptions, ...options };

    try {
        const response = await fetch(url, config);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
        }

        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('application/json')) {
            return await response.json();
        }
        
        return await response.text();
    } catch (error) {
        console.error('API Request failed:', error);
        throw error;
    }
}

// Format Currency
function formatCurrency(value, currency = 'USD') {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: currency,
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }).format(value);
}

// Format Number
function formatNumber(value, decimals = 2) {
    return new Intl.NumberFormat('en-US', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    }).format(value);
}

// Format Percentage
function formatPercentage(value, decimals = 2) {
    return new Intl.NumberFormat('en-US', {
        style: 'percent',
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    }).format(value / 100);
}

// Format Date
function formatDate(date, format = 'short') {
    const d = new Date(date);
    
    switch(format) {
        case 'short':
            return d.toLocaleDateString('en-US', {
                month: 'short',
                day: 'numeric',
                year: 'numeric'
            });
        case 'long':
            return d.toLocaleDateString('en-US', {
                weekday: 'long',
                month: 'long',
                day: 'numeric',
                year: 'numeric'
            });
        case 'time':
            return d.toLocaleTimeString('en-US', {
                hour: '2-digit',
                minute: '2-digit'
            });
        case 'datetime':
            return d.toLocaleString('en-US', {
                month: 'short',
                day: 'numeric',
                year: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
        default:
            return d.toLocaleDateString();
    }
}

// Debounce Function
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Throttle Function
function throttle(func, limit) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// Copy to Clipboard
async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        showNotification('Copied to clipboard', 'success');
        return true;
    } catch (error) {
        console.error('Failed to copy:', error);
        showNotification('Failed to copy to clipboard', 'error');
        return false;
    }
}

// Download Data as JSON
function downloadJSON(data, filename = 'data.json') {
    const jsonStr = JSON.stringify(data, null, 2);
    const blob = new Blob([jsonStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

// Download Data as CSV
function downloadCSV(data, filename = 'data.csv') {
    if (!data || data.length === 0) {
        showNotification('No data to export', 'warning');
        return;
    }

    const headers = Object.keys(data[0]);
    const csvContent = [
        headers.join(','),
        ...data.map(row => headers.map(header => {
            const value = row[header];
            // Escape quotes and wrap in quotes if contains comma
            if (typeof value === 'string' && (value.includes(',') || value.includes('"'))) {
                return `"${value.replace(/"/g, '""')}"`;
            }
            return value;
        }).join(','))
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

// Validate Email
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

// Validate Phone
function validatePhone(phone) {
    const re = /^[\d\s\-\+\(\)]+$/;
    return re.test(phone);
}

// Generate Random ID
function generateId(prefix = 'id') {
    return `${prefix}_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

// Get URL Parameters
function getUrlParams() {
    const params = new URLSearchParams(window.location.search);
    const result = {};
    for (const [key, value] of params) {
        result[key] = value;
    }
    return result;
}

// Update URL Parameter
function updateUrlParam(key, value) {
    const url = new URL(window.location);
    url.searchParams.set(key, value);
    window.history.pushState({}, '', url);
}

// Storage Helper
const Storage = {
    set: (key, value) => {
        try {
            localStorage.setItem(key, JSON.stringify(value));
            return true;
        } catch (error) {
            console.error('Storage set error:', error);
            return false;
        }
    },
    get: (key, defaultValue = null) => {
        try {
            const item = localStorage.getItem(key);
            return item ? JSON.parse(item) : defaultValue;
        } catch (error) {
            console.error('Storage get error:', error);
            return defaultValue;
        }
    },
    remove: (key) => {
        try {
            localStorage.removeItem(key);
            return true;
        } catch (error) {
            console.error('Storage remove error:', error);
            return false;
        }
    },
    clear: () => {
        try {
            localStorage.clear();
            return true;
        } catch (error) {
            console.error('Storage clear error:', error);
            return false;
        }
    }
};

// Chart Theme Configuration
const chartTheme = {
    backgroundColor: 'transparent',
    textColor: '#94a3b8',
    gridColor: 'rgba(255, 255, 255, 0.05)',
    lineColors: ['#2563eb', '#7c3aed', '#10b981', '#f59e0b', '#ef4444'],
    font: {
        family: "'Inter', sans-serif",
        size: 12
    }
};

// Export commonly used functions
window.TradingHelper = {
    socket,
    showNotification,
    showLoading,
    hideLoading,
    apiRequest,
    formatCurrency,
    formatNumber,
    formatPercentage,
    formatDate,
    downloadJSON,
    downloadCSV,
    copyToClipboard,
    Storage,
    chartTheme
};

// Update timestamp every second
setInterval(() => {
    const timestamp = document.getElementById('timestamp');
    if (timestamp) {
        const now = new Date();
        timestamp.textContent = now.toLocaleString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        });
    }
}, 1000);

// Log initialization
console.log('?? Trading Helper initialized');
console.log('?? Version: 2.0.0');
console.log('?? Socket.io connection status:', socket ? 'Ready' : 'Not initialized');