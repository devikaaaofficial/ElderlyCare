from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Sum, Avg, Count
from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime, timedelta
from user_app.models import users
from .models import *
from .forms import *
from family_member.models import *

# Create your views here.

def vw_users(request):
    families = users.objects.filter(user_type=1)
    return render(request, 'user_list.html', {'users': families})


def vw_caretakers(request):
    caretakers = users.objects.filter(user_type=2, is_active=False, is_approved=False)
    return render(request, 'caretaker_list.html', {'users': caretakers})


def approve_care_giver(request, cg_id):
    try:
        care_giver = users.objects.get(id=cg_id, user_type=2)
        care_giver.is_approved = True
        care_giver.is_active = True
        care_giver.save()

        subject = 'Registration Approve Status'
        message = "You are successfully approved by the administrator.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
        email_from = settings.EMAIL_HOST_USER
        recepient_list = [care_giver.email]
        send_mail(subject,message,email_from,recepient_list)

        messages.success(request, 'Caregiver approved successfully and email sended.', extra_tags='log')
        return redirect('caretaker')
    except users.DoesNotExist:
        messages.error(request, 'Caregiver not found.', extra_tags='log')
    except Exception as e:
        messages.error(request, f'An error occurred: {str(e)}', extra_tags='log')
    return redirect('caretaker')
        
def reject_care_giver(request, cg_id):
    try:
        care_giver = users.objects.get(id=cg_id, user_type=2)
        care_giver.is_approved = False
        care_giver.is_active = False
        care_giver.save()

        subject = 'Registration Reject Status'
        message = "You are rejected by the administrator.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
        email_from = settings.EMAIL_HOST_USER
        recepient_list = [care_giver.email]
        send_mail(subject,message,email_from,recepient_list)

        messages.success(request, 'Caregiver rejected successfully and email sended.', extra_tags='log')
        return redirect('vw_caretakers')
    except users.DoesNotExist:
        messages.error(request, 'Caregiver not found.', extra_tags='log')
    except Exception as e:
        messages.error(request, f'An error occurred: {str(e)}', extra_tags='log')
    return redirect('vw_caretakers')


def vw_approved_cg(request):
    caretakers = users.objects.filter(user_type=2, is_active=True, is_approved=True)
    return render(request, 'approved_caretaker_list.html', {'users': caretakers})

def delete_user(request, user_id):
    user = users.objects.get(id=user_id)
    user.delete()
    subject = 'User Deleted'
    message = "Your account has been deleted by the administrator.\n\nPlease Register again to use our services.\n\nBest regards,\nThe Elderly Companion Team"
    email_from = settings.EMAIL_HOST_USER
    recepient_list = [user.email]
    send_mail(subject,message,email_from,recepient_list)
    return redirect('users')

def delete_caretaker(request, user_id):
    user = users.objects.get(id=user_id)
    user.delete()
    subject = 'Caregiver Deleted'
    message = "Your account has been deleted by the administrator.\n\nPlease Register again to use our services.\n\nBest regards,\nThe Elderly Companion Team"
    email_from = settings.EMAIL_HOST_USER
    recepient_list = [user.email]
    send_mail(subject,message,email_from,recepient_list)
    return redirect('caretakers')


def add_emergency(request):
    if request.method == 'POST':
        form = EmergencyServiceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Emergency service added successfully.', extra_tags='log')
            return redirect('view_emergency')
        else:
            messages.error(request, 'Failed to add emergency service.', extra_tags='log')
    else:
        form = EmergencyServiceForm()
    return render(request, 'add_emergency.html', {'form': form})

def view_emergency(request):
    emergencies = Emergency.objects.all()
    return render(request, 'view_emergency.html', {'emergencies': emergencies})

def edit_emergency(request, emergency_id):
    if request.method == 'POST':
        form = EmergencyServiceForm(request.POST, instance=emergency)
        if form.is_valid():
            form.save()
            messages.success(request, 'Emergency service updated successfully.', extra_tags='log')
            return redirect('view_emergency')
        else:
            messages.error(request, 'Failed to update emergency service.', extra_tags='log')
    else:
        emergency = Emergency.objects.get(id=emergency_id)
        form = EmergencyServiceForm(instance=emergency)
    return render(request, 'add_emergency.html', {'form': form})
            
def delete_emergency(request, emergency_id):
    emergency = Emergency.objects.get(id=emergency_id)
    emergency.delete()
    messages.success(request, 'Emergency service deleted successfully.', extra_tags='log')
    return redirect('view_emergency')

def manage_users(request):
    users_list = users.objects.all().order_by('-date_joined')
    return render(request, 'admin/manage_users.html', {'users': users_list})

def user_details(request, user_id):
    user = get_object_or_404(users, id=user_id)
    if user.user_type == 2:  # Caregiver
        performance = CaregiverPerformance.objects.get_or_create(caregiver=user)[0]
        performance.update_performance()
        return render(request, 'admin/user_details.html', {
            'user': user,
            'performance': performance
        })
    return render(request, 'admin/user_details.html', {'user': user})


def all_feedbacks(request):
    feedbacks = Feedback.objects.all()
    
    # Get filter parameters
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    caregiver = request.GET.get('caregiver')
    user = request.GET.get('user')
    rating = request.GET.get('rating')
    
    if start_date and end_date:
        feedbacks = feedbacks.filter(created_at__date__range=[start_date, end_date])
    if caregiver:
        feedbacks = feedbacks.filter(booking_id__caregiver_id__username__icontains=caregiver)
    if user:
        feedbacks = feedbacks.filter(user_id__username__icontains=user)
    if rating:
        feedbacks = feedbacks.filter(rating=rating)
    
    # Get unique caregivers and users for filter dropdowns
    caregivers = users.objects.filter(user_type=2).values('username').distinct()
    users_list = users.objects.filter(user_type=1).values('username').distinct()
    
    feedbacks = feedbacks.order_by('-created_at')

    total_feedbacks = feedbacks.count()
    total_rating = feedbacks.aggregate(total_rating=Sum('rating'))['total_rating'] or 0
    average_rating = total_rating / total_feedbacks if total_feedbacks > 0 else 0
    positive_feedbacks = feedbacks.filter(rating__gte=4).count() / total_feedbacks * 100 if total_feedbacks > 0 else 0
    
    context = {
        'feedbacks': feedbacks,
        'caregivers': caregivers,
        'users_list': users_list,
        'current_filters': {
            'start_date': start_date,
            'end_date': end_date,
            'caregiver': caregiver,
            'user': user,
            'rating': rating
        },
        'total_feedbacks': total_feedbacks,
        'total_rating': total_rating,
        'average_rating': average_rating,
        'positive_feedbacks': positive_feedbacks
    }
    return render(request, 'all_feedbacks.html', context)


def all_payments(request):
    payments = Payment.objects.all()
    
    # Get filter parameters
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    caregiver = request.GET.get('caregiver')
    status = request.GET.get('status')
    min_amount = request.GET.get('min_amount')
    max_amount = request.GET.get('max_amount')
    
    if start_date and end_date:
        payments = payments.filter(created_at__date__range=[start_date, end_date])
    if caregiver:
        payments = payments.filter(session__booking__caregiver_id__username__icontains=caregiver)
    if status:
        payments = payments.filter(status=status)
    if min_amount:
        payments = payments.filter(amount__gte=min_amount)
    if max_amount:
        payments = payments.filter(amount__lte=max_amount)
    
    # Get unique caregivers and status choices for filter dropdowns
    caregivers = users.objects.filter(user_type=2).values('username').distinct()
    status_choices = Payment.objects.values_list('status', flat=True).distinct()

    total_revenue = payments.aggregate(total_revenue=Sum('amount'))['total_revenue'] or 0
    total_transactions = payments.count()
    average_transaction_amount = total_revenue / total_transactions if total_transactions > 0 else 0

    
    payments = payments.order_by('-created_at')
    
    context = {
        'payments': payments,
        'caregivers': caregivers,
        'status_choices': status_choices,
        'current_filters': {
            'start_date': start_date,
            'end_date': end_date,
            'caregiver': caregiver,
            'status': status,
            'min_amount': min_amount,
            'max_amount': max_amount
        },
        'total_revenue': total_revenue,
        'total_transactions': total_transactions,
        'average_transaction_amount': average_transaction_amount
    }
    return render(request, 'all_payments.html', context)

def all_sessions(request):
    sessions = CareSession.objects.all()
    
    # Get filter parameters
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    caregiver = request.GET.get('caregiver')
    status = request.GET.get('status')
    
    if start_date and end_date:
        sessions = sessions.filter(start_time__date__range=[start_date, end_date])
    if caregiver:
        sessions = sessions.filter(booking__caregiver_id__username__icontains=caregiver)
    if status:
        sessions = sessions.filter(status=status)
    
    # Get unique caregivers and status choices for filter dropdowns
    caregivers = users.objects.filter(user_type=2).values('username').distinct()
    status_choices = CareSession.objects.values_list('status', flat=True).distinct()

    completed_sessions = sessions.filter(status='Completed').count()
    
    # Calculate average duration
    avg_duration = sessions.aggregate(
        avg_duration=Avg(
            models.F('end_time') - models.F('start_time')
        )
    )['avg_duration']
    
    # Convert timedelta to hours
    if avg_duration:
        avg_duration = avg_duration.total_seconds() / 3600  # Convert seconds to hours
    else:
        avg_duration = 0

    feedbacks = SessionFeedback.objects.filter(session_id__in=sessions)
    sessions = sessions.order_by('-start_time')
    
    context = {
        'sessions': sessions,
        'feedbacks': feedbacks,
        'completed_sessions': completed_sessions,
        'avg_duration': avg_duration,
        'caregivers': caregivers,
        'status_choices': status_choices,
        'current_filters': {
            'start_date': start_date,
            'end_date': end_date,
            'caregiver': caregiver,
            'status': status
        }
    }
    return render(request, 'all_sessions.html', context)

def all_bookings(request):
    bookings = Book.objects.all()
    
    # Get filter parameters
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    caregiver = request.GET.get('caregiver')
    status = request.GET.get('status')
    
    if start_date and end_date:
        bookings = bookings.filter(created_at__date__range=[start_date, end_date])
    if caregiver:
        bookings = bookings.filter(caregiver_id__username__icontains=caregiver)
    if status:
        bookings = bookings.filter(a_status=status)
    
    # Get unique caregivers and status choices for filter dropdowns
    caregivers = users.objects.filter(user_type=2).values('username').distinct()
    status_choices = Book.objects.values_list('a_status', flat=True).distinct()
    
    # Get caregiver statistics
    caregiver_stats = Book.objects.values('caregiver_id__username')\
        .annotate(total_bookings=Count('id'))\
        .order_by('-total_bookings')
    
    bookings = bookings.order_by('-created_at')
    
    context = {
        'bookings': bookings,
        'caregivers': caregivers,
        'status_choices': status_choices,
        'caregiver_stats': caregiver_stats,
        'current_filters': {
            'start_date': start_date,
            'end_date': end_date,
            'caregiver': caregiver,
            'status': status
        }
    }
    return render(request, 'all_bookings.html', context)


def dashboard(request):
    # Get total counts
    total_users = users.objects.filter(user_type=1).count()
    total_caregivers = users.objects.filter(user_type=2).count()
    total_bookings = Book.objects.count()
    total_sessions = CareSession.objects.count()
    total_feedbacks = Feedback.objects.count()
    total_payments = Payment.objects.aggregate(total=Sum('amount'))['total'] or 0

    # Get recent bookings (last 5)
    recent_bookings = Book.objects.select_related('user_id', 'caregiver_id')\
        .order_by('-created_at')[:5]

    # Get recent feedbacks (last 5)
    recent_feedbacks = Feedback.objects.select_related('user_id', 'booking_id__caregiver_id')\
        .order_by('-created_at')[:5]

    context = {
        'total_users': total_users,
        'total_caregivers': total_caregivers,
        'total_bookings': total_bookings,
        'total_sessions': total_sessions,
        'total_feedbacks': total_feedbacks,
        'total_payments': total_payments,
        'recent_bookings': recent_bookings,
        'recent_feedbacks': recent_feedbacks,
    }
    return render(request, 'dashboard.html', context)