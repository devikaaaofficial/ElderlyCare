from django.urls import path
from . import views

urlpatterns = [
    path('view-report/<int:id>/', views.caretaker_view_report, name='caretaker_view_report'),
    path('bookings/', views.view_user_bookings, name='user_bookings'),
    path('update-booking/<int:booking_id>/', views.update_booking_status, name='update_booking_status'),
    path('booking-details/<int:booking_id>/', views.booking_details, name='booking_details'),
    path('update-availability/', views.update_availability, name='update_availability'),

    path('cg-view-feedback/<int:id>/', views.view_user_feedback, name='view_user_feedback'),
    path('cg-view-session-feedback/<int:session_id>/', views.view_user_session_feedback, name='view_user_session_feedback'),
    path('cg-view-sessions/<int:booking_id>/', views.view_user_sessions, name='view_user_sessions'),
    path('update-session-status/<int:session_id>/', views.update_session_status, name='update_session_status'),
    path('add-session-payment/<int:session_id>/', views.add_session_payment, name='add_session_payment'),
    path('view-session-payments/<int:session_id>/', views.view_session_payments, name='view_session_payments'),
    path('view-payments/<int:session_id>/', views.view_session_payments, name='view_session_payments'),
    
    path('view-all-payments/', views.view_all_payments, name='view_all_payments'),
    path('view-all-sessions/', views.view_all_sessions, name='view_all_sessions'),
    path('view-all-feedbacks/', views.view_all_feedbacks, name='view_all_feedbacks'),


]

