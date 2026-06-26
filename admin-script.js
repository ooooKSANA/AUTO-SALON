// Функция инициализации данных
function initAdminData() {
    if (!localStorage.getItem('users')) {
        const defaultUsers = [
            { id: 1, name: "Иван Иванов", email: "ivan@example.com", phone: "+7 999 123-45-67", login: "ivan", password: "123", status: "active" },
            { id: 2, name: "Петр Петров", email: "petr@example.com", phone: "+7 999 234-56-78", login: "petr", password: "456", status: "active" },
            { id: 3, name: "Анна Сидорова", email: "anna@example.com", phone: "+7 999 345-67-89", login: "anna", password: "789", status: "active" }
        ];
        localStorage.setItem('users', JSON.stringify(defaultUsers));
    }

    if (!localStorage.getItem('deletedUsers')) {
        localStorage.setItem('deletedUsers', JSON.stringify([]));
    }

    if (!localStorage.getItem('admin')) {
        const admin = {
            login: "admin",
            password: "1234",
            name: "Администратор",
            email: "admin@premierauto.ru"
        };
        localStorage.setItem('admin', JSON.stringify(admin));
    }
}

// Получение пользователей из localStorage
function getUsers() {
    return JSON.parse(localStorage.getItem('users')) || [];
}

// Получение удалённых пользователей
function getDeletedUsers() {
    return JSON.parse(localStorage.getItem('deletedUsers')) || [];
}

// Функция отображения пользователей
function renderUsers() {
    const tbody = document.getElementById('usersTableBody');
    const users = getUsers();
    
    tbody.innerHTML = '';

    if (users.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty-message">Нет активных пользователей</td></tr>';
        return;
    }

    users.forEach(user => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${user.id}</td>
            <td>${user.name}</td>
            <td>${user.email}</td>
            <td>${user.phone}</td>
            <td class="status-active">Активен</td>
            <td><button class="delete-btn" onclick="deleteUser(${user.id})">Удалить</button></td>
        `;
        tbody.appendChild(tr);
    });
}

// Функция отображения удалённых пользователей
function renderDeletedUsers() {
    const tbody = document.getElementById('deletedTableBody');
    const deletedUsers = getDeletedUsers();
    
    tbody.innerHTML = '';

    if (deletedUsers.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-message">Нет удалённых пользователей</td></tr>';
        return;
    }

    deletedUsers.forEach(user => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${user.id}</td>
            <td>${user.name}</td>
            <td>${user.email}</td>
            <td>${user.phone}</td>
            <td class="status-deleted">${user.deletedAt}</td>
        `;
        tbody.appendChild(tr);
    });
}

// Функция обновления статистики
function updateStats() {
    const users = getUsers();
    const deletedUsers = getDeletedUsers();
    
    document.getElementById('totalUsers').textContent = users.length + deletedUsers.length;
    document.getElementById('activeUsers').textContent = users.length;
    document.getElementById('deletedUsers').textContent = deletedUsers.length;
}

// Функция удаления пользователя
function deleteUser(id) {
    const users = getUsers();
    const deletedUsers = getDeletedUsers();
    
    const userIndex = users.findIndex(u => u.id === id);
    if (userIndex !== -1) {
        const user = users[userIndex];
        user.status = 'deleted';
        user.deletedAt = new Date().toLocaleDateString('ru-RU');
        
        users.splice(userIndex, 1);
        deletedUsers.push(user);
        
        localStorage.setItem('users', JSON.stringify(users));
        localStorage.setItem('deletedUsers', JSON.stringify(deletedUsers));
        
        renderUsers();
        renderDeletedUsers();
        updateStats();
    }
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    initAdminData();
    renderUsers();
    renderDeletedUsers();
    updateStats();
});

