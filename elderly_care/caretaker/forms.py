from django import forms
from family_member.models import *
from user_app.models import users
from django.utils import timezone

class BookingResponseForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['a_status']
        widgets = {
            'a_status': forms.Select(choices=[
                ('Accepted', 'Accept'),
                ('Rejected', 'Reject'),
                ('Completed', 'Complete')
            ], attrs={'class': 'form-control'})
        }

