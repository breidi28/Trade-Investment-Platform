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

// Confirm delete trade
function confirmDelete(tradeId) {
    if (confirm('Are you sure you want to delete this trade? This action cannot be undone.')) {
        window.location.href = '/delete_trade/' + tradeId;
    }
}

// Sidebar toggle functionality
document.addEventListener('DOMContentLoaded', function() {
    const sidebarToggle = document.querySelector('.sidebar-toggle');
    const sidebar = document.querySelector('.sidebar');
    const sidebarOverlay = document.querySelector('.sidebar-overlay');
    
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
    
    // Validate profit matches result
    const tradeForm = document.querySelector('form[action*="add_trade"], form[action*="edit_trade"]');
    
    if (tradeForm) {
        tradeForm.addEventListener('submit', function(e) {
            const resultSelect = document.getElementById('result');
            const profitUsdInput = document.getElementById('profit_usd');
            const profitPctInput = document.getElementById('profit_pct');
            
            if (!resultSelect || !profitUsdInput || !profitPctInput) return;
            
            const result = resultSelect.value;
            const profitUsd = parseFloat(profitUsdInput.value) || 0;
            const profitPct = parseFloat(profitPctInput.value) || 0;
            
            if (result === 'Win' && (profitUsd < 0 || profitPct < 0)) {
                alert('A Win cannot have negative profit values. Please enter positive values.');
                e.preventDefault();
                return false;
            }
            
            if (result === 'Loss' && (profitUsd > 0 || profitPct > 0)) {
                alert('A Loss cannot have positive profit values. Please enter negative values.');
                e.preventDefault();
                return false;
            }
            
            if (result === 'Break Even' && (profitUsd !== 0 || profitPct !== 0)) {
                alert('Break Even must have zero profit values.');
                e.preventDefault();
                return false;
            }
        });
    }
});
