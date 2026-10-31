let editingId = null;

// Load products and categories on page load
window.addEventListener('load', () => {
    loadProducts();
    loadCategoriesForDropdown();
});

// Load all products
async function loadProducts() {
    try {
        const response = await api(`/products`);
        const data = await response.json();

        if (data.success) {
            displayProducts(data.data);
        } else {
            showAlert('Failed to load products', 'error');
        }
    } catch (error) {
        showAlert('Server connection error', 'error');
        console.error(error);
    }
}

// Display products in table
function displayProducts(products) {
    const tbody = document.getElementById('productsBody');
    const loading = document.getElementById('loading');
    const table = document.getElementById('productsTable');

    loading.style.display = 'none';
    table.style.display = 'table';

    if (products.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" style="text-align: center;">No products found</td></tr>';
        return;
    }

    const lowStock = products.filter(prod => prod.is_low_stock);
    const banner = document.getElementById('lowStockBanner');
    banner.style.display = lowStock.length ? 'block' : 'none';
    banner.textContent = `⚠ Running low: ${lowStock.map(prod => prod.name).join(', ')}`;

    tbody.innerHTML = products.map(prod => `
        <tr class="${prod.is_low_stock ? 'low-stock' : ''}">
            <td>${prod.id}</td>
            <td>${escapeHtml(prod.name)}</td>
            <td>${escapeHtml(prod.barcode || '-')}</td>
            <td>$${parseFloat(prod.price).toFixed(2)}</td>
            <td>${prod.quantity}${prod.is_low_stock ? ` <span class="badge-low">min ${prod.min_stock}</span>` : ''}</td>
            <td>${escapeHtml(prod.category_name || '-')}</td>
            <td class="actions">
                <button class="btn btn-warning" onclick="editProduct(${prod.id})">Edit</button>
                <button class="btn btn-danger" onclick="deleteProduct(${prod.id})">Delete</button>
            </td>
        </tr>
    `).join('');
}

// Load categories for dropdown
async function loadCategoriesForDropdown() {
    try {
        const response = await api(`/categories`);
        const data = await response.json();

        if (data.success) {
            const select = document.getElementById('productCategory');
            select.innerHTML = '<option value="">-- Select Category --</option>' +
                data.data.map(cat => `<option value="${cat.id}">${escapeHtml(cat.name)}</option>`).join('');
        }
    } catch (error) {
        console.error('Failed to load categories:', error);
    }
}

// Open add modal
function openAddModal() {
    editingId = null;
    document.getElementById('modalTitle').textContent = 'Add New Product';
    document.getElementById('productForm').reset();
    document.getElementById('productModal').style.display = 'block';
}

// Close modal
function closeModal() {
    document.getElementById('productModal').style.display = 'none';
}

// Save product (add or update)
async function saveProduct(event) {
    event.preventDefault();

    const name = document.getElementById('productName').value;
    const barcode = document.getElementById('productBarcode').value;
    const price = document.getElementById('productPrice').value;
    const cost_price = document.getElementById('productCostPrice').value;
    const quantity = document.getElementById('productQuantity').value;
    const min_stock = document.getElementById('productMinStock').value;
    const category_id = document.getElementById('productCategory').value;

    const productData = {
        name,
        barcode: barcode || null,
        price: parseFloat(price),
        cost_price: cost_price ? parseFloat(cost_price) : null,
        quantity: parseInt(quantity),
        min_stock: min_stock ? parseInt(min_stock) : 10,
        category_id: category_id ? parseInt(category_id) : null
    };

    try {
        let response;

        if (editingId) {
            // Update
            response = await api(`/products/${editingId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(productData)
            });
        } else {
            // Create
            response = await api(`/products`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(productData)
            });
        }

        const data = await response.json();

        if (data.success) {
            showAlert(editingId ? 'Updated successfully' : 'Added successfully', 'success');
            closeModal();
            loadProducts();
        } else {
            showAlert(data.message || 'An error occurred', 'error');
        }
    } catch (error) {
        showAlert('Server connection error', 'error');
        console.error(error);
    }
}

// Edit product
async function editProduct(id) {
    try {
        const response = await api(`/products/${id}`);
        const data = await response.json();

        if (data.success) {
            const product = data.data;
            editingId = id;
            document.getElementById('modalTitle').textContent = 'Edit Product';
            document.getElementById('productName').value = product.name;
            document.getElementById('productBarcode').value = product.barcode || '';
            document.getElementById('productPrice').value = product.price;
            document.getElementById('productCostPrice').value = product.cost_price || '';
            document.getElementById('productQuantity').value = product.quantity;
            document.getElementById('productMinStock').value = product.min_stock || 10;
            document.getElementById('productCategory').value = product.category_id || '';
            document.getElementById('productModal').style.display = 'block';
        }
    } catch (error) {
        showAlert('Failed to load product data', 'error');
        console.error(error);
    }
}

// Delete product
async function deleteProduct(id) {
    if (!confirm('Are you sure you want to delete this product?')) {
        return;
    }

    try {
        const response = await api(`/products/${id}`, {
            method: 'DELETE'
        });

        const data = await response.json();

        if (data.success) {
            showAlert('Deleted successfully', 'success');
            loadProducts();
        } else {
            showAlert(data.message || 'Delete failed', 'error');
        }
    } catch (error) {
        showAlert('Server connection error', 'error');
        console.error(error);
    }
}

// Show alert message
function showAlert(message, type) {
    const alertDiv = document.getElementById('alert');
    alertDiv.className = `alert alert-${type === 'success' ? 'success' : 'error'}`;
    alertDiv.textContent = message;
    alertDiv.style.display = 'block';

    setTimeout(() => {
        alertDiv.style.display = 'none';
    }, 3000);
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('productModal');
    if (event.target === modal) {
        closeModal();
    }
}
