/**
 * Bus Ticket Booking System - Main JavaScript
 */

// DOM Ready
document.addEventListener('DOMContentLoaded', function() {
    // Mobile menu toggle
    const hamburger = document.querySelector('.hamburger');
    const navMenu = document.querySelector('.nav-menu');
    
    if (hamburger) {
        hamburger.addEventListener('click', function() {
            navMenu.classList.toggle('active');
            hamburger.classList.toggle('active');
        });
    }
    
    // Close mobile menu when clicking outside
    document.addEventListener('click', function(event) {
        if (navMenu && navMenu.classList.contains('active')) {
            if (!event.target.closest('.navbar')) {
                navMenu.classList.remove('active');
                if (hamburger) hamburger.classList.remove('active');
            }
        }
    });
    
    // Auto-hide flash messages
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });
    
    // Form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;
            
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    isValid = false;
                    field.style.borderColor = 'var(--danger-color)';
                } else {
                    field.style.borderColor = 'var(--gray-300)';
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                showAlert('Please fill in all required fields', 'error');
            }
        });
    });
});

// Slideout animation
const style = document.createElement('style');
style.textContent = `
    @keyframes slideOut {
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Utility Functions

/**
 * Show alert message
 */
function showAlert(message, type = 'success') {
    const flashContainer = document.querySelector('.flash-container') || createFlashContainer();
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.innerHTML = `
        <span>${message}</span>
        <button class="close-alert" onclick="this.parentElement.remove()">×</button>
    `;
    
    flashContainer.appendChild(alert);
    
    setTimeout(() => {
        alert.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => alert.remove(), 300);
    }, 5000);
}

/**
 * Create flash container if it doesn't exist
 */
function createFlashContainer() {
    const container = document.createElement('div');
    container.className = 'flash-container';
    document.body.appendChild(container);
    return container;
}

/**
 * Format currency
 */
function formatCurrency(amount) {
    const numeric = parseFloat(amount);
    if (Number.isNaN(numeric)) {
        return '৳0.00';
    }
    return '৳' + numeric.toFixed(2).replace(/\d(?=(\d{3})+\.)/g, '$&,');
}

/**
 * Format date
 */
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(dateString).toLocaleDateString('en-IN', options);
}

/**
 * Format time
 */
function formatTime(timeString) {
    const [hours, minutes] = timeString.split(':');
    const hour = parseInt(hours);
    const ampm = hour >= 12 ? 'PM' : 'AM';
    const displayHour = hour % 12 || 12;
    return `${displayHour}:${minutes} ${ampm}`;
}

/**
 * Confirm dialog
 */
function confirmAction(message) {
    return confirm(message);
}

/**
 * Debounce function
 */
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

/**
 * API call helper
 */
async function apiCall(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Request failed');
        }
        
        return data;
    } catch (error) {
        console.error('API Error:', error);
        showAlert(error.message, 'error');
        throw error;
    }
}

/**
 * Load available seats dynamically
 */
async function loadAvailableSeats(scheduleId) {
    try {
        const data = await apiCall(`/api/available-seats/${scheduleId}`);
        return data;
    } catch (error) {
        console.error('Error loading seats:', error);
        return null;
    }
}

/**
 * Calculate fare dynamically
 */
async function calculateFare(baseFare, numSeats) {
    try {
        const data = await apiCall('/api/fare-calculator', {
            method: 'POST',
            body: JSON.stringify({ base_fare: baseFare, num_seats: numSeats })
        });
        return data;
    } catch (error) {
        console.error('Error calculating fare:', error);
        return null;
    }
}

/**
 * Check booking status
 */
async function checkBookingStatus(bookingId) {
    try {
        const data = await apiCall(`/api/booking-status/${bookingId}`);
        return data;
    } catch (error) {
        console.error('Error checking booking status:', error);
        return null;
    }
}

/**
 * Smooth scroll
 */
function smoothScroll(target) {
    document.querySelector(target).scrollIntoView({
        behavior: 'smooth'
    });
}

/**
 * Copy to clipboard
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showAlert('Copied to clipboard!', 'success');
    }).catch(err => {
        console.error('Failed to copy:', err);
        showAlert('Failed to copy', 'error');
    });
}

/**
 * Print page section
 */
function printSection(sectionId) {
    const section = document.getElementById(sectionId);
    if (section) {
        const printWindow = window.open('', '', 'height=600,width=800');
        printWindow.document.write('<html><head><title>Print</title>');
        printWindow.document.write('<link rel="stylesheet" href="/static/css/style.css">');
        printWindow.document.write('</head><body>');
        printWindow.document.write(section.innerHTML);
        printWindow.document.write('</body></html>');
        printWindow.document.close();
        printWindow.print();
    }
}

/**
 * Download as PDF (requires external library)
 */
function downloadPDF(elementId, filename) {
    // This would require a library like jsPDF or html2pdf
    // Placeholder for future implementation
    showAlert('PDF download feature coming soon!', 'info');
}

/**
 * Form data to JSON
 */
function formToJSON(form) {
    const formData = new FormData(form);
    const json = {};
    for (const [key, value] of formData.entries()) {
        json[key] = value;
    }
    return json;
}

/**
 * Validate email
 */
function isValidEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

/**
 * Validate phone number (Indian format)
 */
function isValidPhone(phone) {
    const re = /^[6-9]\d{9}$/;
    return re.test(phone);
}

/**
 * Loading spinner
 */
function showLoading(show = true) {
    let spinner = document.getElementById('loading-spinner');
    
    if (show) {
        if (!spinner) {
            spinner = document.createElement('div');
            spinner.id = 'loading-spinner';
            spinner.innerHTML = `
                <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; 
                     background: rgba(0,0,0,0.5); display: flex; align-items: center; 
                     justify-content: center; z-index: 9999;">
                    <div style="background: white; padding: 2rem; border-radius: 8px;">
                        <i class="fas fa-spinner fa-spin" style="font-size: 2rem; color: #2563eb;"></i>
                        <p style="margin-top: 1rem;">Loading...</p>
                    </div>
                </div>
            `;
            document.body.appendChild(spinner);
        }
    } else {
        if (spinner) {
            spinner.remove();
        }
    }
}

// Export functions for use in other scripts
window.BusBooking = {
    showAlert,
    formatCurrency,
    formatDate,
    formatTime,
    confirmAction,
    debounce,
    apiCall,
    loadAvailableSeats,
    calculateFare,
    checkBookingStatus,
    smoothScroll,
    copyToClipboard,
    printSection,
    downloadPDF,
    formToJSON,
    isValidEmail,
    isValidPhone,
    showLoading
};
