// Shared by every page: API calls, the login check and the user bar.
const API_URL = '/api';

// fetch() for our API; sends the user to the login page when the session has ended.
async function api(path, options = {}) {
    const response = await fetch(`${API_URL}${path}`, options);
    if (response.status === 401 && !location.pathname.endsWith('login.html')) {
        location.href = 'login.html';
        throw new Error('Not logged in');
    }
    return response;
}

// Text from the database is shown with escapeHtml, so a product name can never inject HTML.
function escapeHtml(value) {
    return String(value ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
}

async function loadCurrentUser() {
    const response = await api('/auth/me');
    const data = await response.json();
    const nav = document.querySelector('.nav');
    if (nav) {
        const bar = document.createElement('span');
        bar.className = 'user-bar';
        bar.innerHTML = `👤 ${escapeHtml(data.data.full_name)} <button class="btn btn-small" onclick="logout()">Log out</button>`;
        nav.appendChild(bar);
    }
    return data.data;
}

async function logout() {
    await api('/auth/logout', { method: 'POST' });
    location.href = 'login.html';
}

// Pages wait on this when they need the user or the tax rate.
// (null while being sent to the login page.)
const currentUserReady = location.pathname.endsWith('login.html') ? null : loadCurrentUser().catch(() => null);
