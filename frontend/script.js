// --- API Client ---

const API = {
    base: 'http://localhost:8000/api',
    
    async request(endpoint, options = {}) {
        const response = await fetch(`${this.base}${endpoint}`, {
            ...options,
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.error || error.detail || 'Ошибка запроса');
        }
        
        return response.json();
    },
    
    auth: {
        login(username, password) {
            return API.request('/auth/login/', {
                method: 'POST',
                body: JSON.stringify({ username, password })
            });
        },
        register(username, password) {
            return API.request('/auth/register/', {
                method: 'POST',
                body: JSON.stringify({ username, password })
            });
        },
        logout() {
            return API.request('/auth/logout/', { method: 'POST' });
        },
        me() {
            return API.request('/auth/me/');
        }
    },
    
    tasks: {
        getAll() {
            return API.request('/tasks/');
        },
        create(data) {
            return API.request('/tasks/create/', {
                method: 'POST',
                body: JSON.stringify(data)
            });
        },
        update(id, data) {
            return API.request(`/tasks/${id}/update/`, {
                method: 'PUT',
                body: JSON.stringify(data)
            });
        },
        delete(id) {
            return API.request(`/tasks/${id}/delete/`, {
                method: 'DELETE'
            });
        },
        updateStatus(id, status) {
            return API.request(`/tasks/${id}/status/`, {
                method: 'PATCH',
                body: JSON.stringify({ status })
            });
        },
        getStats() {
            return API.request('/tasks/stats/');
        }
    }
};

// --- App State ---

let currentUser = null;
let currentFilter = { 
    status: 'all', 
    priority: 'all',
    search: ''  // ← ПОЛЕ ДЛЯ ПОИСКА
};
let editingTaskId = null;

// --- DOM References ---

const $ = (id) => document.getElementById(id);
const loginForm = $('login-form');
const userInfo = $('user-info');
const usernameSpan = $('username');
const taskList = $('task-list');
const statsContent = $('stats-content');
const taskModal = $('task-modal');
const modalTitle = $('modal-title');
const taskForm = $('task-form');

// --- Auth Functions ---

async function checkAuth() {
    try {
        const user = await API.auth.me();
        currentUser = user;
        showUserInfo(user);
        await loadTasks();
        await loadStats();
    } catch (error) {
        showLoginForm();
    }
}

function showUserInfo(user) {
    loginForm.style.display = 'none';
    userInfo.style.display = 'flex';
    usernameSpan.textContent = user.username;
}

function showLoginForm() {
    loginForm.style.display = 'flex';
    userInfo.style.display = 'none';
    taskList.innerHTML = '<p class="empty-state">Войдите, чтобы увидеть задачи</p>';
    statsContent.innerHTML = '<p>Войдите для просмотра статистики</p>';
}

// --- Event Handlers ---

$('login-btn').addEventListener('click', async () => {
    const username = $('login-username').value;
    const password = $('login-password').value;
    
    if (!username || !password) {
        alert('Введите имя пользователя и пароль');
        return;
    }
    
    try {
        const result = await API.auth.login(username, password);
        currentUser = result.user;
        showUserInfo(result.user);
        await loadTasks();
        await loadStats();
        $('login-username').value = '';
        $('login-password').value = '';
    } catch (error) {
        alert('Ошибка входа: ' + error.message);
    }
});

$('register-btn').addEventListener('click', async () => {
    const username = $('login-username').value;
    const password = $('login-password').value;
    
    if (!username || !password) {
        alert('Введите имя пользователя и пароль');
        return;
    }
    
    if (password.length < 6) {
        alert('Пароль должен быть не менее 6 символов');
        return;
    }
    
    try {
        const result = await API.auth.register(username, password);
        currentUser = result.user;
        showUserInfo(result.user);
        await loadTasks();
        await loadStats();
        $('login-username').value = '';
        $('login-password').value = '';
        alert('Регистрация успешна!');
    } catch (error) {
        alert('Ошибка регистрации: ' + error.message);
    }
});

$('logout-btn').addEventListener('click', async () => {
    try {
        await API.auth.logout();
        currentUser = null;
        showLoginForm();
        taskList.innerHTML = '<p class="empty-state">Войдите, чтобы увидеть задачи</p>';
        statsContent.innerHTML = '<p>Войдите для просмотра статистики</p>';
    } catch (error) {
        alert('Ошибка выхода: ' + error.message);
    }
});

// --- Task Functions ---

async function loadTasks() {
    try {
        const tasks = await API.tasks.getAll();
        renderTasks(tasks);
    } catch (error) {
        taskList.innerHTML = `<p class="error">Ошибка загрузки задач: ${error.message}</p>`;
    }
}

function renderTasks(tasks) {
    if (!tasks || tasks.length === 0) {
        taskList.innerHTML = `
            <div class="empty-state">
                <span class="icon">📋</span><br>
                Нет задач
            </div>
        `;
        return;
    }
    
    // Применяем фильтры
    let filtered = tasks;
    
    // Фильтр по статусу
    if (currentFilter.status !== 'all') {
        filtered = filtered.filter(t => t.status === currentFilter.status);
    }
    
    // Фильтр по приоритету
    if (currentFilter.priority !== 'all') {
        filtered = filtered.filter(t => t.priority === currentFilter.priority);
    }
    
    // ⭐ ПОИСК ПО ТЕКСТУ
    if (currentFilter.search) {
        const query = currentFilter.search.toLowerCase();
        filtered = filtered.filter(t => 
            t.title.toLowerCase().includes(query) ||
            (t.description && t.description.toLowerCase().includes(query))
        );
    }
    
    if (filtered.length === 0) {
        taskList.innerHTML = `
            <div class="empty-state">
                <span class="icon">🔍</span><br>
                ${currentFilter.search ? 'Ничего не найдено по запросу "' + currentFilter.search + '"' : 'Нет задач по выбранным фильтрам'}
            </div>
        `;
        return;
    }
    
    taskList.innerHTML = filtered.map(task => createTaskHTML(task)).join('');
}

function createTaskHTML(task) {
    const isDone = task.status === 'done';
    const dueDate = task.due_date ? new Date(task.due_date).toLocaleString('ru-RU') : 'Нет';
    
    return `
        <div class="task-item ${isDone ? 'done' : ''}" data-id="${task.id}">
            <div class="task-content">
                <div class="task-title">${task.title}</div>
                ${task.description ? `<div class="task-description">${task.description}</div>` : ''}
                <div class="task-meta">
                    <span class="priority priority-${task.priority}">${task.priority_display}</span>
                    <span class="status-badge status-${task.status}">${task.status_display}</span>
                    <span>📅 ${dueDate}</span>
                    <span>🕐 ${new Date(task.created_at).toLocaleDateString('ru-RU')}</span>
                </div>
            </div>
            <div class="task-actions">
                ${!isDone ? `
                    <button class="status-btn" onclick="completeTask(${task.id})" title="Завершить">
                        ✅
                    </button>
                ` : ''}
                <button class="edit-btn" onclick="editTask(${task.id})" title="Редактировать">
                    ✏️
                </button>
                <button class="delete-btn" onclick="deleteTask(${task.id})" title="Удалить">
                    🗑️
                </button>
            </div>
        </div>
    `;
}

// --- Task Actions ---

async function completeTask(id) {
    if (!confirm('Отметить задачу как выполненную?')) return;
    try {
        await API.tasks.updateStatus(id, 'done');
        await loadTasks();
        await loadStats();
    } catch (error) {
        alert('Ошибка: ' + error.message);
    }
}

async function deleteTask(id) {
    if (!confirm('Удалить задачу?')) return;
    try {
        await API.tasks.delete(id);
        await loadTasks();
        await loadStats();
    } catch (error) {
        alert('Ошибка: ' + error.message);
    }
}

async function editTask(id) {
    try {
        const tasks = await API.tasks.getAll();
        const task = tasks.find(t => t.id === id);
        if (!task) return;
        
        editingTaskId = id;
        modalTitle.textContent = 'Редактировать задачу';
        $('task-id').value = id;
        $('task-title').value = task.title;
        $('task-description').value = task.description || '';
        $('task-priority').value = task.priority;
        $('task-status').value = task.status;
        
        if (task.due_date) {
            $('task-due').value = task.due_date.slice(0, 16);
        } else {
            $('task-due').value = '';
        }
        
        taskModal.style.display = 'flex';
    } catch (error) {
        alert('Ошибка: ' + error.message);
    }
}

// --- Modal ---

$('add-task-btn').addEventListener('click', () => {
    editingTaskId = null;
    modalTitle.textContent = 'Добавить задачу';
    taskForm.reset();
    $('task-id').value = '';
    taskModal.style.display = 'flex';
});

document.querySelector('.close').addEventListener('click', () => {
    taskModal.style.display = 'none';
});

window.addEventListener('click', (event) => {
    if (event.target === taskModal) {
        taskModal.style.display = 'none';
    }
});

taskForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    
    const data = {
        title: $('task-title').value,
        description: $('task-description').value,
        priority: $('task-priority').value,
        status: $('task-status').value,
        due_date: $('task-due').value || null,
    };
    
    try {
        if (editingTaskId) {
            await API.tasks.update(editingTaskId, data);
        } else {
            await API.tasks.create(data);
        }
        taskModal.style.display = 'none';
        await loadTasks();
        await loadStats();
    } catch (error) {
        alert('Ошибка: ' + error.message);
    }
});

// --- Filters ---

$('filter-status').addEventListener('change', (e) => {
    currentFilter.status = e.target.value;
    loadTasks();
});

$('filter-priority').addEventListener('change', (e) => {
    currentFilter.priority = e.target.value;
    loadTasks();
});

// ⭐ ПОИСК (добавляем обработчик)
let searchTimeout = null;
const searchInput = document.getElementById('search-input');
if (searchInput) {
    searchInput.addEventListener('input', (e) => {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => {
            currentFilter.search = e.target.value.trim().toLowerCase();
            loadTasks();
        }, 300);
    });
}

// --- Stats ---

async function loadStats() {
    try {
        const stats = await API.tasks.getStats();
        renderStats(stats);
    } catch (error) {
        statsContent.innerHTML = `<p class="error">Ошибка загрузки статистики</p>`;
    }
}

function renderStats(stats) {
    const statusLabels = {
        'todo': '⏳ Нужно сделать',
        'in_progress': '🔄 В процессе',
        'done': '✅ Готово',
        'cancelled': '❌ Отменено'
    };
    
    const priorityLabels = {
        'low': '🟢 Низкий',
        'medium': '🟡 Средний',
        'high': '🟠 Высокий',
        'critical': '🔴 Критический'
    };
    
    let statusHTML = Object.entries(stats.by_status)
        .filter(([_, count]) => count > 0)
        .map(([key, count]) => 
            `<p><span class="stat-label">${statusLabels[key] || key}:</span> <span class="stat-value">${count}</span></p>`
        ).join('');
    
    let priorityHTML = Object.entries(stats.by_priority)
        .filter(([_, count]) => count > 0)
        .map(([key, count]) => 
            `<p><span class="stat-label">${priorityLabels[key] || key}:</span> <span class="stat-value">${count}</span></p>`
        ).join('');
    
    statsContent.innerHTML = `
        <p><span class="stat-label">Всего задач:</span> <span class="stat-value">${stats.total}</span></p>
        <p><span class="stat-label">Выполнено:</span> <span class="stat-value">${stats.completed_count} (${stats.completion_rate}%)</span></p>
        <p><span class="stat-label">За неделю:</span> <span class="stat-value">${stats.tasks_this_week}</span></p>
        <p><span class="stat-label">Завершено за неделю:</span> <span class="stat-value">${stats.completed_this_week}</span></p>
        <hr>
        <h4>По статусам:</h4>
        ${statusHTML || '<p>Нет задач</p>'}
        <h4>По приоритетам:</h4>
        ${priorityHTML || '<p>Нет задач</p>'}
    `;
}

// --- Keyboard Shortcuts ---

document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        taskModal.style.display = 'none';
    }
});

// --- Init ---

checkAuth();

setInterval(() => {
    if (currentUser) {
        loadStats();
    }
}, 30000);