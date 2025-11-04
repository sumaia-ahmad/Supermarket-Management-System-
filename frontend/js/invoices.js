const API_URL = 'http://127.0.0.1:8000/api';
let products = [];
let users = [];
let itemCounter = 0;

// Load invoices on page load
window.addEventListener('load', () => {
    loadInvoices();
    loadProducts();
    loadUsers();
});

// Load all invoices
async function loadInvoices() {
    try {
        const response = await fetch(`${API_URL}/invoices`);
        const data = await response.json();

        if (data.success) {
            displayInvoices(data.data);
        } else {
            showAlert('Failed to load invoices', 'error');
        }
    } catch (error) {
        showAlert('Server connection error', 'error');
        console.error(error);
    }
}

// Display invoices in table
function displayInvoices(invoices) {
    const tbody = document.getElementById('invoicesBody');
    const loading = document.getElementById('loading');
    const table = document.getElementById('invoicesTable');

    loading.style.display = 'none';
    table.style.display = 'table';

    if (invoices.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" style="text-align: center;">No invoices found</td></tr>';
        return;
    }

    tbody.innerHTML = invoices.map(inv => `
        <tr>
            <td>${inv.invoice_number}</td>
            <td>${new Date(inv.created_at).toLocaleString('en-US')}</td>
            <td style="color: #667eea; font-weight: bold;">$${parseFloat(inv.total).toFixed(2)}</td>
            <td>${inv.cashier_name || 'N/A'}</td>
            <td class="actions">
                <button class="btn btn-primary" onclick="viewInvoice(${inv.id})">View</button>
                <button class="btn btn-danger" onclick="deleteInvoice(${inv.id})">Delete</button>
            </td>
        </tr>
    `).join('');
}

// Load products for dropdown
async function loadProducts() {
    try {
        const response = await fetch(`${API_URL}/products`);
        const data = await response.json();

        if (data.success) {
            products = data.data;
        }
    } catch (error) {
        console.error('Failed to load products:', error);
    }
}

// Load users for cashier dropdown
async function loadUsers() {
    try {
        const response = await fetch(`${API_URL}/users`);
        const data = await response.json();

        if (data.success) {
            users = data.data;
            populateCashierDropdown();
        }
    } catch (error) {
        console.error('Failed to load users:', error);
    }
}

// Populate cashier dropdown
function populateCashierDropdown() {
    const select = document.getElementById('cashierSelect');
    if (select && users.length > 0) {
        // Keep the default "Select Cashier" option
        select.innerHTML = '<option value="">-- Select Cashier --</option>';

        users.forEach(user => {
            const option = document.createElement('option');
            option.value = user.id;
            option.textContent = user.full_name;
            select.appendChild(option);
        });
    }
}

// Open add modal
function openAddModal() {
    document.getElementById('invoiceForm').reset();
    document.getElementById('itemsContainer').innerHTML = '';
    itemCounter = 0;
    populateCashierDropdown(); // Refresh cashier dropdown
    addItem(); // Add first item by default
    updateSummary();
    document.getElementById('invoiceModal').style.display = 'block';
}

// Close modal
function closeModal() {
    document.getElementById('invoiceModal').style.display = 'none';
}

// Close view modal
function closeViewModal() {
    document.getElementById('viewModal').style.display = 'none';
}

// Add item row
function addItem() {
    itemCounter++;
    const container = document.getElementById('itemsContainer');

    const itemDiv = document.createElement('div');
    itemDiv.className = 'item-row';
    itemDiv.id = `item-${itemCounter}`;
    itemDiv.style.cssText = 'display: grid; grid-template-columns: 2fr 1fr auto; gap: 10px; margin-bottom: 10px; padding: 15px; background: #f7fafc; border-radius: 8px;';

    itemDiv.innerHTML = `
        <div class="form-group" style="margin: 0;">
            <label>Product</label>
            <select class="item-product" onchange="updateSummary()" required>
                <option value="">-- Select Product --</option>
                ${products.map(p => `<option value="${p.id}" data-price="${p.price}">${p.name} - $${parseFloat(p.price).toFixed(2)}</option>`).join('')}
            </select>
        </div>
        <div class="form-group" style="margin: 0;">
            <label>Quantity</label>
            <input type="number" class="item-quantity" min="1" value="1" onchange="updateSummary()" required>
        </div>
        <div style="display: flex; align-items: flex-end;">
            <button type="button" class="btn btn-danger" onclick="removeItem(${itemCounter})" style="padding: 10px 15px;">Remove</button>
        </div>
    `;

    container.appendChild(itemDiv);
}

// Remove item row
function removeItem(id) {
    const item = document.getElementById(`item-${id}`);
    if (item) {
        item.remove();
        updateSummary();
    }
}

// Update invoice summary
function updateSummary() {
    const items = document.querySelectorAll('.item-row');
    let subtotal = 0;

    items.forEach(item => {
        const select = item.querySelector('.item-product');
        const quantity = item.querySelector('.item-quantity').value;

        if (select.value) {
            const price = parseFloat(select.options[select.selectedIndex].dataset.price);
            subtotal += price * parseInt(quantity);
        }
    });

    const tax = subtotal * 0.16; // 16% tax
    const discountPercent = parseFloat(document.getElementById('invoiceDiscount').value) || 0;
    const discount = subtotal * (discountPercent / 100);
    const total = subtotal + tax - discount;

    document.getElementById('subtotalAmount').textContent = subtotal.toFixed(2);
    document.getElementById('taxAmount').textContent = tax.toFixed(2);
    document.getElementById('discountAmount').textContent = discount.toFixed(2);
    document.getElementById('totalAmount').textContent = total.toFixed(2);
}

// Save invoice
async function saveInvoice(event) {
    event.preventDefault();

    const items = document.querySelectorAll('.item-row');
    const invoiceItems = [];

    items.forEach(item => {
        const productId = item.querySelector('.item-product').value;
        const quantity = item.querySelector('.item-quantity').value;

        if (productId && quantity) {
            invoiceItems.push({
                product_id: parseInt(productId),
                quantity: parseInt(quantity)
            });
        }
    });

    if (invoiceItems.length === 0) {
        showAlert('Please add at least one item', 'error');
        return;
    }

    const discount = parseFloat(document.getElementById('invoiceDiscount').value) || 0;
    const cashierId = document.getElementById('cashierSelect').value;

    if (!cashierId) {
        showAlert('Please select a cashier', 'error');
        return;
    }

    const invoiceData = {
        items: invoiceItems,
        discount: discount,
        created_by: parseInt(cashierId)
    };

    try {
        const response = await fetch(`${API_URL}/invoices`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(invoiceData)
        });

        const data = await response.json();

        if (data.success) {
            showAlert(`Invoice ${data.invoice_number} created successfully!`, 'success');
            closeModal();
            loadInvoices();
        } else {
            showAlert(data.message || 'An error occurred', 'error');
        }
    } catch (error) {
        showAlert('Server connection error', 'error');
        console.error(error);
    }
}

// View invoice details
async function viewInvoice(id) {
    try {
        const response = await fetch(`${API_URL}/invoices/${id}`);
        const data = await response.json();

        if (data.success) {
            const invoice = data.data;

            let itemsHTML = '<table style="width: 100%; border-collapse: collapse; margin-top: 20px;">';
            itemsHTML += '<thead><tr style="background: #667eea; color: white;"><th style="padding: 10px;">Product</th><th>Quantity</th><th>Price</th><th>Total</th></tr></thead><tbody>';

            invoice.items.forEach(item => {
                const itemTotal = item.quantity * parseFloat(item.unit_price);
                itemsHTML += `
                    <tr style="border-bottom: 1px solid #e2e8f0;">
                        <td style="padding: 10px;">${item.product_name}</td>
                        <td style="padding: 10px;">${item.quantity}</td>
                        <td style="padding: 10px;">$${parseFloat(item.unit_price).toFixed(2)}</td>
                        <td style="padding: 10px;">$${itemTotal.toFixed(2)}</td>
                    </tr>
                `;
            });

            itemsHTML += '</tbody></table>';

            const detailsHTML = `
                <div style="padding: 20px;">
                    <p><strong>Invoice Number:</strong> ${invoice.invoice_number}</p>
                    <p><strong>Date:</strong> ${new Date(invoice.created_at).toLocaleString('en-US')}</p>
                    <p><strong>Cashier:</strong> ${invoice.cashier_name || 'N/A'}</p>

                    <h3 style="margin-top: 20px; color: #667eea;">Items</h3>
                    ${itemsHTML}

                    <div style="margin-top: 20px; padding: 20px; background: #f7fafc; border-radius: 8px;">
                        <p><strong>Subtotal:</strong> $${parseFloat(invoice.subtotal).toFixed(2)}</p>
                        <p><strong>Tax:</strong> $${parseFloat(invoice.tax).toFixed(2)}</p>
                        <p><strong>Discount:</strong> $${parseFloat(invoice.discount).toFixed(2)}</p>
                        <p style="font-size: 1.3rem; color: #667eea;"><strong>Total:</strong> $${parseFloat(invoice.total).toFixed(2)}</p>
                    </div>
                </div>
            `;

            document.getElementById('invoiceDetails').innerHTML = detailsHTML;
            document.getElementById('viewModal').style.display = 'block';
        }
    } catch (error) {
        showAlert('Failed to load invoice details', 'error');
        console.error(error);
    }
}

// Delete invoice
async function deleteInvoice(id) {
    if (!confirm('Are you sure you want to delete this invoice? This will restore product quantities.')) {
        return;
    }

    try {
        const response = await fetch(`${API_URL}/invoices/${id}`, {
            method: 'DELETE'
        });

        const data = await response.json();

        if (data.success) {
            showAlert('Invoice deleted successfully', 'success');
            loadInvoices();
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

// Close modals when clicking outside
window.onclick = function(event) {
    const invoiceModal = document.getElementById('invoiceModal');
    const viewModal = document.getElementById('viewModal');

    if (event.target === invoiceModal) {
        closeModal();
    }
    if (event.target === viewModal) {
        closeViewModal();
    }
}

// Update summary when discount changes
document.addEventListener('DOMContentLoaded', function() {
    const discountInput = document.getElementById('invoiceDiscount');
    if (discountInput) {
        discountInput.addEventListener('input', updateSummary);
    }
});
