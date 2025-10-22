// Global Variables
let authToken = '';
let currentUser = null;
let cart = [];
let categories = [];
let products = [];

// API Base URL
const API_BASE = '/api';

// Utility Functions
function showLoading() {
    document.getElementById('loading').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loading').style.display = 'none';
}

function showMessage(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    const container = document.querySelector('.container-fluid');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        setTimeout(() => alertDiv.remove(), 5000);
    }
}

// Authentication
async function login(identifier, password) {
    try {
        const response = await fetch(`${API_BASE}/auth/users/login/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                identifier,
                password
            })
        });

        const data = await response.json();

        if (response.ok) {
            authToken = data.access;
            currentUser = data.user;
            localStorage.setItem('authToken', authToken);
            localStorage.setItem('currentUser', JSON.stringify(currentUser));

            showDashboard();
            return true;
        } else {
            showMessage(data.error || 'نام کاربری یا رمز عبور اشتباه است', 'danger');
            return false;
        }
    } catch (error) {
        showMessage('خطا در ارتباط با سرور', 'danger');
        return false;
    }
}

function logout() {
    authToken = '';
    currentUser = null;
    localStorage.removeItem('authToken');
    localStorage.removeItem('currentUser');
    showLogin();
}

function showLogin() {
    document.getElementById('loginPage').style.display = 'flex';
    document.getElementById('dashboardPage').style.display = 'none';
}

function showDashboard() {
    document.getElementById('loginPage').style.display = 'none';
    document.getElementById('dashboardPage').style.display = 'block';

    // Update user info
    document.getElementById('userInfo').textContent =
        `${currentUser.first_name} ${currentUser.last_name} (${currentUser.role})`;

    // Load initial data
    loadCategories();
    loadProducts();

    // Show POS section by default
    showSection('pos');
}

// Navigation
function showSection(sectionName) {
    // Hide all sections
    document.querySelectorAll('.dashboard-section').forEach(section => {
        section.classList.remove('active');
    });

    // Remove active class from all nav links
    document.querySelectorAll('.sidebar .nav-link').forEach(link => {
        link.classList.remove('active');
    });

    // Show selected section
    document.getElementById(`${sectionName}Section`).classList.add('active');

    // Add active class to clicked nav link
    event.target.classList.add('active');

    // Load section-specific data
    switch (sectionName) {
        case 'pos':
            loadProducts();
            break;
        case 'orders':
            loadOrders();
            break;
        case 'menu':
            loadMenuManagement();
            break;
        case 'stock':
            loadStockManagement();
            break;
        case 'reports':
            loadReports();
            break;
        case 'customers':
            loadCustomers();
            break;
        case 'settings':
            loadSettings();
            break;
    }
}

// Menu Management
async function loadCategories() {
    try {
        const response = await fetch(`${API_BASE}/menu/categories/`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });

        if (response.ok) {
            categories = await response.json();
            renderCategoryTabs();
        }
    } catch (error) {
        console.error('Error loading categories:', error);
    }
}

function renderCategoryTabs() {
    const tabsContainer = document.getElementById('categoryTabs');
    tabsContainer.innerHTML = `
        <li class="nav-item">
            <a class="nav-link active" href="#" onclick="filterProducts('all')">همه</a>
        </li>
    `;

    categories.results ? .forEach(category => {
        tabsContainer.innerHTML += `
            <li class="nav-item">
                <a class="nav-link" href="#" onclick="filterProducts(${category.id})">${category.name}</a>
            </li>
        `;
    });
}

async function loadProducts() {
    try {
        showLoading();
        const response = await fetch(`${API_BASE}/menu/products/`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });

        if (response.ok) {
            const data = await response.json();
            products = data.results || data;
            renderProducts();
        }
    } catch (error) {
        console.error('Error loading products:', error);
        showMessage('خطا در بارگذاری محصولات', 'danger');
    } finally {
        hideLoading();
    }
}

function renderProducts(filteredProducts = null) {
    const productsGrid = document.getElementById('productsGrid');
    const productsToRender = filteredProducts || products;

    productsGrid.innerHTML = '';

    productsToRender.forEach(product => {
        const stockClass = product.stock_quantity > 10 ? 'stock-high' :
            product.stock_quantity > 0 ? 'stock-low' : 'stock-out';

        const stockText = product.stock_quantity > 10 ? 'موجود' :
            product.stock_quantity > 0 ? `کم (${product.stock_quantity})` : 'ناموجود';

        const productCard = document.createElement('div');
        productCard.className = 'col-md-3 mb-3';
        productCard.innerHTML = `
            <div class="card product-card h-100" onclick="addToCart(${product.id})">
                <div class="stock-badge ${stockClass}">${stockText}</div>
                ${product.image ? 
                    `<img src="${product.image}" class="card-img-top product-image" alt="${product.name}">` :
                    `<div class="product-image d-flex align-items-center justify-content-center bg-light">
                        <i class="fas fa-coffee fa-3x text-muted"></i>
                    </div>`
                }
                <div class="card-body">
                    <h6 class="card-title">${product.name}</h6>
                    <p class="card-text text-muted small">${product.description || ''}</p>
                    <h5 class="text-primary">${product.price.toLocaleString()} تومان</h5>
                    ${product.preparation_time ? 
                        `<small class="text-muted"><i class="fas fa-clock ms-1"></i>${product.preparation_time} دقیقه</small>` : ''
                    }
                </div>
            </div>
        `;

        productsGrid.appendChild(productCard);
    });
}

function filterProducts(categoryId) {
    if (categoryId === 'all') {
        renderProducts();
    } else {
        const filtered = products.filter(p => p.category === categoryId);
        renderProducts(filtered);
    }

    // Update active tab
    document.querySelectorAll('#categoryTabs .nav-link').forEach(link => {
        link.classList.remove('active');
    });
    event.target.classList.add('active');
}

// Cart Management
function addToCart(productId) {
    const product = products.find(p => p.id === productId);
    if (!product || product.stock_quantity <= 0) {
        showMessage('این محصول موجود نیست', 'warning');
        return;
    }

    const existingItem = cart.find(item => item.id === productId);
    if (existingItem) {
        if (existingItem.quantity < product.stock_quantity) {
            existingItem.quantity++;
        } else {
            showMessage('موجودی کافی نیست', 'warning');
            return;
        }
    } else {
        cart.push({
            id: product.id,
            name: product.name,
            price: product.price,
            quantity: 1
        });
    }

    updateCart();
}

function updateCart() {
    const cartItems = document.getElementById('cartItems');
    const totalPrice = document.getElementById('totalPrice');

    if (cart.length === 0) {
        cartItems.innerHTML = '<p class="text-muted">سبد خرید خالی است</p>';
        totalPrice.textContent = '0 تومان';
        return;
    }

    let html = '';
    let total = 0;

    cart.forEach(item => {
        const itemTotal = item.price * item.quantity;
        total += itemTotal;

        html += `
            <div class="cart-item">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <strong>${item.name}</strong>
                        <br>
                        <small class="text-muted">${item.price.toLocaleString()} تومان × ${item.quantity}</small>
                    </div>
                    <div class="d-flex align-items-center">
                        <button class="btn btn-sm btn-outline-secondary me-1" onclick="updateQuantity(${item.id}, -1)">-</button>
                        <span class="mx-2">${item.quantity}</span>
                        <button class="btn btn-sm btn-outline-secondary me-2" onclick="updateQuantity(${item.id}, 1)">+</button>
                        <button class="btn btn-sm btn-outline-danger" onclick="removeFromCart(${item.id})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
                <div class="text-end">
                    <strong>${itemTotal.toLocaleString()} تومان</strong>
                </div>
            </div>
        `;
    });

    cartItems.innerHTML = html;
    totalPrice.textContent = `${total.toLocaleString()} تومان`;
}

function updateQuantity(productId, change) {
    const item = cart.find(item => item.id === productId);
    const product = products.find(p => p.id === productId);

    if (item) {
        const newQuantity = item.quantity + change;
        if (newQuantity > 0 && newQuantity <= product.stock_quantity) {
            item.quantity = newQuantity;
            updateCart();
        } else if (newQuantity > product.stock_quantity) {
            showMessage('موجودی کافی نیست', 'warning');
        }
    }
}

function removeFromCart(productId) {
    cart = cart.filter(item => item.id !== productId);
    updateCart();
}

function clearCart() {
    cart = [];
    updateCart();
}

// Order Management
async function createOrder() {
    if (cart.length === 0) {
        showMessage('سبد خرید خالی است', 'warning');
        return;
    }

    const tableNumber = document.getElementById('tableNumber').value;
    const notes = document.getElementById('orderNotes').value;

    try {
        showLoading();

        const response = await fetch(`${API_BASE}/orders/orders/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({
                order_type: 'dine_in',
                table_number: tableNumber || null,
                notes: notes
            })
        });

        const order = await response.json();

        if (response.ok) {
            showMessage(`سفارش با موفقیت ثبت شد. شماره سفارش: ${order.order_number}`, 'success');
            clearCart();
            document.getElementById('tableNumber').value = '';
            document.getElementById('orderNotes').value = '';

            // Load orders to refresh the list
            if (document.getElementById('ordersSection').classList.contains('active')) {
                loadOrders();
            }
        } else {
            showMessage('خطا در ثبت سفارش', 'danger');
        }
    } catch (error) {
        showMessage('خطا در ارتباط با سرور', 'danger');
    } finally {
        hideLoading();
    }
}

async function loadOrders() {
    try {
        showLoading();
        const response = await fetch(`${API_BASE}/orders/orders/`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });

        if (response.ok) {
            const orders = await response.json();
            renderOrders(orders.results || orders);
        }
    } catch (error) {
        console.error('Error loading orders:', error);
        showMessage('خطا در بارگذاری سفارشات', 'danger');
    } finally {
        hideLoading();
    }
}

function renderOrders(orders) {
    const ordersList = document.getElementById('ordersList');

    if (orders.length === 0) {
        ordersList.innerHTML = '<p class="text-muted">هیچ سفارشی یافت نشد</p>';
        return;
    }

    let html = '';
    orders.forEach(order => {
        const statusClass = order.status === 'pending' ? 'pending' :
            order.status === 'preparing' ? 'preparing' :
            order.status === 'ready' ? 'ready' : '';

        html += `
            <div class="card order-card ${statusClass}">
                <div class="card-body">
                    <div class="row">
                        <div class="col-md-8">
                            <h6>سفارش ${order.order_number}</h6>
                            <p class="mb-1">
                                <strong>مشتری:</strong> ${order.customer_name || 'مهمان'}
                            </p>
                            <p class="mb-1">
                                <strong>میز:</strong> ${order.table_number || 'بیرون بر'}
                            </p>
                            <p class="mb-1">
                                <strong>وضعیت:</strong> 
                                <span class="badge bg-${getStatusColor(order.status)}">
                                    ${getStatusText(order.status)}
                                </span>
                            </p>
                            ${order.notes ? `<p class="mb-1"><strong>یادداشت:</strong> ${order.notes}</p>` : ''}
                        </div>
                        <div class="col-md-4 text-end">
                            <h5>${order.total_amount.toLocaleString()} تومان</h5>
                            <small class="text-muted">${new Date(order.created_at).toLocaleString('fa-IR')}</small>
                            <div class="mt-2">
                                ${getOrderActions(order)}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    });

    ordersList.innerHTML = html;
}

function getStatusColor(status) {
    const colors = {
        'pending': 'warning',
        'confirmed': 'info',
        'preparing': 'secondary',
        'ready': 'success',
        'delivered': 'primary',
        'cancelled': 'danger'
    };
    return colors[status] || 'secondary';
}

function getStatusText(status) {
    const texts = {
        'pending': 'در انتظار',
        'confirmed': 'تأیید شده',
        'preparing': 'در حال آماده‌سازی',
        'ready': 'آماده',
        'delivered': 'تحویل داده شده',
        'cancelled': 'لغو شده'
    };
    return texts[status] || status;
}

function getOrderActions(order) {
    let actions = '';

    if (currentUser.role === 'kitchen_staff' && order.status === 'confirmed') {
        actions += `
            <button class="btn btn-sm btn-primary" onclick="updateOrderStatus(${order.id}, 'preparing')">
                شروع آماده‌سازی
            </button>
        `;
    }

    if (currentUser.role === 'kitchen_staff' && order.status === 'preparing') {
        actions += `
            <button class="btn btn-sm btn-success" onclick="updateOrderStatus(${order.id}, 'ready')">
                آماده شد
            </button>
        `;
    }

    if (currentUser.role === 'cashier' && order.status === 'ready') {
        actions += `
            <button class="btn btn-sm btn-primary" onclick="updateOrderStatus(${order.id}, 'delivered')">
                تحویل به مشتری
            </button>
        `;
    }

    if (currentUser.role === 'branch_manager') {
        actions += `
            <button class="btn btn-sm btn-warning" onclick="updateOrderStatus(${order.id}, 'cancelled')">
                لغو سفارش
            </button>
        `;
    }

    return actions;
}

async function updateOrderStatus(orderId, newStatus) {
    try {
        showLoading();

        const response = await fetch(`${API_BASE}/orders/orders/${orderId}/`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({
                status: newStatus
            })
        });

        if (response.ok) {
            showMessage('وضعیت سفارش با موفقیت آپدیت شد', 'success');
            loadOrders();
        } else {
            showMessage('خطا در آپدیت وضعیت سفارش', 'danger');
        }
    } catch (error) {
        showMessage('خطا در ارتباط با سرور', 'danger');
    } finally {
        hideLoading();
    }
}

// Placeholder functions for other sections
function loadMenuManagement() {
    document.getElementById('menuManagement').innerHTML = `
        <div class="text-center">
            <i class="fas fa-utensils fa-3x text-muted mb-3"></i>
            <h4>مدیریت منو</h4>
            <p class="text-muted">این بخش در حال توسعه است</p>
        </div>
    `;
}

function loadStockManagement() {
    document.getElementById('stockManagement').innerHTML = `
        <div class="text-center">
            <i class="fas fa-boxes fa-3x text-muted mb-3"></i>
            <h4>مدیریت انبار</h4>
            <p class="text-muted">این بخش در حال توسعه است</p>
        </div>
    `;
}

function loadReports() {
    document.getElementById('reportsContent').innerHTML = `
        <div class="text-center">
            <i class="fas fa-chart-bar fa-3x text-muted mb-3"></i>
            <h4>گزارشات</h4>
            <p class="text-muted">این بخش در حال توسعه است</p>
        </div>
    `;
}

function loadCustomers() {
    document.getElementById('customersContent').innerHTML = `
        <div class="text-center">
            <i class="fas fa-users fa-3x text-muted mb-3"></i>
            <h4>مدیریت مشتریان</h4>
            <p class="text-muted">این بخش در حال توسعه است</p>
        </div>
    `;
}

function loadSettings() {
    document.getElementById('settingsContent').innerHTML = `
        <div class="text-center">
            <i class="fas fa-cog fa-3x text-muted mb-3"></i>
            <h4>تنظیمات</h4>
            <p class="text-muted">این بخش در حال توسعه است</p>
        </div>
    `;
}

function showNotifications() {
    showMessage('نوتیفیکیشن‌ها در حال توسعه است', 'info');
}

// Event Listeners
document.addEventListener('DOMContentLoaded', function() {
    // Check if user is already logged in
    const savedToken = localStorage.getItem('authToken');
    const savedUser = localStorage.getItem('currentUser');

    if (savedToken && savedUser) {
        authToken = savedToken;
        currentUser = JSON.parse(savedUser);
        showDashboard();
    }

    // Login form
    document.getElementById('loginForm').addEventListener('submit', function(e) {
        e.preventDefault();
        const identifier = document.getElementById('identifier').value;
        const password = document.getElementById('password').value;

        login(identifier, password);
    });
});