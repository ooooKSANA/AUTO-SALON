// Fixed Profile editing JS - safe null checks everywhere
document.addEventListener('DOMContentLoaded', function() {
    // Init preview
    const avatarInput = document.getElementById('editAvatar');
    const previewImg = document.getElementById('previewImg');
    const previewContainer = document.getElementById('avatarPreview');
    
    if (avatarInput && previewImg) {
        avatarInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    previewImg.src = e.target.result;
                    previewImg.style.display = 'block';
                };
                reader.readAsDataURL(file);
            }
        });
    }
    
    const editBtn = document.getElementById('editProfileBtn');
    const logoutBtn = document.getElementById('profileLogoutBtn');
    const saveBtn = document.getElementById('saveProfileBtn');
    const cancelBtn = document.getElementById('cancelEditBtn');
    const profileCard = document.querySelector('.profile-card');
    const editForm = document.getElementById('editForm');
    const messageDiv = document.getElementById('profileMessage');
    
    function clearMessage() {
        if (messageDiv) {
            messageDiv.style.display = 'none';
        }
    }

// Profile logout button - Django standard logout
    if (logoutBtn) {
        logoutBtn.addEventListener('click', function(e) {
            e.preventDefault();
            if (confirm('Выйти из личного кабинета?')) {
                // Clear client + server session
                localStorage.clear();
                sessionStorage.clear();
                window.location.href = '/logout/';
            }
        });
    }
    
    // Edit toggle
    if (editBtn) {
        editBtn.addEventListener('click', function() {
            profileCard.style.display = 'none';
            editForm.style.display = 'block';
            editForm.scrollIntoView({ behavior: 'smooth' });
        });
    }
    
    // Cancel
    if (cancelBtn) {
        cancelBtn.addEventListener('click', function() {
            if (editForm) editForm.style.display = 'none';
            if (profileCard) profileCard.style.display = 'flex';
            clearMessage();
            // Reset file input
            const avatarInput = document.getElementById('editAvatar');
            if (avatarInput) avatarInput.value = '';
            if (previewImg) previewImg.style.display = 'none';
        });
    }
    
    // Save with FormData
    if (saveBtn) {
        saveBtn.addEventListener('click', function() {
            const firstName = document.getElementById('editFirstName').value.trim();
            const lastName = document.getElementById('editLastName').value.trim();
            const phone = document.getElementById('editPhone').value.trim();
            const avatarFile = document.getElementById('editAvatar').files[0];
            
            // Check if admin - skip validation
            // Optional phone validation only
            if (phone && !phone.match(/^\+?[\d\s\-\(\)]{10,15}$/)) {
                showMessage('Введите корректный формат телефона (+7 (495) 123-45-67)', 'error');
                return;
            }
            
            // FormData for files
            const formData = new FormData();
            formData.append('first_name', firstName);
            formData.append('last_name', lastName);
            formData.append('phone', phone);
            if (avatarFile) {
                formData.append('avatar', avatarFile);
            }
            
            // Loading
            saveBtn.disabled = true;
            saveBtn.textContent = 'Сохранение...';
            saveBtn.style.opacity = '0.7';
            
fetch('/api/profile/update/', {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': getCookie('csrftoken')
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showMessage('Профиль обновлён! ' + (data.avatar ? 'Аватар загружен.' : ''), 'success');
                    setTimeout(() => location.reload(), 1500);
                } else {
                    showMessage(data.error || 'Ошибка обновления', 'error');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showMessage('Ошибка связи с сервером', 'error');
            })
            .finally(() => {
                saveBtn.disabled = false;
                saveBtn.textContent = 'Сохранить изменения';
                saveBtn.style.opacity = '1';
            });
        });
    }

});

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

function showMessage(text, type) {
    const messageDiv = document.getElementById('profileMessage');
    if (messageDiv) {
        messageDiv.textContent = text;
        messageDiv.className = `message ${type}`;
        messageDiv.style.display = 'block';
        setTimeout(() => {
            messageDiv.style.display = 'none';
        }, 5000);
    }
}

