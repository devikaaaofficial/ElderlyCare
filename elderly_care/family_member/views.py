from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import *
from user_app.models import *
import datetime
from .models import *
from geopy.distance import geodesic
import geocoder
from administrator.models import *
from django.utils import timezone
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse



def add_report(request):
    if request.method == 'POST':
        owner_id = users.objects.get(id=request.user.id) 
        height = float(request.POST.get('height', 0))
        weight = float(request.POST.get('weight', 0))

        # Validate height and weight
        if height <= 0 or weight <= 0:
            return render(request, 'add_report.html', {'error': 'Height and weight must be positive values.'})
        
        # Calculate BMI
        bmi = round(weight / ((height / 100) ** 2), 2)

        # Determine health status
        if bmi < 18.5:
            health_status = "Underweight"
        elif 18.5 <= bmi < 25:
            health_status = "Healthy weight"
        elif 25 <= bmi < 30:
            health_status = "Overweight"
        elif 30 <= bmi < 35:
            health_status = "Class 1 obesity"
        elif 35 <= bmi < 40:
            health_status = "Class 2 obesity"
        else:
            health_status = "Class 3 obesity"

        form = HealthReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.user_id = owner_id
            report.created_at = datetime.datetime.today()
            report.bmi = bmi
            report.health_status = health_status
            report.save()
            messages.success(request, 'Report added successfully.', extra_tags='log')
            return redirect('view_report')
        else:
            messages.error(request, 'Failed to add report.', extra_tags='log')
    else:
        form = HealthReportForm()
    return render(request, 'add_report.html', {'form': form})

def view_report(request):
    reports = Health_Report.objects.filter(user_id=request.user)
    return render(request, 'view_report.html', {'reports': reports})

def edit_report(request, report_id):
    report = Health_Report.objects.get(id=report_id)
    if request.method == 'POST':
        form = HealthReportForm(request.POST, instance=report)
        if form.is_valid():
            form.save()
            messages.success(request, 'Report updated successfully.', extra_tags='log')
            return redirect('view_report')
        else:
            messages.error(request, 'Failed to update report.', extra_tags='log')
    else:
        form = HealthReportForm(instance=report)
    return render(request, 'add_report.html', {'form': form})

def delete_report(request, report_id):
    report = Health_Report.objects.get(id=report_id)
    report.delete()
    messages.success(request, 'Report deleted successfully.', extra_tags='log')
    return redirect('view_report')




def user_view_cg(request):
    families = users.objects.filter(user_type=2,is_approved=True).order_by('-id')
    bookings = Book.objects.filter(user_id=request.user).order_by('-created_at')
    return render(request, 'user_view_cg.html', {'families':families,'bookings':bookings})

def view_cg_profile(request, cg_id):
    cg = users.objects.get(id=cg_id)
    return render(request, 'caregiver_profile.html', {'cg':cg})

def book_cg(request, cg_id, user_id):
    cg  = users.objects.get(id=cg_id)
    user = users.objects.get(id=user_id)

    if request.method == 'GET':
        if Book.objects.filter(caregiver_id=cg, user_id=user, a_status="Booked").exists():
            messages.error(request, 'You have already booked this caregiver.', extra_tags='log')
            return render(request, 'book_cg.html',{'caregiver':cg,'user':user})
        else:
            messages.error(request, 'You have not booked this caregiver.', extra_tags='log')
            return render(request, 'book_cg.html',{'caregiver':cg,'user':user})
    
    elif request.method == 'POST':
        if Book.objects.filter(caregiver_id=cg, user_id=user, a_status="Booked").exists():
            messages.error(request, 'You have already booked this caregiver.', extra_tags='log')
            return render(request, 'book_cg.html',{'caregiver':cg,'user':user})
        else:
            booking = Book.objects.create(
                caregiver_id=cg,
                user_id=user,
                a_status="Booked",
                created_at=datetime.datetime.today()

            )
            subject = 'Booking Request'
            message = f"Dear {cg.username},\n\nYou have a new booking request from {user.username}.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
            email_from = settings.EMAIL_HOST_USER
            recepient_list = [cg.email]
            send_mail(subject, message, email_from, recepient_list)
            messages.success(request, 'Booking request sent successfully.', extra_tags='log')
            return redirect('user_view_cg')
    else:
        return render(request, 'book_cg.html',{'caregiver':cg,'user':user})
    
def view_booking(request,caregiver_id):
    caregiver = users.objects.get(id=caregiver_id)
    bookings = Book.objects.filter(caregiver_id=caregiver,user_id=request.user).order_by('-created_at')
    return render(request, 'view_booking.html', {'bookings': bookings})
    
def view_all_booking(request):
    bookings = Book.objects.filter(user_id=request.user)
    
    # Apply status filter if provided
    status = request.GET.get('status')
    if status:
        bookings = bookings.filter(a_status=status)
    
    # Apply date range filter if provided
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if start_date:
        bookings = bookings.filter(created_at__gte=start_date)
    if end_date:
        bookings = bookings.filter(created_at__lte=end_date)
    
    # Order by latest first
    bookings = bookings.order_by('-created_at')
    
    return render(request, 'view_booking.html', {'bookings': bookings})


def add_feedback(request, booking_id):
    booking = Book.objects.get(id=booking_id)
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feed = form.save(commit=False)
            feed.booking_id = booking
            feed.user_id = request.user
            feed.created_at = datetime.datetime.today()
            feed.save()
            booking.f_status = "Feedbacked"
            booking.save()
            subject = 'Feedback Added'
            message = f"Dear {booking.caregiver_id.username},\n\nYou have a new feedback from {request.user.username}.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
            email_from = settings.EMAIL_HOST_USER
            recepient_list = [booking.caregiver_id.email]
            send_mail(subject, message, email_from, recepient_list)

            subject = 'Feedback Added'
            message = f"Dear {request.user.username}, \n\n Thank you for your feedback. We will take it into consideration and improve our services.\n\nBest regards,\nThe Elderly Companion Team"
            email_from = settings.EMAIL_HOST_USER
            recepient_list = [request.user.email]
            send_mail(subject, message, email_from, recepient_list)
            messages.success(request, 'Feedback added successfully.', extra_tags='log')
            return redirect('user_booking_details', booking_id=booking_id)
        else:
            messages.error(request, 'Failed to add feedback.', extra_tags='log')
    else:
        form = FeedbackForm()
    return render(request, 'add_feedback.html', {'form': form})

def view_feedback(request, booking_id):
    feedback = Feedback.objects.filter(booking_id=booking_id)
    return render(request, 'view_feedback.html', {'feedback': feedback})

def add_session_feedback(request, session_id):
    session = CareSession.objects.get(id=session_id)
    if request.method == 'POST':
        form = SessionFeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.session_id = session
            feedback.user_id = request.user
            feedback.created_at = datetime.datetime.today()
            feedback.save()
            session.f_status = "Feedbacked"
            session.save()

            subject = 'Session Feedback Added'
            message = f"Dear {session.booking.caregiver_id.username},\n\nYou have a new session feedback from {request.user.username}.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
            email_from = settings.EMAIL_HOST_USER
            recepient_list = [session.booking.caregiver_id.email]
            send_mail(subject, message, email_from, recepient_list)

            subject = 'Session Feedback Added'
            message = f"Dear {request.user.username}, \n\n Thank you for your feedback. We will take it into consideration and improve our services.\n\nBest regards,\nThe Elderly Companion Team"
            email_from = settings.EMAIL_HOST_USER
            recepient_list = [request.user.email]
            send_mail(subject, message, email_from, recepient_list)

            messages.success(request, 'Session feedback added successfully.', extra_tags='log')
            return redirect('view_sessions',session_id=session_id)
        else:
            messages.error(request, 'Failed to add session feedback.', extra_tags='log')    
    else:
        form = SessionFeedbackForm()
    return render(request, 'add_session_feedback.html', {'form': form})

def view_session_feedback(request, session_id):
    session = get_object_or_404(CareSession, id=session_id)
    feedback = SessionFeedback.objects.filter(session_id=session)
    return render(request, 'view_session_feedback.html', {
        'feedback': feedback,
        'session': session
    })
    
def user_view_emergency(request):
    emergencies = Emergency.objects.all()
    g = geocoder.ip('me')
    if g.latlng:
        user_coords = tuple(g.latlng)
    else:
        user_coords = (0, 0)
    emergency_list = []
    for emergency in emergencies:
        if emergency.latitude and emergency.longitude:
            emergency_coords = (float(emergency.latitude), float(emergency.longitude))
            distance = geodesic(user_coords, emergency_coords).km
        else:
            distance = float('inf')
        emergency_data = {
            'id': emergency.id,
            'service_name': emergency.service_name,
            'location': emergency.location,
            'description': emergency.description,
            'phone': emergency.phone,
            'distance': round(distance, 2)
        }
        emergency_list.append(emergency_data)
    sorted_emergency_list = sorted(emergency_list, key=lambda x: x['distance'])
    return render(request, 'user_view_emergency.html', {'emergencies': sorted_emergency_list})

def cancel_booking(request, booking_id):
    booking = Book.objects.get(id=booking_id)
    if booking.a_status == 'Booked':
        booking.delete()
        subject = 'Booking Cancelled'
        message = f"Dear {booking.caregiver_id.username},\n\nYour booking has been cancelled by {request.user.username}.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
        email_from = settings.EMAIL_HOST_USER
        recepient_list = [booking.caregiver_id.email]
        send_mail(subject, message, email_from, recepient_list)

        subject = 'Booking Cancelled'
        message = f"Dear {request.user.username},\n\n You have cancelled your booking with {booking.caregiver_id.username}.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
        email_from = settings.EMAIL_HOST_USER
        recepient_list = [request.user.email]
        send_mail(subject, message, email_from, recepient_list)

        messages.success(request, 'Booking cancelled successfully.', extra_tags='log')
    else:
        messages.error(request, 'Cannot cancel an approved booking.', extra_tags='log')
    return redirect('view_all_booking')

def schedule_session(request, booking_id):
    booking = get_object_or_404(Book, id=booking_id)
    
    if request.method == 'POST':
        form = CareSessionForm(request.POST)
        if form.is_valid():
            session = form.save(commit=False)
            session.booking = booking
            session.save()
            
            # Create notification
            Notification.objects.create(
                user=booking.user_id,
                title='New Care Session Scheduled',
                message=f'A new care session has been scheduled with {booking.caregiver_id.username} from {session.start_time} to {session.end_time}.',
                notification_type='Session'
            )

            subject = 'Care Session Scheduled'
            message = f"Dear {booking.caregiver_id.username},\n\nYou have a new care session scheduled with {request.user.username} from {session.start_time} to {session.end_time}.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
            email_from = settings.EMAIL_HOST_USER
            recepient_list = [booking.caregiver_id.email]
            send_mail(subject, message, email_from, recepient_list)

            subject = 'Care Session Scheduled'
            message = f"Dear {request.user.username},\n\n You have a new care session scheduled with {booking.caregiver_id.username} from {session.start_time} to {session.end_time}.\n\nThank you for booking with us.\n\nBest regards,\nThe Elderly Companion Team"
            email_from = settings.EMAIL_HOST_USER
            recepient_list = [request.user.email]
            send_mail(subject, message, email_from, recepient_list)
            
            messages.success(request, 'Session scheduled successfully.', extra_tags='log')
            return redirect('view_sessions')
    else:
        form = CareSessionForm()
    
    return render(request, 'schedule_session.html', {'form': form, 'booking': booking})

def view_sessions(request, session_id):
    session = get_object_or_404(CareSession, id=session_id)
    return render(request, 'user_view_sessions.html', {'session': session})

def process_payment(request, session_id):
    # Get the session object
    session = get_object_or_404(CareSession, id=session_id)

    # Get or create payment object
    payment = Payment.objects.filter(session=session).first()
    amount = payment.amount if payment else 0
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        
        if payment:
            # Update existing payment record
            payment.payment_method = payment_method
            payment.status = 'Completed'
            payment.updated_at = timezone.now()
            payment.save()
        else:
            # Create new payment record if none exists
            payment = Payment.objects.create(
                session=session,
                amount=amount,
                status='Completed',
                payment_method=payment_method,
                updated_at=timezone.now()
            )
        
        # Update session status
        session.status = 'Completed'
        session.save()

        # Update booking status
        booking = session.booking
        booking.status = 'Completed'
        booking.save()

        # Update caretaker availability
        caretaker = session.booking.caregiver_id
        caretaker.is_available = True
        caretaker.save()
        
        # Create notification
        Notification.objects.create(
            user=session.booking.user_id,
            title='Payment Successful',
            message=f'Payment of ₹{amount} for session on {session.start_time.strftime("%B %d, %Y")} has been processed successfully.',
            notification_type='Payment'
        )

        subject = 'Payment Successful'
        message = f"Dear {session.booking.user_id.username},\n\nYour payment of ₹{amount} for session on {session.start_time.strftime("%B %d, %Y")} has been processed successfully.\n\nThank you for booking with us.\n\nBest regards,\nThe Elderly Companion Team"
        email_from = settings.EMAIL_HOST_USER
        recepient_list = [session.booking.user_id.email]
        send_mail(subject, message, email_from, recepient_list)

        subject = 'Payment Successful'
        message = f"Dear {session.booking.caregiver_id.username},\n\nYour payment of ₹{amount} for session on {session.start_time.strftime("%B %d, %Y")} has been processed successfully.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
        email_from = settings.EMAIL_HOST_USER
        recepient_list = [session.booking.caregiver_id.email]
        send_mail(subject, message, email_from, recepient_list)
        
        messages.success(request, 'Payment processed successfully.', extra_tags='log')
        return redirect('view_sessions', session_id=session.id)
    
    return render(request, 'payment.html', {
        'session': session,
        'amount': amount
    })

def view_payments(request, session_id):
    session = get_object_or_404(CareSession, id=session_id)
    payments = Payment.objects.filter(session=session).order_by('-created_at')
    return render(request, 'view_payments.html', {'payments': payments})


def cancel_session(request, session_id):
    session = get_object_or_404(CareSession, id=session_id)
    
    if session.is_upcoming():
        session.status = 'Cancelled'
        session.save()
        
        # Create notification
        Notification.objects.create(
            user=session.booking.user_id,
            title='Session Cancelled',
            message=f'The session scheduled for {session.start_time} has been cancelled.',
            notification_type='Session'
        )

        subject = 'Session Cancelled'
        message = f"Dear {session.booking.user_id.username},\n\nThe session scheduled for {session.start_time} has been cancelled.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
        email_from = settings.EMAIL_HOST_USER
        recepient_list = [session.booking.user_id.email]
        send_mail(subject, message, email_from, recepient_list)

        subject = 'Session Cancelled'
        message = f"Dear {session.booking.caregiver_id.username},\n\nThe session scheduled for {session.start_time} has been cancelled.\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
        email_from = settings.EMAIL_HOST_USER
        recepient_list = [session.booking.caregiver_id.email]
        send_mail(subject, message, email_from, recepient_list)
        
        messages.success(request, 'Session cancelled successfully.', extra_tags='log')
    else:
        messages.error(request, 'Cannot cancel a session that has already started or completed.', extra_tags='log')
    
    return redirect('view_sessions')



@login_required
def chat_list(request):
    """View to display list of chat conversations"""
    user = request.user
    # Get all unique conversations where the user is either sender or receiver
    conversations = ChatMessage.objects.filter(
        Q(sender=user) | Q(receiver=user)
    ).values('sender', 'receiver').distinct()
    
    chat_users = set()
    for conv in conversations:
        if conv['sender'] != user.id:
            chat_users.add(conv['sender'])
        if conv['receiver'] != user.id:
            chat_users.add(conv['receiver'])
    
    # Get user details for each chat
    chat_list = []
    for user_id in chat_users:
        other_user = users.objects.get(id=user_id)
        last_message = ChatMessage.objects.filter(
            (Q(sender=user) & Q(receiver=other_user)) |
            (Q(sender=other_user) & Q(receiver=user))
        ).order_by('-created_at').first()
        
        unread_count = ChatMessage.objects.filter(
            sender=other_user,
            receiver=user,
            is_read=False
        ).count()
        
        chat_list.append({
            'user': other_user,
            'last_message': last_message,
            'unread_count': unread_count
        })
    
    # Sort by last message time
    chat_list.sort(key=lambda x: x['last_message'].created_at if x['last_message'] else timezone.now(), reverse=True)
    
    return render(request, 'chat_list.html', {'chats': chat_list})

@login_required
def chat_room(request, other_user_id):
    """View for individual chat room"""
    other_user = get_object_or_404(users, id=other_user_id)
    user = request.user
    
    # Mark all messages as read
    ChatMessage.objects.filter(sender=other_user, receiver=user, is_read=False).update(is_read=True)
    
    # Get all messages between these users
    messages = ChatMessage.objects.filter(
        (Q(sender=user) & Q(receiver=other_user)) |
        (Q(sender=other_user) & Q(receiver=user))
    ).order_by('created_at')
    
    if request.method == 'POST':
        form = ChatMessageForm(request.POST, request.FILES)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = user
            message.receiver = other_user
            message.save()
            
            # Create notification for receiver
            Notification.objects.create(
                user=other_user,
                title='New Message',
                message=f'You have a new message from {user.username}',
                notification_type='Chat'
            )
            
            return redirect('chat_room', other_user_id=other_user_id)
    else:
        form = ChatMessageForm()
    
    return render(request, 'chat_room.html', {
        'other_user': other_user,
        'messages': messages,
        'form': form
    })

@login_required
def get_new_messages(request, other_user_id):
    """AJAX view to get new messages"""
    other_user = get_object_or_404(users, id=other_user_id)
    user = request.user
    
    last_message_id = request.GET.get('last_message_id')
    
    # Get new messages
    messages = ChatMessage.objects.filter(
        (Q(sender=user) & Q(receiver=other_user)) |
        (Q(sender=other_user) & Q(receiver=user))
    )
    
    if last_message_id:
        messages = messages.filter(id__gt=last_message_id)
    
    messages = messages.order_by('created_at')
    
    # Mark messages as read
    messages.filter(sender=other_user, receiver=user, is_read=False).update(is_read=True)
    
    # Format messages for JSON response
    message_list = []
    for msg in messages:
        message_list.append({
            'id': msg.id,
            'sender_id': msg.sender.id,
            'message': msg.message,
            'attachment': msg.attachment.url if msg.attachment else None,
            'created_at': msg.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'is_sender': msg.sender == user
        })
    
    return JsonResponse({'messages': message_list})

@login_required
def user_booking_details(request, booking_id):
    booking = get_object_or_404(Book, id=booking_id, user_id=request.user)
    sessions = CareSession.objects.filter(booking=booking).order_by('-start_time')
    feedback = Feedback.objects.filter(booking_id=booking).first()
    
    return render(request, 'user_booking_details.html', {
        'booking': booking,
        'sessions': sessions,
        'feedback': feedback
    })



def view_my_payments(request):
    user = request.user
    bookings = Book.objects.filter(user_id=user)
    sessions = CareSession.objects.filter(booking__in=bookings)
    payments = Payment.objects.filter(session__in=sessions)

    # Date filtering
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if start_date and end_date:
        payments = payments.filter(created_at__date__range=[start_date, end_date])
    
    payments = payments.order_by('-created_at')
    return render(request, 'view_my_payments.html', {'payments': payments})

def view_my_sessions(request):
    user = request.user
    bookings = Book.objects.filter(user_id=user)
    sessions = CareSession.objects.filter(booking__in=bookings)
    feedbacks = SessionFeedback.objects.filter(session_id__in=sessions)

    # Date filtering
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if start_date and end_date:
        sessions = sessions.filter(start_time__date__range=[start_date, end_date])
        feedbacks = feedbacks.filter(session_id__in=sessions)
    
    sessions = sessions.order_by('-start_time')
    return render(request, 'view_my_sessions.html', {'sessions': sessions, 'feedbacks': feedbacks})

def view_my_feedbacks(request):
    user = request.user
    bookings = Book.objects.filter(user_id=user)
    feedbacks = Feedback.objects.filter(booking_id__in=bookings)

    # Date filtering
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if start_date and end_date:
        feedbacks = feedbacks.filter(created_at__date__range=[start_date, end_date])
    
    feedbacks = feedbacks.order_by('-created_at')
    return render(request, 'view_my_feedbacks.html', {'feedbacks': feedbacks})




def view_notifications(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    unread_count = notifications.filter(is_read=False).count()
    return render(request, 'view_notifications.html', {
        'notifications': notifications,
        'unread_count': unread_count
    })

def mark_notification_read(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id)
    notification.mark_as_read()
    return redirect('view_notifications')

def mark_all_notifications_read(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    messages.success(request, "All notifications marked as read.")
    return redirect('view_notifications')