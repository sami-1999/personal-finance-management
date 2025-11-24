// Main JavaScript for Personal Finance Manager

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    initializeTooltips();
    
    // Initialize form validations
    initializeFormValidations();
    
    // Initialize date pickers
    initializeDatePickers();
    
    // Initialize animations
    initializeAnimations();
});

// Initialize Bootstrap tooltips
function initializeTooltips() {
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Form validation enhancements
function initializeFormValidations() {
    // Add real-time validation feedback
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        const inputs = form.querySelectorAll('input[required], select[required]');
        inputs.forEach(input => {
            input.addEventListener('blur', validateField);
            input.addEventListener('input', clearValidationError);
        });
    });
    
    // Amount input formatting
    const amountInputs = document.querySelectorAll('input[type="number"][step="0.01"]');
    amountInputs.forEach(input => {
        input.addEventListener('blur', formatAmount);
    });
}

function validateField(event) {
    const field = event.target;
    const value = field.value.trim();
    
    // Remove existing validation classes
    field.classList.remove('is-valid', 'is-invalid');
    
    // Check if field is required and empty
    if (field.hasAttribute('required') && !value) {
        field.classList.add('is-invalid');
        showFieldError(field, 'This field is required');
        return false;
    }
    
    // Validate email format
    if (field.type === 'email' && value) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(value)) {
            field.classList.add('is-invalid');
            showFieldError(field, 'Please enter a valid email address');
            return false;
        }
    }
    
    // Validate amount
    if (field.type === 'number' && field.hasAttribute('min') && value) {
        const minValue = parseFloat(field.getAttribute('min'));
        if (parseFloat(value) < minValue) {
            field.classList.add('is-invalid');
            showFieldError(field, `Amount must be at least $${minValue}`);
            return false;
        }
    }
    
    // If validation passes
    field.classList.add('is-valid');
    clearFieldError(field);
    return true;
}

function clearValidationError(event) {
    const field = event.target;
    field.classList.remove('is-invalid', 'is-valid');
    clearFieldError(field);
}

function showFieldError(field, message) {
    // Remove existing error message
    clearFieldError(field);
    
    // Create error message element
    const errorDiv = document.createElement('div');
    errorDiv.className = 'invalid-feedback';
    errorDiv.textContent = message;
    
    // Insert after the field
    field.parentNode.insertBefore(errorDiv, field.nextSibling);
}

function clearFieldError(field) {
    const errorDiv = field.parentNode.querySelector('.invalid-feedback');
    if (errorDiv) {
        errorDiv.remove();
    }
}

function formatAmount(event) {
    const input = event.target;
    const value = parseFloat(input.value);
    
    if (!isNaN(value)) {
        input.value = value.toFixed(2);
    }
}

// Date picker initialization
function initializeDatePickers() {
    const dateInputs = document.querySelectorAll('input[type="date"]');
    dateInputs.forEach(input => {
        // Set max date to today for past transactions
        if (input.name === 'date') {
            const today = new Date().toISOString().split('T')[0];
            input.setAttribute('max', today);
            
            // Set default to today if no value
            if (!input.value) {
                input.value = today;
            }
        }
    });
}

// Animation initialization
function initializeAnimations() {
    // Fade in animations for cards
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            card.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });
}

// Utility functions
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Chart utility functions
function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(value);
}

function formatDate(dateString) {
    return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

// Loading state management
function showLoading(element) {
    element.classList.add('loading');
    element.style.pointerEvents = 'none';
}

function hideLoading(element) {
    element.classList.remove('loading');
    element.style.pointerEvents = 'auto';
}

// Form submission with loading state
function submitFormWithLoading(form) {
    const submitButton = form.querySelector('button[type="submit"]');
    const originalText = submitButton.innerHTML;
    
    // Show loading state
    submitButton.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Processing...';
    submitButton.disabled = true;
    
    // Reset after form submission (you may want to handle this differently)
    setTimeout(() => {
        submitButton.innerHTML = originalText;
        submitButton.disabled = false;
    }, 2000);
}

// Confirmation dialogs
function confirmDelete(message = 'Are you sure you want to delete this item?') {
    return new Promise((resolve) => {
        if (confirm(message)) {
            resolve(true);
        } else {
            resolve(false);
        }
    });
}

// Local storage utilities for user preferences
function saveUserPreference(key, value) {
    try {
        localStorage.setItem(`finance_app_${key}`, JSON.stringify(value));
    } catch (e) {
        console.warn('Could not save user preference:', e);
    }
}

function getUserPreference(key, defaultValue = null) {
    try {
        const value = localStorage.getItem(`finance_app_${key}`);
        return value ? JSON.parse(value) : defaultValue;
    } catch (e) {
        console.warn('Could not read user preference:', e);
        return defaultValue;
    }
}

// Theme management (future enhancement)
function toggleTheme() {
    const currentTheme = getUserPreference('theme', 'light');
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';
    
    document.body.setAttribute('data-theme', newTheme);
    saveUserPreference('theme', newTheme);
    
    showNotification(`Switched to ${newTheme} theme`, 'success');
}

// Initialize theme on page load
function initializeTheme() {
    const savedTheme = getUserPreference('theme', 'light');
    document.body.setAttribute('data-theme', savedTheme);
}

// Search and filter utilities
function filterTable(input, tableId) {
    const filter = input.value.toLowerCase();
    const table = document.getElementById(tableId);
    const rows = table.getElementsByTagName('tbody')[0].getElementsByTagName('tr');
    
    for (let i = 0; i < rows.length; i++) {
        const row = rows[i];
        const cells = row.getElementsByTagName('td');
        let found = false;
        
        for (let j = 0; j < cells.length; j++) {
            const cell = cells[j];
            if (cell.textContent.toLowerCase().indexOf(filter) > -1) {
                found = true;
                break;
            }
        }
        
        row.style.display = found ? '' : 'none';
    }
}

// Export utilities
function exportTableToCSV(tableId, filename = 'data.csv') {
    const table = document.getElementById(tableId);
    const rows = table.querySelectorAll('tr');
    const csvContent = [];
    
    rows.forEach(row => {
        const cells = row.querySelectorAll('th, td');
        const rowData = Array.from(cells).map(cell => 
            '"' + cell.textContent.replace(/"/g, '""') + '"'
        );
        csvContent.push(rowData.join(','));
    });
    
    const csv = csvContent.join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    
    window.URL.revokeObjectURL(url);
}

// Form auto-save (draft functionality)
function initializeAutoSave() {
    const forms = document.querySelectorAll('form[data-autosave]');
    
    forms.forEach(form => {
        const formId = form.getAttribute('data-autosave');
        
        // Load saved data
        const savedData = getUserPreference(`form_${formId}`);
        if (savedData) {
            Object.keys(savedData).forEach(key => {
                const field = form.querySelector(`[name="${key}"]`);
                if (field) {
                    field.value = savedData[key];
                }
            });
        }
        
        // Save on input
        form.addEventListener('input', () => {
            const formData = new FormData(form);
            const data = {};
            formData.forEach((value, key) => {
                data[key] = value;
            });
            saveUserPreference(`form_${formId}`, data);
        });
        
        // Clear on submit
        form.addEventListener('submit', () => {
            localStorage.removeItem(`finance_app_form_${formId}`);
        });
    });
}

// Initialize auto-save when DOM is ready
document.addEventListener('DOMContentLoaded', initializeAutoSave);

// Mobile responsiveness helpers
function isMobile() {
    return window.innerWidth <= 768;
}

function adaptForMobile() {
    if (isMobile()) {
        // Mobile-specific adjustments
        const tables = document.querySelectorAll('.table');
        tables.forEach(table => {
            table.classList.add('table-responsive');
        });
    }
}

// Window resize handler
window.addEventListener('resize', adaptForMobile);

// Initialize mobile adaptations
document.addEventListener('DOMContentLoaded', adaptForMobile);

// Global error handler
window.addEventListener('error', function(e) {
    console.error('Global error:', e.error);
    showNotification('An unexpected error occurred. Please try again.', 'danger');
});

// Unhandled promise rejection handler
window.addEventListener('unhandledrejection', function(e) {
    console.error('Unhandled promise rejection:', e.reason);
    showNotification('An error occurred while processing your request.', 'warning');
});
