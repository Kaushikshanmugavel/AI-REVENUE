// Dashboard utility functions and shared functionality

// Chart color schemes
const CHART_COLORS = {
    primary: '#3b82f6',
    secondary: '#10b981',
    accent: '#f59e0b',
    danger: '#ef4444',
    warning: '#f97316',
    info: '#06b6d4',
    success: '#22c55e',
    purple: '#8b5cf6'
};

const SEVERITY_COLORS = {
    'High': '#dc2626',
    'Medium': '#ea580c',
    'Low': '#16a34a'
};

// Utility functions
function formatCurrency(amount) {
    if (typeof amount !== 'number') {
        amount = parseFloat(amount) || 0;
    }
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(amount);
}

function formatNumber(number) {
    if (typeof number !== 'number') {
        number = parseFloat(number) || 0;
    }
    return new Intl.NumberFormat('en-US').format(number);
}

function formatPercentage(value, decimals = 1) {
    if (typeof value !== 'number') {
        value = parseFloat(value) || 0;
    }
    return `${value.toFixed(decimals)}%`;
}

function showNotification(message, type = 'info', duration = 5000) {
    const notification = document.createElement('div');
    const bgColor = type === 'success' ? 'bg-green-500' :
                   type === 'error' ? 'bg-red-500' :
                   type === 'warning' ? 'bg-yellow-500' :
                   'bg-blue-500';
    
    notification.className = `fixed top-4 right-4 p-4 rounded-lg shadow-lg z-50 text-white ${bgColor} transform transition-transform duration-300 translate-x-full`;
    notification.innerHTML = `
        <div class="flex items-center">
            <i class="fas fa-${type === 'success' ? 'check-circle' : 
                              type === 'error' ? 'exclamation-circle' :
                              type === 'warning' ? 'exclamation-triangle' :
                              'info-circle'} mr-2"></i>
            <span>${message}</span>
            <button class="ml-4 text-white hover:text-gray-200" onclick="this.parentElement.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Slide in animation
    setTimeout(() => {
        notification.classList.remove('translate-x-full');
    }, 100);
    
    // Auto remove
    setTimeout(() => {
        notification.classList.add('translate-x-full');
        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, 300);
    }, duration);
}

function showLoading(element, message = 'Loading...') {
    const originalContent = element.innerHTML;
    element.setAttribute('data-original-content', originalContent);
    element.innerHTML = `
        <div class="flex items-center justify-center">
            <i class="fas fa-spinner fa-spin mr-2"></i>
            ${message}
        </div>
    `;
    element.disabled = true;
}

function hideLoading(element) {
    const originalContent = element.getAttribute('data-original-content');
    if (originalContent) {
        element.innerHTML = originalContent;
        element.removeAttribute('data-original-content');
    }
    element.disabled = false;
}

// Chart utilities
function createGradient(ctx, color1, color2) {
    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, color1);
    gradient.addColorStop(1, color2);
    return gradient;
}

function generateChartData(data, xField, yField) {
    return {
        labels: data.map(item => item[xField]),
        datasets: [{
            data: data.map(item => item[yField]),
            backgroundColor: CHART_COLORS.primary,
            borderColor: CHART_COLORS.primary,
            borderWidth: 2
        }]
    };
}

// Data processing utilities
function groupBy(array, key) {
    return array.reduce((groups, item) => {
        const value = item[key];
        groups[value] = groups[value] || [];
        groups[value].push(item);
        return groups;
    }, {});
}

function aggregateData(data, groupByField, aggregateField, aggregateFunction = 'sum') {
    const groups = groupBy(data, groupByField);
    const result = [];
    
    for (const [key, items] of Object.entries(groups)) {
        let value;
        const values = items.map(item => parseFloat(item[aggregateField]) || 0);
        
        switch (aggregateFunction) {
            case 'sum':
                value = values.reduce((sum, val) => sum + val, 0);
                break;
            case 'avg':
                value = values.reduce((sum, val) => sum + val, 0) / values.length;
                break;
            case 'count':
                value = values.length;
                break;
            case 'max':
                value = Math.max(...values);
                break;
            case 'min':
                value = Math.min(...values);
                break;
            default:
                value = values.reduce((sum, val) => sum + val, 0);
        }
        
        result.push({
            [groupByField]: key,
            [aggregateField]: value,
            count: items.length
        });
    }
    
    return result;
}

// Export utilities
function exportToCSV(data, filename) {
    const csv = convertToCSV(data);
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    
    if (link.download !== undefined) {
        const url = URL.createObjectURL(blob);
        link.setAttribute('href', url);
        link.setAttribute('download', filename);
        link.style.visibility = 'hidden';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }
}

function convertToCSV(data) {
    if (!data || data.length === 0) return '';
    
    const headers = Object.keys(data[0]);
    const csvHeaders = headers.join(',');
    
    const csvRows = data.map(row => {
        return headers.map(header => {
            const value = row[header];
            // Escape commas and quotes in CSV
            if (typeof value === 'string' && (value.includes(',') || value.includes('"'))) {
                return `"${value.replace(/"/g, '""')}"`;
            }
            return value;
        }).join(',');
    });
    
    return [csvHeaders, ...csvRows].join('\n');
}

// Date utilities
function formatDate(date, format = 'short') {
    const options = format === 'long' 
        ? { year: 'numeric', month: 'long', day: 'numeric' }
        : { year: 'numeric', month: 'short', day: 'numeric' };
    
    return new Intl.DateTimeFormat('en-US', options).format(new Date(date));
}

function getDateRange(period) {
    const end = new Date();
    const start = new Date();
    
    switch (period) {
        case '7d':
            start.setDate(end.getDate() - 7);
            break;
        case '30d':
            start.setDate(end.getDate() - 30);
            break;
        case '90d':
            start.setDate(end.getDate() - 90);
            break;
        case '1y':
            start.setFullYear(end.getFullYear() - 1);
            break;
        default:
            start.setDate(end.getDate() - 30);
    }
    
    return { start, end };
}

// Animation utilities
function animateValue(element, start, end, duration = 1000) {
    const range = end - start;
    const startTime = Date.now();
    
    function updateValue() {
        const elapsed = Date.now() - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        // Easing function
        const easeOutCubic = 1 - Math.pow(1 - progress, 3);
        const current = start + (range * easeOutCubic);
        
        if (element.textContent.includes('$')) {
            element.textContent = formatCurrency(current);
        } else if (element.textContent.includes('%')) {
            element.textContent = formatPercentage(current);
        } else {
            element.textContent = formatNumber(Math.round(current));
        }
        
        if (progress < 1) {
            requestAnimationFrame(updateValue);
        }
    }
    
    updateValue();
}

// Debounce utility
function debounce(func, wait, immediate) {
    let timeout;
    return function executedFunction() {
        const context = this;
        const args = arguments;
        const later = function() {
            timeout = null;
            if (!immediate) func.apply(context, args);
        };
        const callNow = immediate && !timeout;
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
        if (callNow) func.apply(context, args);
    };
}

// Local storage utilities
function saveToLocalStorage(key, data) {
    try {
        localStorage.setItem(key, JSON.stringify(data));
        return true;
    } catch (error) {
        console.error('Error saving to localStorage:', error);
        return false;
    }
}

function loadFromLocalStorage(key) {
    try {
        const data = localStorage.getItem(key);
        return data ? JSON.parse(data) : null;
    } catch (error) {
        console.error('Error loading from localStorage:', error);
        return null;
    }
}

// Initialize global event listeners
document.addEventListener('DOMContentLoaded', function() {
    // Global keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + R for refresh (prevent default and use custom refresh)
        if ((e.ctrlKey || e.metaKey) && e.key === 'r') {
            e.preventDefault();
            const refreshBtn = document.getElementById('refreshData');
            if (refreshBtn) {
                refreshBtn.click();
            }
        }
        
        // Ctrl/Cmd + E for export
        if ((e.ctrlKey || e.metaKey) && e.key === 'e') {
            e.preventDefault();
            const exportBtn = document.getElementById('exportDashboard');
            if (exportBtn) {
                exportBtn.click();
            }
        }
    });
    
    // Global error handler for charts
    window.addEventListener('chartjs-render-error', function(e) {
        console.error('Chart rendering error:', e.detail);
        showNotification('Error rendering chart. Please refresh the page.', 'error');
    });
});

// Export functions for global use
window.DashboardUtils = {
    formatCurrency,
    formatNumber,
    formatPercentage,
    showNotification,
    showLoading,
    hideLoading,
    createGradient,
    generateChartData,
    groupBy,
    aggregateData,
    exportToCSV,
    formatDate,
    getDateRange,
    animateValue,
    debounce,
    saveToLocalStorage,
    loadFromLocalStorage,
    CHART_COLORS,
    SEVERITY_COLORS
};