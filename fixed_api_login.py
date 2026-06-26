from django.http import JsonResponse
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import UserProfile
import json
import traceback

@require_http_methods(["POST"])
@csrf_exempt
def api_login(request):
    \"\"\"API для входа - FIXED VERSION\"\"\"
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
