// Подключение функций из auth-script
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

function register(userData) {
    initData();
    
    const users = JSON.parse(localStorage.getItem('users'));
    
    if (users.find(u => u.login === userData.login)) {
        return { success: false, message: "Пользователь с таким логином уже существует" };
    }
    
    if (users.find(u => u.email === userData.email)) {
        return { success: false, message: "Пользователь с таким email уже существует" };
    }

    if (users.find(u => u.phone === userData.phone)) {
        return { success: false, message: "Пользователь с таким телефоном уже существует" };
    }

    const newUser = {
        id: users.length + 1,
        name: userData.name,
        email: userData.email,
        phone: userData.phone,
        login: userData.login,
        password: userData.password,
        status: "active"
    };
    
    users.push(newUser);
    localStorage.setItem('users', JSON.stringify(users));
    
    localStorage.setItem('currentUser', JSON.stringify(newUser));
    
    return { success: true };
}

// Обработка формы регистрации
document.addEventListener('DOMContentLoaded', function() {
    initData();
    
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const name = document.getElementById('name').value;
            const email = document.getElementById('email').value;
            const phone = document.getElementById('phone').value;
            const login = document.getElementById('login').value;
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirmPassword').value;
            
            const errorMessage = document.getElementById('errorMessage');
            const successMessage = document.getElementById('successMessage');
            
            // Проверка совпадения паролей
            if (password !== confirmPassword) {
                errorMessage.textContent = "Пароли не совпадают";
                errorMessage.style.display = 'block';
                successMessage.style.display = 'none';
                return;
            }
            
            // Проверка длины пароля
            if (password.length < 4) {
                errorMessage.textContent = "Пароль должен быть не менее 4 символов";
                errorMessage.style.display = 'block';
                successMessage.style.display = 'none';
                return;
            }
            
            const userData = { name, email, phone, login, password };
            const result = register(userData);
            
            if (result.success) {
                successMessage.textContent = "Регистрация успешна! Перенаправление...";
                successMessage.style.display = 'block';
                errorMessage.style.display = 'none';
                
                setTimeout(function() {
                    window.location.href = 'index.html';
                }, 1500);
            } else {
                errorMessage.textContent = result.message;
                errorMessage.style.display = 'block';
                successMessage.style.display = 'none';
            }
        });
    }
});

