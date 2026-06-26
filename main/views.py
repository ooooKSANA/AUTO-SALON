# 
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
    return render(request, 'index.html')

def login_view(request):
    """Страница входа (без API)"""
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        login_val = (request.POST.get('login') or '').strip()
        password = request.POST.get('password') or ''

        # username может совпадать или с email
        user = User.objects.filter(username=login_val).first()
        if not user:
            user = User.objects.filter(email__iexact=login_val).first()

        auth_user = authenticate(request, username=user.username, password=password) if user else None

        if auth_user:
            login(request, auth_user)
            if auth_user.is_staff or auth_user.is_superuser:
                return redirect('/admin')
            return redirect('/')

        messages.error(request, 'Неверный логин или пароль')

    return render(request, 'login.html')

def register_view(request):
    """Страница регистрации"""
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        name = (request.POST.get('name') or '').strip()
        email = (request.POST.get('email') or '').strip()
        phone = (request.POST.get('phone') or '').strip()
        login_val = (request.POST.get('login') or '').strip()
        password = request.POST.get('password') or ''
        confirm_password = request.POST.get('confirmPassword') or ''

        if password != confirm_password:
            messages.error(request, 'Пароли не совпадают')
            return render(request, 'register.html')

        if len(password) < 4:
            messages.error(request, 'Пароль должен быть не менее 4 символов')
            return render(request, 'register.html')

        if User.objects.filter(username=login_val).exists():
            messages.error(request, 'Логин уже используется')
            return render(request, 'register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email уже используется')
            return render(request, 'register.html')

        if UserProfile.objects.filter(phone=phone).exists():
            messages.error(request, 'Телефон уже используется')
            return render(request, 'register.html')

        user = User.objects.create_user(
            username=login_val,
            email=email,
            password=password,
            first_name=name,
        )
        UserProfile.objects.update_or_create(
            user=user,
            defaults={
                'email': email,
                'phone': phone,
                'avatar': None,
            },
        )

        login(request, user)
        return redirect('profile')

    return render(request, 'register.html')

def user_logout(request):
    """Стандартный Django logout - на главную"""
    logout(request)
    return redirect('/')

@require_http_methods(["POST"])
@csrf_exempt
def api_login(request):
    """API для входа"""
    try:
        data = json.loads(request.body)
    except:
        data = {}
    login_val = data.get('login', '')
    password = data.get('password', '')

    try:
        if login_val == 'admin' and password == '1234':
            UserProfile.objects.filter(email='admin@premierauto.ru').delete()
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
            UserProfile.objects.update_or_create(
                user=user,
                defaults={
                    'email': 'admin@premierauto.ru',
                    'phone': '+7 (495) 123-45-67',
                    'avatar': None
                }
            )
            return JsonResponse({
                'success': True,
                'isAdmin': True,
                'name': user.first_name or user.username
            })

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
        print(f"API Login error: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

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

    if User.objects.filter(username=login_val).exists():
        return JsonResponse({'success': False, 'message': 'Логин уже используется'})

    if User.objects.filter(email=email).exists():
        return JsonResponse({'success': False, 'message': 'Email уже используется'})

    if UserProfile.objects.filter(phone=phone).exists():
        return JsonResponse({'success': False, 'message': 'Телефон уже используется'})

    user = User.objects.create_user(
        username=login_val,
        email=email,
        password=password,
        first_name=name
    )

    # UserProfile создаётся сигналом post_save, поэтому не дублируем.
    # профиль уже может существовать (например, из-за сигналов), поэтому только обновляем
    profile, _ = UserProfile.objects.get_or_create(
        user=user,
        defaults={
            'email': email,
            'phone': phone,
            'avatar': None,
        },
    )
    if profile.email != email:
        profile.email = email
    if profile.phone != phone:
        profile.phone = phone
    if profile.avatar is None:
        profile.avatar = None
    profile.save()

    login(request, user)
    return JsonResponse({'success': True, 'name': name})

@require_http_methods(["POST"])
@csrf_exempt
def api_logout(request):
    """API для выхода"""
    logout(request)
    response = JsonResponse({'success': True})
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response

@login_required
def api_current_user(request):
    """API для текущего пользователя"""
    profile = request.user.profile
    avatar_url = profile.avatar.url if profile.avatar else None
    return JsonResponse({
        'logged_in': True,
        'name': request.user.first_name or request.user.username,
        'login': request.user.username,
        'avatar': avatar_url,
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
    """API удаления пользователя"""
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)
    
    try:
        profile = UserProfile.objects.get(id=user_id)
        user = profile.user
        DeletedUser.objects.create(
            original_user_id=user.id,
            name=user.first_name,
            email=profile.email,
            phone=profile.phone,
            login=user.username
        )
        profile.delete()
        user.delete()
        return JsonResponse({'success': True})
    except UserProfile.DoesNotExist:
        return JsonResponse({'error': 'Пользователь не найден'}, status=404)

@require_http_methods(["POST"])
@csrf_exempt
@login_required
def api_cars_add(request):
    """API добавления автомобиля"""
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
            status=data.get('status', 'available'),
            featured=data.get('featured', False)
        )
        return JsonResponse({'success': True, 'id': car.id})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@require_http_methods(["PUT"])
@csrf_exempt
@login_required
def api_cars_update(request, car_id):
    """API редактирования автомобиля"""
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
    """API удаления автомобиля"""
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)
    
    try:
        car = Car.objects.get(id=car_id)
        car.delete()
        return JsonResponse({'success': True})
    except Car.DoesNotExist:
        return JsonResponse({'error': 'Автомобиль не найден'}, status=404)

def api_cars(request):
    """API автомобилей"""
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
        'status': car.status,
        'image': (car.image.name if hasattr(car, 'image') and car.image else None)
    } for car in cars]
    return JsonResponse(data, safe=False)

@login_required
def api_stats(request):
    """API статистики"""
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'error': 'Доступ запрещён'}, status=403)
    return JsonResponse({
        'total': UserProfile.objects.count() + DeletedUser.objects.count(),
        'active': UserProfile.objects.count(),
        'deleted': DeletedUser.objects.count()
    })

@login_required
def api_users(request):
    """API пользователей"""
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
    """API удалённых пользователей"""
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
def admin_car_view(request):
    """Full car admin panel - add/edit/delete/view"""
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect('index')
    return render(request, 'admin/car.html')

@login_required
def profile_view(request):
    """Профиль пользователя"""
    profile = request.user.profile
    cars = Car.objects.filter(status='available')[:3]
    context = {
        'profile': profile,
        'user': request.user,
        'recommended_cars': cars,
    }
    return render(request, 'profile.html', context)

@require_http_methods(["POST"])
@csrf_exempt
@login_required
def api_update_profile(request):
    """API обновления профиля - supports JSON and multipart file upload"""
    try:
        user = request.user
        profile = user.profile
        
        # Handle both JSON and form data
        data = {}
        if 'application/json' in request.content_type.lower():
            data = json.loads(request.body)
        else:
            for key in request.POST:
                data[key] = request.POST[key]
        
        # Update User fields
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()
        
        changed = False
        if first_name:
            user.first_name = first_name
            changed = True
        if last_name:
            user.last_name = last_name
            changed = True
        if changed:
            user.save()
        
        # Update Profile fields
        phone = data.get('phone', '').strip()
        if phone:
            profile.phone = phone
            profile.save()
            
        # Handle avatar upload
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
            profile.save()
        
        avatar_url = profile.avatar.url if profile.avatar else None
        
        return JsonResponse({
            'success': True,
            'name': f"{user.first_name} {user.last_name}".strip() or user.username,
            'phone': profile.phone,
            'avatar': avatar_url
        })
    except Exception as e:
        print(f"Profile update error: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

def catalog(request):
    """Полный каталог"""
    cars = Car.objects.filter(status='available')
    
    brand = request.GET.get('brand', '').strip()
    fuel_type = request.GET.get('fuel_type', '').strip()
    mileage = request.GET.get('mileage', '').strip()

    if brand:
        cars = cars.filter(brand__icontains=brand)
    if fuel_type:
        cars = cars.filter(fuel_type__icontains=fuel_type)

    filter_mileage = ''
    if mileage:
        try:
            filter_mileage = mileage
            mileage_int = int(mileage)
            cars = cars.filter(mileage__lte=mileage_int)
        except ValueError:
            # Если введено некорректное значение — игнорируем фильтр
            filter_mileage = ''

    unique_brands = list(Car.objects.filter(status='available').values_list('brand', flat=True).distinct())
    unique_fuels = list(Car.objects.filter(status='available').values_list('fuel_type', flat=True).distinct())

    context = {
        'cars': cars,
        'filter_brand': brand,
        'filter_fuel_type': fuel_type,
        'filter_mileage': filter_mileage,
        'brands': unique_brands,
        'fuel_types': unique_fuels,
    }
    return render(request, 'catalog.html', context)


def car_detail(request, car_id):
    """Страница подробной информации об автомобиле."""
    car = Car.objects.filter(status='available').get(id=car_id)
    return render(request, 'car_detail.html', {'car': car})


def _get_order(request):
    order = request.session.get('order')
    if not isinstance(order, dict):
        order = {}
    return {str(k): int(v) for k, v in order.items() if str(k).isdigit() and int(v) > 0}


@login_required
def add_to_order(request, car_id):
    """Добавление автомобиля в оформление (session). Доступ только авторизованным."""
    if request.method != 'POST':
        return redirect('car_detail', car_id=car_id)


    try:
        Car.objects.get(id=car_id, status='available')
    except Car.DoesNotExist:
        return redirect('catalog')

    order = _get_order(request)
    key = str(car_id)
    order[key] = order.get(key, 0) + 1
    request.session['order'] = order
    request.session.modified = True
    return redirect('order')


@login_required
def order_view(request):
    """Отображение оформления (session). Доступ только авторизованным."""
    order = _get_order(request)

    car_ids = [int(k) for k in order.keys()]


    items = []
    total = 0

    if car_ids:
        cars = Car.objects.filter(id__in=car_ids, status='available')
        cars_map = {c.id: c for c in cars}

        for car_id_str, qty in order.items():

            cid = int(car_id_str)
            car = cars_map.get(cid)
            if not car:
                continue
            line_total = (car.price or 0) * qty
            total += line_total
            items.append({
                'car': car,
                'qty': qty,
                'total_display': f"{int(line_total):,} ₽".replace(' ', ''),
            })

    total_display = f"{int(total):,} ₽".replace(' ', '')
    return render(request, 'order.html', {'items': items, 'total_display': total_display})

@login_required
@require_http_methods(["POST"])
@csrf_exempt
def remove_from_order(request, car_id):
    """Удаление автомобиля из оформления"""
    order = _get_order(request)
    key = str(car_id)
    if key in order:
        del order[key]
        request.session['order'] = order
        request.session.modified = True
    return redirect('order')


@login_required
@require_http_methods(["POST"])
@csrf_exempt
def update_order_qty(request, car_id):
    """Обновление количества автомобиля в оформлении"""
    if request.method == 'POST':
        qty = int(request.POST.get('qty', 1))
        if qty <= 0:
            # Если количество 0 или меньше — удаляем товар
            return remove_from_order(request, car_id)
        
        order = _get_order(request)
        key = str(car_id)
        order[key] = qty
        request.session['order'] = order
        request.session.modified = True
    return redirect('order')


@login_required
@require_http_methods(["POST"])
@csrf_exempt
def api_update_order_qty(request, car_id):
    """API для обновления количества (AJAX)"""
    try:
        data = json.loads(request.body)
        qty = int(data.get('qty', 1))
        
        order = _get_order(request)
        key = str(car_id)
        
        if qty <= 0:
            if key in order:
                del order[key]
        else:
            order[key] = qty
        
        request.session['order'] = order
        request.session.modified = True
        
        # Пересчитываем итоговую сумму
        total = 0
        car_ids = [int(k) for k in order.keys()]
        if car_ids:
            cars = Car.objects.filter(id__in=car_ids, status='available')
            cars_map = {c.id: c for c in cars}
            for cid_str, cqty in order.items():
                car = cars_map.get(int(cid_str))
                if car:
                    total += (car.price or 0) * cqty
        
        return JsonResponse({
            'success': True,
            'total_display': f"{int(total):,} ₽".replace(' ', ' '),
            'qty': order.get(key, 0)
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)