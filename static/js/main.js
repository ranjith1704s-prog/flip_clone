// Flipkart Clone Main JavaScript

// Initialize on document ready
document.addEventListener('DOMContentLoaded', function() {
    initializeSearch();
    initializeCart();
    initializeQuantitySelectors();
    initializeProductThumbnails();
});

// Search functionality with AJAX suggestions
function initializeSearch() {
    const searchInput = document.getElementById('searchInput');
    const suggestionsContainer = document.getElementById('searchSuggestions');
    
    if (!searchInput || !suggestionsContainer) return;
    
    let debounceTimer;
    
    searchInput.addEventListener('input', function() {
        clearTimeout(debounceTimer);
        const query = this.value.trim();
        
        if (query.length < 2) {
            suggestionsContainer.classList.remove('show');
            return;
        }
        
        debounceTimer = setTimeout(() => {
            fetchSuggestions(query);
        }, 300);
    });
    
    // Close suggestions when clicking outside
    document.addEventListener('click', function(event) {
        if (!searchInput.contains(event.target) && !suggestionsContainer.contains(event.target)) {
            suggestionsContainer.classList.remove('show');
        }
    });
}

function fetchSuggestions(query) {
    const suggestionsContainer = document.getElementById('searchSuggestions');
    
    fetch(`/search/suggestions/?q=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
            if (data.suggestions && data.suggestions.length > 0) {
                renderSuggestions(data.suggestions);
                suggestionsContainer.classList.add('show');
            } else {
                suggestionsContainer.classList.remove('show');
            }
        })
        .catch(error => console.error('Error fetching suggestions:', error));
}

function renderSuggestions(suggestions) {
    const container = document.getElementById('searchSuggestions');
    let html = '';
    
    suggestions.forEach(item => {
        html += `
            <a href="/products/${item.slug}/" class="suggestion-item">
                <img src="${item.image || '/static/images/placeholder.jpg'}" alt="${item.name}">
                <div class="suggestion-info">
                    <div class="suggestion-name">${item.name}</div>
                    <div class="suggestion-price">₹${item.price}</div>
                    <div class="suggestion-category">${item.category}</div>
                </div>
            </a>
        `;
    });
    
    container.innerHTML = html;
}

// Cart functionality
function initializeCart() {
    // Add to cart buttons
    document.querySelectorAll('.add-to-cart-btn').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            const quantity = document.getElementById('quantity')?.value || 1;
            addToCart(productId, quantity, this);
        });
    });
}

function addToCart(productId, quantity, button) {
    // Show loading state
    const originalText = button.innerHTML;
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Adding...';
    button.disabled = true;
    
    // Get CSRF token - multiple methods
    function getCsrfToken() {
        // Method 1: From cookie
        const cookies = document.cookie.split(';');
        for (let cookie of cookies) {
            const [name, value] = cookie.trim().split('=');
            if (name === 'csrftoken') return value;
        }
        
        // Method 2: From meta tag
        const meta = document.querySelector('meta[name="csrf-token"]');
        if (meta) return meta.content;
        
        // Method 3: From input field
        const input = document.querySelector('[name=csrfmiddlewaretoken]');
        if (input) return input.value;
        
        return '';
    }

    const formData = new URLSearchParams();
    formData.append('product_id', productId);
    formData.append('quantity', quantity);

    fetch('/cart/add/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCsrfToken(),
            'X-Requested-With': 'XMLHttpRequest',
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: formData.toString(),
        credentials: 'same-origin'  // Important: include cookies
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return response.json();
    })
    .then(data => {
        if (data.success) {
            // Success - update cart count
            showMessage(data.message, 'success');
            updateCartCount(data.cart_total);
            
            // Visual feedback
            button.innerHTML = '<i class="fas fa-check"></i> Added!';
            setTimeout(() => {
                button.innerHTML = originalText;
                button.disabled = false;
            }, 2000);
        } else {
            throw new Error(data.message || 'Failed to add to cart');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        button.innerHTML = originalText;
        button.disabled = false;
        showMessage('Failed to add to cart. Please try again.', 'danger');
    });
}

function updateCartCount(count) {
    const cartBadge = document.querySelector('.cart-icon .badge');
    if (cartBadge) {
        cartBadge.textContent = count;
        cartBadge.style.display = count > 0 ? 'inline' : 'none';
    }
}

// Quantity selectors
function initializeQuantitySelectors() {
    document.querySelectorAll('.quantity-selector').forEach(selector => {
        const input = selector.querySelector('input');
        const decreaseBtn = selector.querySelector('.decrease-qty');
        const increaseBtn = selector.querySelector('.increase-qty');
        
        if (decreaseBtn) {
            decreaseBtn.addEventListener('click', () => {
                let value = parseInt(input.value) - 1;
                if (value >= 1) {
                    input.value = value;
                    updateCartItem(input.dataset.itemId, value);
                }
            });
        }
        
        if (increaseBtn) {
            increaseBtn.addEventListener('click', () => {
                let value = parseInt(input.value) + 1;
                if (value <= parseInt(input.max || 10)) {
                    input.value = value;
                    updateCartItem(input.dataset.itemId, value);
                }
            });
        }
        
        if (input) {
            input.addEventListener('change', function() {
                let value = parseInt(this.value);
                if (value < 1) value = 1;
                if (value > parseInt(this.max || 10)) value = parseInt(this.max || 10);
                this.value = value;
                updateCartItem(this.dataset.itemId, value);
            });
        }
    });
}

function updateCartItem(itemId, quantity) {
    showSpinner();
    
    const formData = new FormData();
    formData.append('item_id', itemId);
    formData.append('quantity', quantity);
    
    fetch('/cart/update/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCsrfToken(),
            'X-Requested-With': 'XMLHttpRequest'
        },
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        hideSpinner();
        
        if (data.success) {
            updateCartCount(data.cart_total);
            
            // Update prices
            if (data.item_total !== undefined) {
                const itemTotal = document.getElementById(`item-total-${itemId}`);
                if (itemTotal) {
                    itemTotal.textContent = `₹${data.item_total}`;
                }
            }
            
            const cartTotal = document.getElementById('cart-total');
            if (cartTotal && data.cart_total_price) {
                cartTotal.textContent = `₹${data.cart_total_price}`;
            }
            
            // Remove item row if quantity is 0
            if (quantity <= 0) {
                const itemRow = document.getElementById(`cart-item-${itemId}`);
                if (itemRow) {
                    itemRow.remove();
                }
                
                // Check if cart is empty
                if (document.querySelectorAll('.cart-item').length === 0) {
                    location.reload();
                }
            }
            
            showMessage(data.message, 'success');
        } else {
            showMessage(data.message, 'danger');
        }
    })
    .catch(error => {
        hideSpinner();
        showMessage('Error updating cart. Please try again.', 'danger');
        console.error('Error:', error);
    });
}

// Product thumbnails
function initializeProductThumbnails() {
    const mainImage = document.getElementById('mainProductImage');
    const thumbnails = document.querySelectorAll('.product-thumbnail');
    
    if (!mainImage || thumbnails.length === 0) return;
    
    thumbnails.forEach(thumb => {
        thumb.addEventListener('click', function() {
            // Update main image
            mainImage.src = this.src;
            
            // Update active state
            thumbnails.forEach(t => t.classList.remove('active'));
            this.classList.add('active');
        });
    });
}

// Utility functions
function getCsrfToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
}

function showSpinner() {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) {
        spinner.classList.add('show');
    }
}

function hideSpinner() {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) {
        spinner.classList.remove('show');
    }
}

function showMessage(message, type) {
    // Create alert element
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.role = 'alert';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    // Insert at top of content
    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        
        // Auto dismiss after 5 seconds
        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }
}

// Lazy loading images
document.addEventListener('DOMContentLoaded', function() {
    const images = document.querySelectorAll('img[data-src]');
    
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.removeAttribute('data-src');
                observer.unobserve(img);
            }
        });
    });
    
    images.forEach(img => imageObserver.observe(img));
});