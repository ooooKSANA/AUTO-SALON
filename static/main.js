// Загрузка автомобилей при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    loadCars();
    checkUserSession();
});

function loadCars() {
    fetch('/api/cars')
        .then(response => response.json())
        .then(cars => {
            const grid = document.getElementById('carGrid');
            if (!grid) return;
            
            grid.innerHTML = '';
            
            cars.forEach(car => {
                const card = document.createElement('div');
                card.className = 'car-card';
                card.innerHTML = `
                    <div class="car-image"></div>
                    <h3>${car.brand} ${car.model}</h3>
                    <p class="price">${car.price.toLocaleString()} ₽</p>
                    <p class="specs">${car.year} год • ${car.mileage.toLocaleString()} км • ${car.fuel_type}</p>
                `;
                grid.appendChild(card);
            });
        })
        .catch(error => console.error('Ошибка загрузки автомобилей:', error));
}

// Проверка сессии пользователя
function checkUserSession() {
    fetch('/api/current_user')
        .then(response => response.json())
        .then(data => {
            const authLinks = document.getElementById('authLinks');
            const userInfo = document.getElementById('userInfo');
            const userName = document.getElementById('userName');
            
            if (data.logged_in) {
                if (authLinks) authLinks.style.display = 'none';
                if (userInfo) {
                    userInfo.style.display = 'block';
                    userName.textContent = data.name || data.login;
                    const profileLink = document.createElement('a');
                    profileLink.href = '/profile/';
                    profileLink.textContent = 'Профиль';
                    profileLink.style.marginRight = '5px';
                    userInfo.innerHTML = '';
                    userInfo.appendChild(profileLink);
                    userInfo.appendChild(document.createTextNode(' | '));
                    userInfo.appendChild(userName);
                    userInfo.appendChild(document.createTextNode(' | '));
                    
                    // Если админ - добавить ссылку на админ-панель
                    if (data.is_admin === true) {
                        const adminLi = document.querySelector('#adminNavLink');
                        if (!adminLi) {
                            const adminLinkLi = document.createElement('li');
                            adminLinkLi.id = 'adminNavLink';
                            const adminLink = document.createElement('a');
                            adminLink.href = '/admin/';
                            adminLink.textContent = 'Админ-панель';
                            adminLinkLi.appendChild(adminLink);
                            const ul = userInfo.parentElement;
                            ul.appendChild(adminLinkLi);
                        }
                    } else {
                        const adminLi = document.querySelector('#adminNavLink');
                        if (adminLi) adminLi.remove();
                    }
                }
                
                // Обработчик выхода
                const logoutLink = document.getElementById('logoutLink');
                if (logoutLink) {
                    logoutLink.addEventListener('click', function(e) {
                        e.preventDefault();
                        logout();
                    });
                }
            } else {
                if (authLinks) authLinks.style.display = 'block';
                if (userInfo) userInfo.style.display = 'none';
            }
        })
        .catch(error => console.error('Ошибка проверки сессии:', error));
}

// Выход из системы
function logout() {
    fetch('/api/logout', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                window.location.href = '/';
            }
        })
        .catch(error => console.error('Ошибка выхода:', error));
}


