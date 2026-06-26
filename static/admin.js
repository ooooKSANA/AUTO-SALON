// Функция для получения CSRF токена из cookies
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Админ-панель
document.addEventListener('DOMContentLoaded', function() {
    loadStats();
    loadUsers();
    loadDeletedUsers();
    
    // Logout
    const logoutLink = document.getElementById('logoutLink');
    if (logoutLink) {
        logoutLink.addEventListener('click', function(e) {
            e.preventDefault();
            fetch('/api/logout/', { 
                method: 'POST',
                credentials: 'same-origin',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken') || document.querySelector('[name=csrfmiddlewaretoken]')?.value || '',
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(() => {
                window.location.href = '/';
            })
            .catch(error => {
                console.error('Logout error:', error);
                // Fallback: direct GET logout
                window.location.href = '/api/logout/';
            });

        });
    }

    // Load cars
    loadCars();
});

// Загрузка статистики
function loadStats() {
    fetch('/api/stats/')
        .then(response => response.json())
        .then(data => {
            document.getElementById('totalUsers').textContent = data.total;
            document.getElementById('activeUsers').textContent = data.active;
            document.getElementById('deletedCount').textContent = data.deleted;
        })
        .catch(error => console.error('Ошибка загрузки статистики:', error));
}

function loadUsers() {
    fetch('/api/users/')
        .then(response => response.json())
        .then(users => {
            const tbody = document.getElementById('usersTableBody');
            tbody.innerHTML = '';
            
            users.forEach(user => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${user.id}</td>
                    <td>${user.name || '-'}</td>
                    <td>${user.email}</td>
                    <td>${user.phone}</td>
                    <td>${user.login}</td>
                    <td><button class="btn-delete" onclick="deleteUser(${user.id})">Удалить</button></td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(error => console.error('Ошибка загрузки пользователей:', error));
}

function loadDeletedUsers() {
    fetch('/api/deleted_users/')
        .then(response => response.json())
        .then(users => {
            const tbody = document.getElementById('deletedTableBody');
            tbody.innerHTML = '';
            if (!users || users.length === 0) {
                tbody.innerHTML = '<tr><td colspan="6" class="empty-message">Нет удалённых пользователей</td></tr>';
                return;
            }
            
            users.forEach(user => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${user.id || ''}</td>
                    <td>${user.name || '-'}</td>
                    <td>${user.email || '-'}</td>
                    <td>${user.phone || '-'}</td>
                    <td>${user.login || '-'}</td>
                    <td>${user.deleted_at ? new Date(user.deleted_at).toLocaleString() : '-'}</td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(error => {
            console.error('Ошибка загрузки удалённых пользователей:', error);
            const tbody = document.getElementById('deletedTableBody');
            tbody.innerHTML = '<tr><td colspan="6" class="empty-message">Ошибка загрузки данных</td></tr>';
        });
}

function deleteUser(userId) {
    if (!confirm('Вы уверены, что хотите удалить этого пользователя?')) {
        return;
    }
    
    fetch(`/api/users/${userId}/`, { 
        method: 'DELETE',
        headers: {
            'X-CSRFToken': getCookie('csrftoken') || document.querySelector('[name=csrfmiddlewaretoken]')?.value || ''
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            loadStats();
            loadUsers();
            loadDeletedUsers();
        }
    })
    .catch(error => console.error('Ошибка удаления пользователя:', error));
}

function loadCars() {
    fetch('/api/cars/')
        .then(response => response.json())
        .then(cars => {
            const tbody = document.getElementById('carsTableBody');
            tbody.innerHTML = '';
            
            cars.forEach(car => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${car.id}</td>
                    <td>${car.brand}</td>
                    <td>${car.model}</td>
                    <td>${car.year}</td>
                    <td>${car.price.toLocaleString()} ₽</td>
                    <td>
                        <button class="btn-edit" onclick="editCar(${car.id})">Редактировать</button>
                        <button class="btn-delete" onclick="deleteCar(${car.id})">Удалить</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(error => console.error('Ошибка загрузки автомобилей:', error));
}

document.getElementById('carAddForm')?.addEventListener('submit', function(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    fetch('/api/cars/add/', {
        method: 'POST',
        body: formData,
        headers: {
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            loadCars();
            e.target.reset();
        }
    })
    .catch(error => console.error('Ошибка добавления автомобиля:', error));
});

function deleteCar(carId) {
    if (!confirm('Вы уверены, что хотите удалить этот автомобиль?')) {
        return;
    }
    
    fetch(`/api/cars/${carId}/delete/`, { 
        method: 'DELETE',
        headers: {
            'X-CSRFToken': getCookie('csrftoken') || document.querySelector('[name=csrfmiddlewaretoken]')?.value || ''
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            loadCars();
        }
    })
    .catch(error => console.error('Ошибка удаления автомобиля:', error));
}

function editCar(carId) {
    alert('Редактирование: ' + carId + ' - добавьте форму для редактирования');
}
