from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # 共通画面
    path('', views.home, name='home'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('signup/', views.signup, name='signup'),
    path('password_reset/', views.CustomPasswordResetView.as_view(), name='password_reset'),
    
    # 顧客向け画面
    path('rooms/search/', views.room_search, name='room_search'),
    path('rooms/<int:room_id>/', views.room_detail, name='room_detail'),
    path('reservations/confirm/', views.reservation_confirm, name='reservation_confirm'),
    path('reservations/complete/<int:reserve_id>/', views.reservation_complete, name='reservation_complete'),
    path('my/reservations/', views.my_reservations, name='my_reservations'),
    path('my/reservations/<int:reserve_id>/', views.reservation_detail, name='reservation_detail'),
    
    # スタッフ向け画面
    path('staff/reservations/', views.staff_reservations, name='staff_reservations'),
    path('staff/all-reservations/', views.staff_all_reservations, name='staff_all_reservations'),
]
