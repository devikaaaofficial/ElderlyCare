from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

# Create your models here.
class users(AbstractUser):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other')
    ]
    
    EXPERIENCE_CHOICES = [
        ('0-1', '0-1 years'),
        ('1-3', '1-3 years'),
        ('3-5', '3-5 years'),
        ('5+', '5+ years')
    ]
    SKILLS_CHOICES = [
        ('Cooking', 'Cooking'),
        ('Cleaning', 'Cleaning'),
        ('Elderly Care', 'Elderly Care'),
        ('Housekeeping', 'Housekeeping'),
        ('Home Nursing', 'Home Nursing'),
        ('Body Care', 'Body Care'),
        ('Body Massage', 'Body Massage'),
        ('Wound Care', 'Wound Care'),
        ('Medication Reminder', 'Medication Reminder'),
        ('Night Care', 'Night Care'),
        ('Other', 'Other')
    ]

    phone = models.CharField(max_length=20, default='')
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True)
    user_type = models.IntegerField(default=0)
    emergency_contact_name = models.CharField(max_length=100, null=True, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, null=True, blank=True)
    medical_conditions = models.TextField(null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    image = models.ImageField(upload_to='uploads/', null=True, blank=True)
    is_approved = models.BooleanField(default=False)
    # Caretaker specific fields
    experience = models.CharField(max_length=10, choices=EXPERIENCE_CHOICES, null=True, blank=True)
    certification = models.FileField(upload_to='certifications/', null=True, blank=True)
    skills = models.CharField(max_length=100, choices=SKILLS_CHOICES, null=True, blank=True)
    availability = models.CharField(max_length=100, null=True, blank=True)
    is_available = models.BooleanField(default=True,null=True, blank=True)
    place = models.CharField(max_length=100, null=True, blank=True)
    preferences = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.username

class Contact(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.subject}"

    class Meta:
        ordering = ['-created_at']
 