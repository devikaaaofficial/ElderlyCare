from django.contrib import admin
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views


urlpatterns = [
    path('user',views.vw_users, name='user'),
    path('caretaker',views.vw_caretakers, name='caretaker'),
    path('approve_care_giver/<int:cg_id>/', views.approve_care_giver, name='approve_care_giver'),
    path('reject_care_giver/<int:cg_id>/', views.reject_care_giver, name='reject_care_giver'),
    path('approved_caretaker',views.vw_approved_cg, name='approved_caretaker'),

    path('delete_user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('delete_caretaker/<int:user_id>/', views.delete_caretaker, name='delete_caretaker'),

    path('add_emergency/', views.add_emergency, name='add_emergency'),
    path('view_emergency/', views.view_emergency, name='view_emergency'),
    path('edit_emergency/<int:emergency_id>/', views.edit_emergency, name='edit_emergency'),
    path('delete_emergency/<int:emergency_id>/', views.delete_emergency, name='delete_emergency'),

    # User Management URLs
    path('manage_users/', views.manage_users, name='manage_users'),
    path('user_details/<int:user_id>/', views.user_details, name='user_details'),

    path('all_feedbacks/', views.all_feedbacks, name='all_feedbacks'),
    path('all_payments/', views.all_payments, name='all_payments'),
    path('all_sessions/', views.all_sessions, name='all_sessions'),
    path('all_bookings/', views.all_bookings, name='all_bookings'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
