from django.contrib import admin
from django.contrib.auth import get_user_model
from django.utils.html import mark_safe
from .models import Car, DeletedUser, UserProfile

User = get_user_model()

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    """Minimal safe admin for Python 3.14 + Django 4.2 compatibility"""
    list_display = ['brand', 'model', 'year', 'price', 'status', 'featured']
    list_filter = ['status', 'featured', 'year', 'fuel_type']
    search_fields = ['brand', 'model']
    list_per_page = 25
    # NO custom methods or markup to avoid context corruption
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('brand', 'model', 'year', 'mileage', 'fuel_type')
        }),
        ('Цена и статус', {
            'fields': ('price', 'status', 'featured')
        }),
        ('Изображение и описание', {
            'fields': ('image', 'description'),
            'classes': ('collapse',)
        }),
    )

@admin.register(DeletedUser)
class DeletedUserAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'deleted_at']
    search_fields = ['name', 'email']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'email', 'phone']
    raw_id_fields = ['user']

admin.site.site_header = "Premier Auto Admin"
admin.site.site_title = "Premier Auto Admin"
admin.site.index_title = "Управление"

