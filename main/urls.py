#main/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('catalog/', views.catalog, name='catalog'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('profile/', views.profile_view, name='profile'),
    path('logout/', views.user_logout, name='logout'),
    path('api/profile/update/', views.api_update_profile, name='api_profile_update'),
    path('admin/', views.admin_view, name='admin'),
    path('admin-car/', views.admin_car_view, name='admin_car'),
    path('api/login/', views.api_login, name='api_login'),
    path('api/register/', views.api_register, name='api_register'),

    path('api/logout/', views.api_logout, name='api_logout'),
    path('api/logout', views.api_logout, name='api_logout_no_slash'),
    path('api/current_user/', views.api_current_user, name='api_current_user'),
    path('api/cars/', views.api_cars, name='api_cars'),
    path('api/stats/', views.api_stats, name='api_stats'),
    path('api/users/', views.api_users, name='api_users'),
    path('api/deleted_users/', views.api_deleted_users, name='api_deleted_users'),
    path('api/users/<int:user_id>/', views.delete_user, name='delete_user'),
    path('api/cars/add/', views.api_cars_add, name='api_cars_add'),
    path('api/cars/<int:car_id>/update/', views.api_cars_update, name='api_cars_update'),
    path('api/cars/<int:car_id>/delete/', views.api_cars_delete, name='api_cars_delete'),
    path('cars/<int:car_id>/', views.car_detail, name='car_detail'),
    path('order/', views.order_view, name='order'),
    path('order/add/<int:car_id>/', views.add_to_order, name='order_add'),
    path('cart/add/<int:car_id>/', views.add_to_order, name='cart_add'),

    path('order/', views.order_view, name='order'),  # если ещё нет
    path('order/remove/<int:car_id>/', views.remove_from_order, name='remove_from_order'),
    path('order/update/<int:car_id>/', views.update_order_qty, name='update_order_qty'),
    path('api/order/update/<int:car_id>/', views.api_update_order_qty, name='api_update_order_qty'),
]
