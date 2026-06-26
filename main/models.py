from django.db import models
from django.contrib.auth.models import User
from django.conf import settings


class Car(models.Model):
    """Модель автомобиля"""
    brand = models.CharField(max_length=100, verbose_name='Марка')
    model = models.CharField(max_length=100, verbose_name='Модель')
    year = models.IntegerField(verbose_name='Год выпуска')
    mileage = models.IntegerField(verbose_name='Пробег', default=0)
    fuel_type = models.CharField(max_length=50, verbose_name='Тип топлива')
    price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Цена')
    description = models.TextField(verbose_name='Описание', blank=True)
    image = models.ImageField(upload_to='cars/', blank=True, null=True, verbose_name='Изображение')
    featured = models.BooleanField(default=False, verbose_name='Избранное (показывать на главной)')
    status = models.CharField(max_length=20, default='available', verbose_name='Статус')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    class Meta:
        verbose_name = 'Автомобиль'
        verbose_name_plural = 'Автомобили'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.brand} {self.model} ({self.year})"

    def get_price_display(self):
        return f"{int(self.price or 0):,} ₽"


class DeletedUser(models.Model):
    """Модель удалённого пользователя"""
    original_user_id = models.IntegerField(verbose_name='ID пользователя')
    name = models.CharField(max_length=150, verbose_name='Имя')
    email = models.EmailField(verbose_name='Email')
    phone = models.CharField(max_length=20, verbose_name='Телефон')
    login = models.CharField(max_length=150, verbose_name='Логин')
    deleted_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата удаления')

    class Meta:
        verbose_name = 'Удалённый пользователь'
        verbose_name_plural = 'Удалённые пользователи'
        ordering = ['-deleted_at']

    def __str__(self):
        return f"{self.name} ({self.login})"


class UserProfile(models.Model):
    """Профиль пользователя"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    email = models.EmailField(verbose_name='Email', unique=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='Аватар')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата регистрации')

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'

    def __str__(self):
        return self.user.username


# Сигналы для автоматического создания профиля
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(
            user=instance,
            defaults={
                'email': instance.email or f"{instance.username}@example.com",
                'phone': '',
                'avatar': None
            }
        )

