// Инициализация данных в localStorage
function initData() {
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

    // Создание админа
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

// Проверка авторизации
function isLoggedIn() {
    return localStorage.getItem('currentUser') !== null;
}

// Получение текущего пользователя
function getCurrentUser() {
    const user = localStorage.getItem('currentUser');
    return user ? JSON.parse(user) : null;
}

// Вход пользователя
function doLogin(userLogin, password) {
    initData();
    
    // Проверка админа
    const admin = JSON.parse(localStorage.getItem('admin'));
    if (userLogin === admin.login && password === admin.password) {
        const adminUser = { ...admin, isAdmin: true };
        localStorage.setItem('currentUser', JSON.stringify(adminUser));
        return { success: true, isAdmin: true };
    }

    // Проверка обычных пользователей
    const users = JSON.parse(localStorage.getItem('users'));
    const user = users.find(u => u.login === userLogin && u.password === password);
    
    if (user) {
        localStorage.setItem('currentUser', JSON.stringify(user));
        return { success: true, isAdmin: false };
    }

    return { success: false, message: "Неверный логин или пароль" };
}

// Регистрация пользователя
function register(userData) {
    initData();
    
    const users = JSON.parse(localStorage.getItem('users'));
    
    // Проверка уникальности логина
    if (users.find(u => u.login === userData.login)) {
        return { success: false, message: "Пользователь с таким логином уже существует" };
    }
    
    // Проверка уникальности email
    if (users.find(u => u.email === userData.email)) {
        return { success: false, message: "Пользователь с таким email уже существует" };
    }

    // Проверка уникальности телефона
    if (users.find(u => u.phone === userData.phone)) {
        return { success: false, message: "Пользователь с таким телефоном уже существует" };
    }

    // Добавление нового пользователя
    const newUser = {
        id: users.length + 1,
        ...userData,
        status: "active"
    };
    
    users.push(newUser);
    localStorage.setItem('users', JSON.stringify(users));
    
    // Автоматический вход после регистрации
    localStorage.setItem('currentUser', JSON.stringify(newUser));
    
    return { success: true };
}

// Выход пользователя
function logout() {
    localStorage.removeItem('currentUser');
    window.location.href = 'login.html';
}

// Обработка формы входа
document.addEventListener('DOMContentLoaded', function() {
    initData();
    
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            var loginInput = document.getElementById('login').value;
            var passwordInput = document.getElementById('password').value;
            var errorMessage = document.getElementById('errorMessage');
            
            alert("Попытка входа: " + loginInput);
            
            var result = doLogin(loginInput, passwordInput);
            
            alert("Результат: " + JSON.stringify(result));
            
            if (result.success) {
                if (result.isAdmin) {
                    window.location.href = 'admin.html';
                } else {
                    window.location.href = 'index.html';
                }
            } else {
                errorMessage.textContent = result.message;
                errorMessage.style.display = 'block';
            }
        });
    }

    // Проверка авторизации на странице admin
    if (window.location.href.includes('admin.html')) {
        const currentUser = getCurrentUser();
        if (!currentUser || !currentUser.isAdmin) {
            window.location.href = 'login.html';
        }
    }
});

