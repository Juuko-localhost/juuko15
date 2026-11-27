/**
 * SmartBite Restaurant - Main Client Script
 * Handles Cart, Toasts, Formatting, and User Interactions
 */

const CART_STORAGE_KEY = 'smartbite_cart';

// --- Cart Operations ---
function getCart() {
    try {
        const stored = localStorage.getItem(CART_STORAGE_KEY);
        return stored ? JSON.parse(stored) : [];
    } catch (e) {
        console.error('Error loading cart:', e);
        return [];
    }
}

function saveCart(cart) {
    try {
        localStorage.setItem(CART_STORAGE_KEY, JSON.stringify(cart));
        updateCartBadge();
    } catch (e) {
        console.error('Error saving cart:', e);
    }
}

function addToCart(item) {
    let cart = getCart();
    const existingIndex = cart.findIndex(i => i.id === item.id);

    if (existingIndex > -1) {
        cart[existingIndex].quantity += (item.quantity || 1);
    } else {
        cart.push({
            id: item.id,
            name: item.name,
            price: parseFloat(item.price),
            image: item.image,
            category: item.category,
            quantity: item.quantity || 1
        });
    }

    saveCart(cart);
    showToast(`Added "${item.name}" to your cart!`, 'success');
}

function updateQuantity(itemId, delta) {
    let cart = getCart();
    const item = cart.find(i => i.id === itemId);
    if (!item) return;

    item.quantity += delta;
    if (item.quantity <= 0) {
        cart = cart.filter(i => i.id !== itemId);
        showToast(`Removed "${item.name}" from your cart.`, 'warning');
    }

    saveCart(cart);
    if (typeof renderCartPage === 'function') {
        renderCartPage();
    }
    if (typeof renderCheckoutSummary === 'function') {
        renderCheckoutSummary();
    }
}

function removeFromCart(itemId) {
    let cart = getCart();
    const item = cart.find(i => i.id === itemId);
    const itemName = item ? item.name : 'Item';
    cart = cart.filter(i => i.id !== itemId);
    saveCart(cart);
    showToast(`Removed "${itemName}" from cart.`, 'warning');

    if (typeof renderCartPage === 'function') {
        renderCartPage();
    }
    if (typeof renderCheckoutSummary === 'function') {
        renderCheckoutSummary();
    }
}

function clearCart() {
    localStorage.removeItem(CART_STORAGE_KEY);
    updateCartBadge();
}

function getCartCount() {
    const cart = getCart();
    return cart.reduce((total, item) => total + item.quantity, 0);
}

function getCartSubtotal() {
    const cart = getCart();
    return cart.reduce((total, item) => total + (item.price * item.quantity), 0);
}

function updateCartBadge() {
    const badges = document.querySelectorAll('.cart-count-badge');
    const count = getCartCount();
    badges.forEach(badge => {
        badge.textContent = count;
        badge.style.display = count > 0 ? 'flex' : 'none';
    });
}

// --- Currency Formatting ---
function formatUGX(amount) {
    if (amount === null || amount === undefined || isNaN(amount)) {
        return 'UGX 0';
    }
    return 'UGX ' + Math.round(amount).toLocaleString('en-US');
}

// --- Toast System ---
function showToast(message, type = 'success') {
    let container = document.querySelector('.smartbite-toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'smartbite-toast-container';
        document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = `smartbite-toast ${type === 'error' ? 'toast-error' : type === 'warning' ? 'toast-warning' : ''}`;
    
    let iconClass = 'fa-check-circle text-success';
    if (type === 'error') iconClass = 'fa-exclamation-circle text-danger';
    if (type === 'warning') iconClass = 'fa-info-circle text-warning';

    toast.innerHTML = `
        <i class="fas ${iconClass} fa-lg"></i>
        <div class="flex-grow-1 font-weight-500" style="font-size: 0.92rem;">${message}</div>
        <button type="button" class="btn-close btn-sm ms-2" onclick="this.parentElement.remove()"></button>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        if (toast.parentElement) {
            toast.style.transition = 'opacity 0.4s ease';
            toast.style.opacity = '0';
            setTimeout(() => toast.remove(), 400);
        }
    }, 4000);
}

// --- Safe API Response Parsing ---
async function parseJsonResponse(response) {
    const contentType = response.headers.get('content-type') || '';
    const text = await response.text();

    if (!text) {
        if (!response.ok) {
            throw new Error(`Request failed (${response.status} ${response.statusText || 'Error'}).`);
        }
        return {};
    }

    try {
        return JSON.parse(text);
    } catch (e) {
        if (contentType.includes('text/html') || text.trimStart().startsWith('<')) {
            throw new Error(`Server returned an unexpected HTML response (${response.status}). Please ensure the Flask server and MongoDB are running.`);
        }
        throw new Error(`Invalid server response (${response.status}).`);
    }
}

// --- Logout Action ---
async function logoutUser() {
    try {
        const response = await fetch('/api/logout', { method: 'POST' });
        if (response.ok) {
            showToast('Logged out successfully.', 'success');
            setTimeout(() => {
                window.location.href = '/login';
            }, 600);
        }
    } catch (e) {
        console.error('Logout error:', e);
        window.location.href = '/login';
    }
}

// Initialize on DOM load
document.addEventListener('DOMContentLoaded', () => {
    updateCartBadge();
});
