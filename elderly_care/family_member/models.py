from django.db import models
from user_app.models import *
from django.utils import timezone
# Create your models here.


class Health_Report(models.Model):
    user_id = models.ForeignKey(users, on_delete=models.CASCADE, related_name='report', null=True)
    report = models.FileField(null=True,upload_to='uploads/')
    bp = models.CharField(max_length=255, null=True)
    sugar = models.CharField(max_length=255, null=True)
    cholestrol = models.CharField(max_length=255, null=True)
    heart_rate = models.CharField(max_length=255, null=True)
    weight = models.CharField(max_length=255, null=True)
    height = models.CharField(max_length=255, null=True)
    bmi = models.FloatField(null=True)
    health_status = models.CharField(max_length=50, null=True) 
    created_at = models.DateTimeField(auto_now_add=True)



class Book(models.Model):
    caregiver_id = models.ForeignKey(users, on_delete=models.CASCADE, related_name='book_caretaker', null=True)
    user_id = models.ForeignKey(users, on_delete=models.CASCADE, related_name='book', null=True)
    f_status = models.CharField(max_length=255, default="Not Feedbacked")
    a_status = models.CharField(max_length=255, default="Pending")
    created_at = models.DateTimeField(null=True)
    responsed_at = models.DateTimeField(null=True)
    
 
class Feedback(models.Model):
    booking_id = models.OneToOneField(Book, on_delete=models.CASCADE, null=True)
    user_id = models.ForeignKey(users, on_delete=models.CASCADE, null=True)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], default=0)  # Ratings from 1 to 5
    comments = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(null=True)
 

class CareSession(models.Model):
    STATUS_CHOICES = [
        ('Scheduled', 'Scheduled'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]
    
    booking = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='sessions')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Scheduled')
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    f_status = models.CharField(max_length=255, default="Not Feedbacked")

    def is_upcoming(self):
        return self.start_time > timezone.now() and self.status == 'Scheduled'

    def is_ongoing(self):
        return self.start_time <= timezone.now() <= self.end_time and self.status == 'In Progress'



class SessionFeedback(models.Model):
    session_id = models.OneToOneField(CareSession, on_delete=models.CASCADE, null=True)
    user_id = models.ForeignKey(users, on_delete=models.CASCADE, null=True)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], default=0)  # Ratings from 1 to 5
    comments = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(null=True)
    
    
class Payment(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Completed', 'Completed'),
        ('Failed', 'Failed'),
        ('Refunded', 'Refunded'),
    ]
    
    session = models.ForeignKey(CareSession, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    payment_method = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(null=True)

class Notification(models.Model):
    TYPE_CHOICES = [
        ('Session', 'Session'),
        ('Payment', 'Payment'),
        ('System', 'System'),
    ]
    
    user = models.ForeignKey(users, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=100)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def mark_as_read(self):
        self.is_read = True
        self.save()
    

class ChatMessage(models.Model):
    sender = models.ForeignKey(users, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(users, on_delete=models.CASCADE, related_name='received_messages')
    message = models.TextField()
    attachment = models.FileField(upload_to='chat_attachments/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f'Message from {self.sender.username} to {self.receiver.username}'
    
