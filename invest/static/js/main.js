// Set today's date in the date input
function setToday() {
    const dateInput = document.getElementById('date');
    const today = new Date();
    const year = today.getFullYear();
    const month = String(today.getMonth() + 1).padStart(2, '0');
    const day = String(today.getDate()).padStart(2, '0');
    dateInput.value = `${year}-${month}-${day}`;
}

// Set current time in the time input
function setNow() {
    const timeInput = document.getElementById('time');
    const now = new Date();
    const hours = String(now.getHours()).padStart(2, '0');
    const minutes = String(now.getMinutes()).padStart(2, '0');
    timeInput.value = `${hours}:${minutes}`;
}

// Handle market dropdown change
function handleMarketChange() {
    const marketSelect = document.getElementById('market');
    const customInput = document.getElementById('market-custom');
    
    if (marketSelect.value === 'custom') {
        customInput.classList.remove('hidden');
        customInput.required = true;
        marketSelect.required = false;
    } else {
        customInput.classList.add('hidden');
        customInput.required = false;
        marketSelect.required = true;
    }
}

// Handle setup dropdown change
function handleSetupChange() {
    const setupSelect = document.getElementById('setup');
    const customInput = document.getElementById('setup-custom');
    
    if (setupSelect.value === 'custom') {
        customInput.classList.remove('hidden');
        customInput.required = true;
        setupSelect.required = false;
    } else {
        customInput.classList.add('hidden');
        customInput.required = false;
        setupSelect.required = true;
    }
}

// Handle liquidity dropdown change
function handleLiquidityChange() {
    const liquiditySelect = document.getElementById('liquidity');
    const customInput = document.getElementById('liquidity-custom');
    
    if (liquiditySelect.value === 'custom') {
        customInput.classList.remove('hidden');
        customInput.required = true;
        liquiditySelect.required = false;
    } else {
        customInput.classList.add('hidden');
        customInput.required = false;
        liquiditySelect.required = true;
    }
}

// Toast notification system
function showToast(message, type = 'success') {
    const toastContainer = document.getElementById('toastContainer');
    if (!toastContainer) return;
    
    const toastId = 'toast-' + Date.now();
    const iconMap = {
        'success': 'bi-check-circle-fill',
        'error': 'bi-x-circle-fill',
        'warning': 'bi-exclamation-triangle-fill',
        'info': 'bi-info-circle-fill'
    };
    
    const bgMap = {
        'success': 'bg-success',
        'error': 'bg-danger',
        'warning': 'bg-warning',
        'info': 'bg-info'
    };
    
    const toastHTML = `
        <div id="${toastId}" class="toast align-items-center text-white ${bgMap[type]} border-0" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <div class="toast-body">
                    <i class="bi ${iconMap[type]} me-2"></i>
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHTML);
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement, { delay: 4000 });
    toast.show();
    
    toastElement.addEventListener('hidden.bs.toast', function() {
        toastElement.remove();
    });
}

// Confirm delete trade with modal
function confirmDelete(tradeId) {
    const modal = new bootstrap.Modal(document.getElementById('deleteConfirmModal'));
    const confirmBtn = document.getElementById('confirmDeleteBtn');
    
    confirmBtn.onclick = function() {
        window.location.href = '/delete_trade/' + tradeId;
    };
    
    modal.show();
}

// Duplicate trade
function duplicateTrade(tradeId) {
    // Redirect to edit page with duplicate parameter
    window.location.href = `/edit_trade/${tradeId}?duplicate=true`;
}

// View trade details in modal
function viewTradeDetails(tradeId) {
    showToast('Trade details view coming soon!', 'info');
    // TODO: Implement modal with full trade details
}

// Add note to trade
function addTradeNote(tradeId) {
    const note = prompt('Enter note for this trade:');
    if (note && note.trim()) {
        showToast('Note functionality coming soon!', 'info');
        // TODO: Implement AJAX call to save note
    }
}

// Quick search trades (redirect to trade history with search parameter)
function quickSearchTrades(event) {
    const searchTerm = event.target.value.trim();
    
    // If Enter key is pressed, navigate to trade history with search
    if (event.key === 'Enter' && searchTerm) {
        window.location.href = `/trade_history?search=${encodeURIComponent(searchTerm)}`;
    }
}

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Don't trigger shortcuts when typing in input fields (except ESC)
    const activeElement = document.activeElement;
    const isInputField = activeElement.tagName === 'INPUT' || activeElement.tagName === 'TEXTAREA' || activeElement.tagName === 'SELECT';
    
    // Ctrl/Cmd + N: Add new trade
    if ((e.ctrlKey || e.metaKey) && e.key === 'n' && !isInputField) {
        e.preventDefault();
        window.location.href = '/add_trade';
    }
    
    // Ctrl/Cmd + H: Trade history
    if ((e.ctrlKey || e.metaKey) && e.key === 'h' && !isInputField) {
        e.preventDefault();
        window.location.href = '/trade_history';
    }
    
    // Ctrl/Cmd + D: Dashboard
    if ((e.ctrlKey || e.metaKey) && e.key === 'd' && !isInputField) {
        e.preventDefault();
        window.location.href = '/';
    }
    
    // Ctrl/Cmd + F: Focus search box
    if ((e.ctrlKey || e.metaKey) && e.key === 'f') {
        const searchBox = document.getElementById('quickSearch');
        if (searchBox) {
            e.preventDefault();
            searchBox.focus();
        }
    }
    
    // ESC: Close modals or clear search
    if (e.key === 'Escape') {
        if (isInputField && activeElement.id === 'quickSearch') {
            activeElement.value = '';
            activeElement.blur();
        } else {
            const modals = document.querySelectorAll('.modal.show');
            modals.forEach(modal => {
                const modalInstance = bootstrap.Modal.getInstance(modal);
                if (modalInstance) modalInstance.hide();
            });
        }
    }
});

// Highlight search terms in trade history
function highlightSearchTerms() {
    const urlParams = new URLSearchParams(window.location.search);
    const searchTerm = urlParams.get('search');
    
    if (searchTerm && searchTerm.trim()) {
        const searchLower = searchTerm.toLowerCase();
        const cells = document.querySelectorAll('.trades-table tbody td');
        
        cells.forEach(cell => {
            const text = cell.textContent;
            const textLower = text.toLowerCase();
            
            if (textLower.includes(searchLower)) {
                // Find the search term position (case insensitive)
                const index = textLower.indexOf(searchLower);
                const before = text.substring(0, index);
                const match = text.substring(index, index + searchTerm.length);
                const after = text.substring(index + searchTerm.length);
                
                // Wrap matched text in highlight span
                cell.innerHTML = `${before}<mark class="search-highlight">${match}</mark>${after}`;
            }
        });
        
        // Show search info toast
        showToast(`Showing results for: "${searchTerm}"`, 'info');
    }
}

// Sticky stats bar toggle on scroll
let lastScrollTop = 0;
const stickyBar = document.getElementById('stickyStatsBar');

if (stickyBar) {
    window.addEventListener('scroll', function() {
        const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
        
        if (scrollTop > 200) {
            if (scrollTop > lastScrollTop) {
                // Scrolling down - hide bar
                stickyBar.classList.remove('show');
            } else {
                // Scrolling up - show bar
                stickyBar.classList.add('show');
            }
        } else {
            // At top - hide bar
            stickyBar.classList.remove('show');
        }
        
        lastScrollTop = scrollTop;
    });
}

// Sidebar toggle functionality
document.addEventListener('DOMContentLoaded', function() {
    const sidebarToggle = document.querySelector('.sidebar-toggle');
    const sidebar = document.querySelector('.sidebar');
    const sidebarOverlay = document.querySelector('.sidebar-overlay');
    
    // Check for flash messages and show as toasts
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(function(flash) {
        const type = flash.dataset.type || 'info';
        const message = flash.textContent;
        showToast(message, type);
        flash.remove();
    });
    
    // Highlight search terms if on trade history page
    if (window.location.pathname === '/trade_history' || window.location.pathname === '/trade-history') {
        highlightSearchTerms();
    }
    
    if (sidebarToggle && sidebar) {
        // Toggle sidebar on button click
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('hidden');
            sidebarOverlay.classList.toggle('active');
            sidebarToggle.classList.toggle('shifted');
        });
        
        // Close sidebar when clicking overlay
        if (sidebarOverlay) {
            sidebarOverlay.addEventListener('click', function() {
                sidebar.classList.remove('hidden');
                sidebar.classList.remove('active');
                sidebarOverlay.classList.remove('active');
                sidebarToggle.classList.remove('shifted');
            });
        }
        
        // Close sidebar when clicking a nav link on mobile
        const navItems = document.querySelectorAll('.nav-item');
        navItems.forEach(function(item) {
            item.addEventListener('click', function() {
                if (window.innerWidth <= 768) {
                    sidebar.classList.remove('active');
                    sidebarOverlay.classList.remove('active');
                }
            });
        });
    }
    
    // Form validation with Bootstrap styling
    const tradeForm = document.querySelector('form[action*="add_trade"], form[action*="edit_trade"]');
    
    if (tradeForm) {
        // Real-time validation for date (prevent future dates)
        const dateInput = document.getElementById('date');
        if (dateInput) {
            dateInput.addEventListener('change', function() {
                const selectedDate = new Date(this.value);
                const today = new Date();
                today.setHours(0, 0, 0, 0);
                
                if (selectedDate > today) {
                    this.classList.add('is-invalid');
                    this.classList.remove('is-valid');
                    let feedback = this.nextElementSibling;
                    if (!feedback || !feedback.classList.contains('invalid-feedback')) {
                        feedback = document.createElement('div');
                        feedback.className = 'invalid-feedback';
                        this.parentNode.appendChild(feedback);
                    }
                    feedback.textContent = 'Future dates are not allowed';
                } else {
                    this.classList.remove('is-invalid');
                    this.classList.add('is-valid');
                }
            });
        }
        
        // Real-time profit validation based on result
        const resultSelect = document.getElementById('result');
        const profitUsdInput = document.getElementById('profit_usd');
        const profitPctInput = document.getElementById('profit_pct');
        
        function validateProfits() {
            if (!resultSelect || !profitUsdInput || !profitPctInput) return;
            
            const result = resultSelect.value;
            const profitUsd = parseFloat(profitUsdInput.value) || 0;
            const profitPct = parseFloat(profitPctInput.value) || 0;
            
            let isValid = true;
            let message = '';
            
            if (result === 'Win' && (profitUsd < 0 || profitPct < 0)) {
                isValid = false;
                message = 'Win trades must have positive profit values';
            } else if (result === 'Loss' && (profitUsd > 0 || profitPct > 0)) {
                isValid = false;
                message = 'Loss trades must have negative profit values';
            } else if (result === 'Break Even' && (profitUsd !== 0 || profitPct !== 0)) {
                isValid = false;
                message = 'Break Even trades must have zero profit';
            }
            
            [profitUsdInput, profitPctInput].forEach(input => {
                if (!isValid) {
                    input.classList.add('is-invalid');
                    input.classList.remove('is-valid');
                    let feedback = input.nextElementSibling;
                    if (!feedback || !feedback.classList.contains('invalid-feedback')) {
                        feedback = document.createElement('div');
                        feedback.className = 'invalid-feedback';
                        input.parentNode.appendChild(feedback);
                    }
                    feedback.textContent = message;
                } else if (input.value) {
                    input.classList.remove('is-invalid');
                    input.classList.add('is-valid');
                }
            });
            
            return isValid;
        }
        
        if (resultSelect) resultSelect.addEventListener('change', validateProfits);
        if (profitUsdInput) profitUsdInput.addEventListener('input', validateProfits);
        if (profitPctInput) profitPctInput.addEventListener('input', validateProfits);
        
        // Form submit validation
        tradeForm.addEventListener('submit', function(e) {
            if (!validateProfits()) {
                e.preventDefault();
                showToast('Please fix the validation errors before submitting', 'error');
                return false;
            }
            
            // Add validation styling to all required fields
            const requiredFields = tradeForm.querySelectorAll('[required]');
            let hasEmpty = false;
            
            requiredFields.forEach(field => {
                if (!field.value) {
                    field.classList.add('is-invalid');
                    hasEmpty = true;
                } else {
                    field.classList.remove('is-invalid');
                    field.classList.add('is-valid');
                }
            });
            
            if (hasEmpty) {
                e.preventDefault();
                showToast('Please fill in all required fields', 'error');
                return false;
            }
        });
    }
});
