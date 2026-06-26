from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Car, DeletedUser, UserProfile
import json
import traceback


def index(request):
    """Главная страница"""
    cars = Car.objects.all()[:6]
    return render(request, 'index.html', {'cars': cars})


def login_view(request):
    """Страница входа"""
    if request.user.is_authenticated:
        return redirect('index')
    return render(request, 'login.html')


def register_view(request):
    """Страница регистрации"""
    if request.user.is_authenticated:
        return redirect('index')
    return render(request, 'register.html')


@require_http_methods(["POST"])
@csrf_exempt
def api_login(request):
    """API для входа - FIXED VERSION"""
    try:
        data = json.loads(request.body)
    except:
        data = {}
    login_val = data.get('login', '')
    password = data.get('password', '')

    try:
        if login_val == 'admin' and password == '1234':
            # Clean profile conflict
            UserProfile.objects.filter(email='admin@premierauto.ru').delete()
            
            # Get or create admin user
            user, created = User.objects.get_or_create(
                username='admin',
                defaults={
                    'email': 'admin@premierauto.ru',
                    'first_name': 'Администратор',
                    'is_staff': True,
                    'is_superuser': True
                }
            )
            user.set_password('1234')
            user.save()
            
            # Create profile
            UserProfile.objects.update_or_create(
                user=user,
                defaults={
                    'email': 'admin@premierauto.ru',
                    'phone': '+7 (495) 123-45-67'
                }
            )
            
            user.backend = 'django.contrib.auth.backends.ModelBackend'
            login(request, user)
            
            return JsonResponse({
                'success': True,
                'isAdmin': True,
                'name': user.first_name or user.username
            })

        # Regular user
        user = authenticate(request, username=login_val, password=password)
        if user:
            login(request, user)
            return JsonResponse({
                'success': True,
                'isAdmin': user.is_staff,
                'name': user.first_name or user.username
            })
        
        return JsonResponse({
            'success': False,
            'message': 'Неверный логин или пароль'
        })

    except Exception as e:
        tb = traceback.format_exc()
        print(f"API Login error: {e}")
        print(tb)
        return JsonResponse({
            'success': False,
            'error': str(e),
            'debug': tb
        }, status=500)


@require_http_methods(["POST"])
@csrf_exempt
def api_register(request):
    """API для регистрации"""
    try:
        data = json.loads(request.body)
    except:
        data = {}
    name = data.get('name', '')
    email = data.get('email', '')
    phone = data.get('phone', '')
    login_val = data.get('login', '')
    password = data.get('password', '')

    # Проверка уникальности
    if User.objects.filter(username=login_val).exists():
        return JsonResponse({
            'success': False,
            'message': 'Логин уже используется'
        })

    if User.objects.filter(email=email).exists():
        return JsonResponse({
            'success': False,
            'message': 'Email уже используется'
        })

    if UserProfile.objects.filter(phone=phone).exists():
        return JsonResponse({
            'success': False,
            'message': 'Телефон уже используется'
        })

    # Создание пользователя
    user = User.objects.create_user(
        username=login_val,
        email=email,
        password=password,
        first_name=name
    )

    # Создание профиля
    UserProfile.objects.create(
        user=user,
        email=email,
        phone=phone
    )

    # Вход
    user.backend = 'django.contrib.auth.backends.ModelBackend'
    login(request, user)

    return JsonResponse({
        'success': True,
        'name': name
    })


@require_http_methods(["POST"])
@csrf_exempt
def api_logout(request):
    """API для выхода"""
    logout(request)
    return JsonResponse({'success': True})


@login_required
def api_current_user(request):
    """API для получения текущего пользователя"""
    return JsonResponse({
        'logged_in': True,
        'name': request.user.first_name or request.user.username,
        'login': request.user.username,
        'is_admin': request.user.is_staff or request.user.is_superuser
    })


@login_required
def admin_view(request):
    """Админ-панель"""
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Доступ запрещён')
        return redirect('index')
    
    users = UserProfile.objects.select_related('user').all()
    deleted_users = DeletedUser.objects.all()
    
    total_users = UserProfile.objects.count()
    active_users = UserProfile.objects.count()
    deleted_count = DeletedUser.objects.count()
    
    context = {
        'users': users,
        'deleted_users': deleted_users,
        'total_users': total_users,
        'active_users': active_users,
        'deleted_count': deleted_count
    }
    
    return render(request, 'admin.html', context)


@login_required
@require_http_methods(["DELETE"])
@csrf_exempt
def delete_user(request, user_id):
    """API для удаления пользователя"""
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)
    
    try:
        profile = UserProfile.objects.get(id=user_id)
        user = profile.user
        
        # Сохраняем в удалённые
        DeletedUser.objects.create(
            original_user_id=user.id,
            name=user.first_name,
            email=profile.email,
            phone=profile.phone,
            login=user.username
        )
        
        # Удаляем профиль и пользователя
        profile.delete()
        user.delete()
        
        return JsonResponse({'success': True})
    except UserProfile.DoesNotExist:
        return JsonResponse({'error': 'Пользователь не найден'}, status=404)


@require_http_methods(["POST"])
@csrf_exempt
@login_required
def api_cars_add(request):
    """API для добавления автомобиля"""
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)
    
    data = json.loads(request.body)
    try:
        car = Car.objects.create(
            brand=data.get('brand'),
            model=data.get('model'),
            year=data.get('year'),
            mileage=data.get('mileage', 0),
            fuel_type=data.get('fuel_type'),
            price=data.get('price'),
            description=data.get('description', ''),
            status=data.get('status', 'available')
        )
        return JsonResponse({'success': True, 'id': car.id})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@require_http_methods(["PUT"])
@csrf_exempt
@login_required
def api_cars_update(request, car_id):
    """API для редактирования автомобиля"""
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)
    
    data = json.loads(request.body)
    try:
        car = Car.objects.get(id=car_id)
        for key, value in data.items():
            setattr(car, key, value)
        car.save()
        return JsonResponse({'success': True})
    except Car.DoesNotExist:
        return JsonResponse({'error': 'Автомобиль не найден'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@require_http_methods(["DELETE"])
@csrf_exempt
@login_required
def api_cars_delete(request, car_id):
    """API для удаления автомобиля"""
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)
    
    try:
        car = Car.objects.get(id=car_id)
        car.delete()
        return JsonResponse({'success': True})
    except Car.DoesNotExist:
        return JsonResponse({'error': 'Автомобиль не найден'}, status=404)


def api_cars(request):
    """API для получения автомобилей"""
    cars = Car.objects.all()
    data = [{
        'id': car.id,
        'brand': car.brand,
        'model': car.model,
        'year': car.year,
        'mileage': car.mileage,
        'fuel_type': car.fuel_type,
        'price': float(car.price),
        'description': car.description,
        'status': car.status
    } for car in cars]
    return JsonResponse(data, safe=False)


@login_required
def api_stats(request):
    """API для получения статистики"""
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)
    
    return JsonResponse({
        'total': UserProfile.objects.count() + DeletedUser.objects.count(),
        'active': UserProfile.objects.count(),
        'deleted': DeletedUser.objects.count()
    })


@login_required
def api_users(request):
    """API для получения пользователей"""
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)
    
    users = UserProfile.objects.select_related('user').all()
    data = [{
        'id': profile.id,
        'name': profile.user.first_name,
        'email': profile.email,
        'phone': profile.phone,
        'login': profile.user.username,
        'status': 'active'
    } for profile in users]
    
    return JsonResponse(data, safe=False)


@login_required
def api_deleted_users(request):
    """API для получения удалённых пользователей"""
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)
    
    users = DeletedUser.objects.all()
    data = [{
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'phone': user.phone,
        'login': user.login,
        'deleted_at': user.deleted_at.strftime('%Y-%m-%d %H:%M:%S')
    } for user in users]
    
    return JsonResponse(data, safe=False)


@login_required
def profile_view(request):
    """Страница профиля пользователя"""
    profile = request.user.profile
    cars = Car.objects.filter(status='available')[:3]  # Рекомендации
    context = {
        'profile': profile,
        'user': request.user,
        'recommended_cars': cars,
    }
    return render(request, 'profile.html', context)

def catalog(request):
    """Каталог автомобилей - полная страница"""
    cars = Car.objects.all()
    return render(request, 'catalog.html', {'cars': cars})

