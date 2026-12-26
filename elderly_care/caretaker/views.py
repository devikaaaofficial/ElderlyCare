from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from family_member.models import *
from .forms import *
from django.db.models import Sum, Q
from datetime import datetime, timedelta, time
from django.http import JsonResponse
import json
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from user_app.models import users


# Create your views here.
@login_required
def caretaker_view_report(request, id):
    reports = Health_Report.objects.filter(user_id=id).order_by('-created_at')
    if not reports:
        messages.error(request, "No report found for this user.", extra_tags='log')
        return redirect('user_bookings')
    return render(request, 'caretaker/view_report.html', {'reports': reports})

@login_required
def view_user_bookings(request):
    user = request.user
    bookings = Book.objects.filter(caregiver_id=user)

    # Status filtering
    status = request.GET.get('status')
    if status and status != 'all':
        bookings = bookings.filter(a_status=status)

    # Date filtering
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if start_date and end_date:
        try:
            bookings = bookings.filter(created_at__date__range=[start_date, end_date])
        except ValueError:
            messages.error(request, "Invalid date format", extra_tags='log')
    elif start_date:
        try:
            bookings = bookings.filter(created_at__date__gte=start_date)
        except ValueError:
            messages.error(request, "Invalid start date", extra_tags='log')
    elif end_date:
        try:
            bookings = bookings.filter(created_at__date__lte=end_date)
        except ValueError:
            messages.error(request, "Invalid end date", extra_tags='log')
    
    # Order by latest first
    bookings = bookings.order_by('-created_at')

    if not bookings.exists():
        messages.info(request, "No bookings found with the selected filters.", extra_tags='log')
    
    # Get unique status values for filter dropdown
    status_choices = Book.objects.filter(caregiver_id=user).values_list('a_status', flat=True).distinct()
    
    return render(request, 'caretaker/user_bookings.html', {
        'bookings': bookings,
        'status_choices': status_choices,
        'current_status': status,
        'start_date': start_date,
        'end_date': end_date
    })

@login_required
def update_booking_status(request, booking_id):
    booking = get_object_or_404(Book, id=booking_id)
    if request.method == 'POST':
        a_status = request.POST.get('a_status')
        if a_status in ['Accepted', 'Rejected']:
            booking.a_status = a_status
            booking.responsed_at = timezone.now()
            booking.save()

            if a_status == 'Accepted':
                # Update caretaker availability to false
                caretaker = booking.caregiver_id
                caretaker.is_available = False
                caretaker.save()

            subject = 'Booking Status Updated'
            message = f"Dear {booking.user_id.username},\n\nYour booking has been {a_status} by {caretaker.username}.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
            email_from = settings.EMAIL_HOST_USER
            recepient_list = [booking.user_id.email]
            send_mail(subject, message, email_from, recepient_list)

            subject = 'Booking Status Updated'
            message = f"Dear {caretaker.username},\n\nYour booking has been {a_status} by {booking.user_id.username}.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
            email_from = settings.EMAIL_HOST_USER
            recepient_list = [caretaker.email]
            send_mail(subject, message, email_from, recepient_list)
                
            messages.success(request, f"Booking status updated to {a_status} successfully.", extra_tags='log')
        else:
            messages.error(request, "Invalid status selected.", extra_tags='log')
    return redirect('user_bookings')

@login_required
def booking_details(request, booking_id):
    booking = get_object_or_404(Book, id=booking_id)
    reports = Health_Report.objects.filter(user_id=booking.user_id).order_by('-created_at')
    feedbacks = Feedback.objects.filter(booking_id=booking)
    return render(request, 'caretaker/booking_details.html', {
        'booking': booking,
        'reports': reports,
        'feedbacks': feedbacks
    })

@login_required
def view_user_feedback(request, id):
    bookings = Book.objects.filter(caregiver_id=id).order_by('-created_at')
    if not bookings:
        messages.error(request, "No booking found for this user.", extra_tags='log')
        return redirect('user_bookings')
    
    feedbacks = Feedback.objects.filter(booking_id__in=bookings).select_related('user_id', 'booking_id')
    if not feedbacks.exists():
        messages.error(request, "No feedback found for this user.", extra_tags='log')
        return redirect('user_bookings')
    return render(request, 'caretaker/user_feedback.html', {'feedbacks': feedbacks, 'bookings': bookings})

def view_user_session_feedback(request, session_id):
    session = get_object_or_404(CareSession, id=session_id)
    feedback = SessionFeedback.objects.filter(session_id=session)
    return render(request, 'caretaker/user_feedback.html', {'feedback': feedback})

def view_user_sessions(request, booking_id):
    booking = get_object_or_404(Book, id=booking_id)
    sessions = CareSession.objects.filter(booking_id=booking)
    if not sessions:
        messages.error(request, "No sessions found for this booking.", extra_tags='log')
        return redirect('user_bookings')
    
    # Get the booking object
    booking = get_object_or_404(Book, id=booking_id)

    # Get feedbacks for the booking
    feedbacks = SessionFeedback.objects.filter(session_id__in=sessions)
    
    # Get payments for the sessions     
    payments = Payment.objects.filter(session_id__in=sessions)
    
    return render(request, 'caretaker/view_sessions.html', {
        'sessions': sessions,
        'feedbacks': feedbacks,
        'payments': payments,
        'booking': booking
    })

def update_session_status(request, session_id):
    session = get_object_or_404(CareSession, id=session_id)
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in ['Confirmed', 'Rejected', 'In Progress', 'Completed']:
            session.status = status
            session.save()  

            subject = 'Session Status Updated'
            message = f"Dear {session.booking.user_id.username},\n\nYour session has been {status} by {session.booking.caregiver_id.username}.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
            email_from = settings.EMAIL_HOST_USER
            recepient_list = [session.booking.user_id.email]
            send_mail(subject, message, email_from, recepient_list)

            subject = 'Session Status Updated'
            message = f"Dear {session.booking.caregiver_id.username},\n\nYour session with {session.booking.user_id.username} has been {status}.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
            email_from = settings.EMAIL_HOST_USER
            recepient_list = [session.booking.caregiver_id.email]
            send_mail(subject, message, email_from, recepient_list)

            messages.success(request, f"Session status updated to {status} successfully.", extra_tags='log')
        else:
            messages.error(request, "Invalid status selected.", extra_tags='log')
    return redirect('view_user_sessions', session.booking.id)

def add_session_payment(request, session_id):
    session = get_object_or_404(CareSession, id=session_id)
    if request.method == 'POST':
        amount = request.POST.get('amount')
        payment = Payment(session=session, amount=amount)
        payment.save()
        messages.success(request, "Session payment added successfully.", extra_tags='log')
    return redirect('view_user_sessions', session.booking.id)

def view_session_payments(request, session_id):
    session = get_object_or_404(CareSession, id=session_id)
    payments = Payment.objects.filter(session=session)
    return render(request, 'caretaker/view_payments.html', {'payments': payments})


def view_all_payments(request):
    # Get all bookings for the current caregiver
    bookings = Book.objects.filter(caregiver_id=request.user)
    # Get all sessions for these bookings
    sessions = CareSession.objects.filter(booking_id__in=bookings)
    # Get all payments for these sessions
    payments = Payment.objects.filter(session__in=sessions).order_by('-created_at')
    return render(request, 'caretaker/view_all_payments.html', {'payments': payments})

def view_all_sessions(request):
    # Get all bookings for the current caregiver
    bookings = Book.objects.filter(caregiver_id=request.user)
    # Get all sessions for these bookings
    sessions = CareSession.objects.filter(booking_id__in=bookings).order_by('-start_time')
    return render(request, 'caretaker/view_all_sessions.html', {'sessions': sessions})

def view_all_feedbacks(request):
    # Get all bookings for the current caregiver
    bookings = Book.objects.filter(caregiver_id=request.user)
    # Get all sessions for these bookings
    sessions = CareSession.objects.filter(booking_id__in=bookings)
    # Get all feedbacks for these sessions
    feedbacks = SessionFeedback.objects.filter(session_id__in=sessions).order_by('-created_at')
    return render(request, 'caretaker/view_all_feedbacks.html', {'feedbacks': feedbacks})


def update_availability(request):
    if request.method == 'POST':
        try:
            availability = request.POST.get('availability')
            if not availability:
                return JsonResponse({
                    'success': False,
                    'message': 'Please select an availability option'
                }, status=400)

            if availability in ['full_time', 'part_time', 'morning', 'evening', 'weekends']:
                user = request.user
                user.availability = availability
                user.save()
                return JsonResponse({
                    'success': True,
                    'message': 'Availability updated successfully'
                })
            else:
                return JsonResponse({
                    'success': False,
                    'message': 'Invalid availability option selected'
                }, status=400)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': str(e) if str(e) else 'An error occurred while updating availability'
            }, status=500)
    
    return JsonResponse({
        'success': False,
        'message': 'Invalid request method'
    }, status=405)

