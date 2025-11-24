/**
 * Enhanced form validation for Personal Finance App
 * Provides client-side validation with backend integration
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize form validation
    initializeFormValidation();
    initializePasswordConfirmation();
    initializeAmountValidation();
});

function initializeFormValidation() {
    // Bootstrap form validation
    const forms = document.querySelectorAll('.needs-validation');
    
    Array.from(forms).forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
}

function initializePasswordConfirmation() {
    const passwordField = document.getElementById('password');
    const confirmPasswordField = document.getElementById('confirm_password');
    
    if (passwordField && confirmPasswordField) {
        function validatePasswordMatch() {
            const password = passwordField.value;
            const confirmPassword = confirmPasswordField.value;
            
            if (confirmPassword !== password) {
                confirmPasswordField.setCustomValidity('Passwords do not match');
                confirmPasswordField.classList.add('is-invalid');
                
                // Add or update feedback message
                let feedback = confirmPasswordField.parentNode.querySelector('.invalid-feedback');
                if (!feedback) {
                    feedback = document.createElement('div');
                    feedback.className = 'invalid-feedback';
                    confirmPasswordField.parentNode.appendChild(feedback);
                }
                feedback.textContent = 'Passwords do not match';
            } else {
                confirmPasswordField.setCustomValidity('');
                confirmPasswordField.classList.remove('is-invalid');
                confirmPasswordField.classList.add('is-valid');
                
                // Remove feedback message
                const feedback = confirmPasswordField.parentNode.querySelector('.invalid-feedback');
                if (feedback) {
                    feedback.remove();
                }
            }
        }
        
        confirmPasswordField.addEventListener('input', validatePasswordMatch);
        passwordField.addEventListener('input', function() {
            if (confirmPasswordField.value) {
                validatePasswordMatch();
            }
        });
    }
}

function initializeAmountValidation() {
    const amountFields = document.querySelectorAll('input[name="amount"]');
    
    amountFields.forEach(function(field) {
        field.addEventListener('input', function() {
            const value = parseFloat(this.value);
            
            if (isNaN(value) || value <= 0) {
                this.setCustomValidity('Amount must be a positive number');
                this.classList.add('is-invalid');
                
                let feedback = this.parentNode.querySelector('.invalid-feedback');
                if (!feedback) {
                    feedback = document.createElement('div');
                    feedback.className = 'invalid-feedback';
                    this.parentNode.appendChild(feedback);
                }
                feedback.textContent = 'Please enter a valid positive amount';
            } else if (value > 999999.99) {
                this.setCustomValidity('Amount is too large (maximum: $999,999.99)');
                this.classList.add('is-invalid');
                
                let feedback = this.parentNode.querySelector('.invalid-feedback');
                if (!feedback) {
                    feedback = document.createElement('div');
                    feedback.className = 'invalid-feedback';
                    this.parentNode.appendChild(feedback);
                }
                feedback.textContent = 'Amount is too large (maximum: $999,999.99)';
            } else {
                this.setCustomValidity('');
                this.classList.remove('is-invalid');
                this.classList.add('is-valid');
                
                const feedback = this.parentNode.querySelector('.invalid-feedback');
                if (feedback) {
                    feedback.remove();
                }
            }
        });
        
        // Format amount on blur
        field.addEventListener('blur', function() {
            const value = parseFloat(this.value);
            if (!isNaN(value) && value > 0) {
                this.value = value.toFixed(2);
            }
        });
    });
}

// Username validation for registration
function initializeUsernameValidation() {
    const usernameField = document.getElementById('username');
    
    if (usernameField && usernameField.closest('form').action.includes('register')) {
        usernameField.addEventListener('input', function() {
            const username = this.value.trim();
            
            if (username.length < 3) {
                this.setCustomValidity('Username must be at least 3 characters long');
                this.classList.add('is-invalid');
            } else if (!/^[a-zA-Z0-9_]+$/.test(username)) {
                this.setCustomValidity('Username can only contain letters, numbers, and underscores');
                this.classList.add('is-invalid');
            } else {
                this.setCustomValidity('');
                this.classList.remove('is-invalid');
                this.classList.add('is-valid');
            }
        });
    }
}

// Email validation enhancement
function initializeEmailValidation() {
    const emailFields = document.querySelectorAll('input[type="email"]');
    
    emailFields.forEach(function(field) {
        field.addEventListener('input', function() {
            const email = this.value.trim();
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            
            if (email && !emailRegex.test(email)) {
                this.setCustomValidity('Please enter a valid email address');
                this.classList.add('is-invalid');
            } else {
                this.setCustomValidity('');
                this.classList.remove('is-invalid');
                if (email) {
                    this.classList.add('is-valid');
                }
            }
        });
    });
}

// Initialize all validations
document.addEventListener('DOMContentLoaded', function() {
    initializeUsernameValidation();
    initializeEmailValidation();
});

// Real-time form feedback
function showFormFeedback(message, type = 'info') {
    // Remove existing alerts
    const existingAlerts = document.querySelectorAll('.alert-auto-dismiss');
    existingAlerts.forEach(alert => alert.remove());
    
    // Create new alert
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show alert-auto-dismiss`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at top of main content
    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
}

// Enhanced form submission with loading states
function enhanceFormSubmission() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn && form.checkValidity()) {
                // Show loading state
                const originalText = submitBtn.innerHTML;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
                submitBtn.disabled = true;
                
                // Re-enable after 10 seconds as fallback
                setTimeout(() => {
                    submitBtn.innerHTML = originalText;
                    submitBtn.disabled = false;
                }, 10000);
            }
        });
    });
}

// Initialize enhanced form submission
document.addEventListener('DOMContentLoaded', enhanceFormSubmission);
