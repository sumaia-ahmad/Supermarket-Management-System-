const API_URL = 'http://127.0.0.1:8000/api';
let editingId = null;

// Load categories on page load
window.addEventListener('load', loadCategories);

// Load all categories
async function loadCategories() {
    try {
        const response = await fetch(`${API_URL}/categories`);
        const data = await response.json();

        if (data.success) {
            displayCategories(data.data);
        } else {
            showAlert('Failed to load categories', 'error');
        }
    } catch (error) {
        showAlert('Server connection error', 'error');
        console.error(error);
    }
}

// Display categories in table
function displayCategories(categories) {
    const tbody = document.getElementById('categoriesBody');
    const loading = document.getElementById('loading');
    const table = document.getElementById('categoriesTable');

    loading.style.display = 'none';
    table.style.display = 'table';

    if (categories.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" style="text-align: center;">No categories found</td></tr>';
        return;
    }

    tbody.innerHTML = categories.map(cat => `
        <tr>
            <td>${cat.id}</td>
            <td>${cat.name}</td>
            <td>${cat.description || '-'}</td>
            <td>${new Date(cat.created_at).toLocaleString('en-US')}</td>
            <td class="actions">
                <button class="btn btn-warning" onclick="editCategory(${cat.id})">Edit</button>
                <button class="btn btn-danger" onclick="deleteCategory(${cat.id})">Delete</button>
            </td>
        </tr>
    `).join('');
}

// Open add modal
function openAddModal() {
    editingId = null;
    document.getElementById('modalTitle').textContent = 'Add New Category';
    document.getElementById('categoryForm').reset();
    document.getElementById('categoryModal').style.display = 'block';
}

// Close modal
function closeModal() {
    document.getElementById('categoryModal').style.display = 'none';
}

// Save category (add or update)
async function saveCategory(event) {
    event.preventDefault();

    const name = document.getElementById('categoryName').value;
    const description = document.getElementById('categoryDescription').value;

    const categoryData = { name, description };

    try {
        let response;

        if (editingId) {
            // Update
            response = await fetch(`${API_URL}/categories/${editingId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(categoryData)
            });
        } else {
            // Create
            response = await fetch(`${API_URL}/categories`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(categoryData)
            });
        }

        const data = await response.json();

        if (data.success) {
            showAlert(editingId ? 'Updated successfully' : 'Added successfully', 'success');
            closeModal();
            loadCategories();
        } else {
            showAlert(data.message || 'An error occurred', 'error');
        }
    } catch (error) {
        showAlert('Server connection error', 'error');
        console.error(error);
    }
}

// Edit category
async function editCategory(id) {
    try {
        const response = await fetch(`${API_URL}/categories/${id}`);
        const data = await response.json();

        if (data.success) {
            const category = data.data;
            editingId = id;
            document.getElementById('modalTitle').textContent = 'Edit Category';
            document.getElementById('categoryName').value = category.name;
            document.getElementById('categoryDescription').value = category.description || '';
            document.getElementById('categoryModal').style.display = 'block';
        }
    } catch (error) {
        showAlert('Failed to load category data', 'error');
        console.error(error);
    }
}

// Delete category
async function deleteCategory(id) {
    if (!confirm('Are you sure you want to delete this category?')) {
        return;
    }

    try {
        const response = await fetch(`${API_URL}/categories/${id}`, {
            method: 'DELETE'
        });

        const data = await response.json();

        if (data.success) {
            showAlert('Deleted successfully', 'success');
            loadCategories();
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
    const modal = document.getElementById('categoryModal');
    if (event.target === modal) {
        closeModal();
    }
}
