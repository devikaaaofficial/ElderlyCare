from django.contrib import admin
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views


urlpatterns = [
    path('',views.index, name='index'),
    path('services', views.services, name='services'),
    path('contact', views.contact, name='contact'),
    path('about', views.about, name='about'),

    path('login/',views.doLogin,name='login'),
    path('logout/',views.logout,name='logout'),

    path('user_register/',views.user_register,name='user_register'),
    path('caretaker_register/',views.caretaker_register,name='caretaker_register'),

    path('forgotpswd/',views.forgotpswd,name='forgotpswd'),
    path('generate_random_password',views.generate_random_password, name='generate_random_password'),
    path('reset_password',views.reset_password,name='password_change'),

    path('profile/',views.profile, name='profile'),
    path('edit_user_profile',views.edit_user_profile, name='edit_user_profile'),
    path('edit_caretaker_profile',views.edit_caretaker_profile, name='edit_caretaker_profile'),

    path('password_change_form',views.change_password, name='password_change_form'),

]
