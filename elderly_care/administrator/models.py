from django.db import models
from user_app.models import users
from family_member.models import CareSession, Payment, Book, Feedback

# Create your models here.
class Emergency(models.Model):
    created_at = models.DateTimeField(auto_created=True,null=True)
    service_name = models.CharField(max_length=200,  default='', null=True)
    location = models.CharField(max_length=200,  default='', null=True)
    description = models.TextField(null=True)
    phone = models.IntegerField(default=0,null=True)
    latitude = models.CharField(null=True,max_length=20)
    longitude = models.CharField(null=True,max_length=20)
    