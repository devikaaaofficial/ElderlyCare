from django.urls import path
from . import views

urlpatterns = [
    path('add_report/', views.add_report, name='add_report'),
    path('view_report/', views.view_report, name='view_report'),
    path('edit_report/<int:report_id>/', views.edit_report, name='edit_report'),
    path('delete_report/<int:report_id>/', views.delete_report, name='delete_report'),
    path('user_view_emergency/', views.user_view_emergency, name='user_view_emergency'),
    path('user_view_cg/', views.user_view_cg, name='user_view_cg'),
    path('view_cg_profile/<int:cg_id>/', views.view_cg_profile, name='view_cg_profile'),
    path('book_cg/<int:cg_id>/<int:user_id>/', views.book_cg, name='book_cg'),
    path('view_booking/<int:caregiver_id>/', views.view_booking, name='view_booking'),
    path('view_all_booking/', views.view_all_booking, name='view_all_booking'),
    path('user_booking_details/<int:booking_id>/', views.user_booking_details, name='user_booking_details'),
    path('add_feedback/<int:booking_id>/', views.add_feedback, name='add_feedback'),
    path('view_feedback/<int:booking_id>/', views.view_feedback, name='view_feedback'),
    path('cancel_booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),


    path('schedule_session/<int:booking_id>/', views.schedule_session, name='schedule_session'),
    path('view_sessions/<int:session_id>/', views.view_sessions, name='view_sessions'),
    path('cancel_session/<int:session_id>/', views.cancel_session, name='cancel_session'),

    path('add_session_feedback/<int:session_id>/', views.add_session_feedback, name='add_session_feedback'),
    path('view_session_feedback/<int:session_id>/', views.view_session_feedback, name='view_session_feedback'),


    path('process_payment/<int:session_id>/', views.process_payment, name='process_payment'),
    path('view_payments/<int:session_id>/', views.view_payments, name='view_payments'),

    path('view_notifications/', views.view_notifications, name='view_notifications'),
    path('mark_notification_read/<int:notification_id>/', views.mark_notification_read, name='mark_notification_read'),
    path('mark_all_notifications_read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    
    path('chats/', views.chat_list, name='chat_list'),
    path('chat/<int:other_user_id>/', views.chat_room, name='chat_room'),
    path('chat/<int:other_user_id>/messages/', views.get_new_messages, name='get_new_messages'),


    path('view-my-payments/', views.view_my_payments, name='view_my_payments'),
    path('view-my-sessions/', views.view_my_sessions, name='view_my_sessions'),
    path('view-my-feedbacks/', views.view_my_feedbacks, name='view_my_feedbacks'),
]
