from django import forms
from user_app.models import *
from .models import *
from django.utils import timezone

class HealthReportForm(forms.ModelForm):
    class Meta:
        model = Health_Report
        fields = ['report', 'bp', 'sugar', 'cholestrol', 'heart_rate', 'weight', 'height']
        

class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['rating', 'comments']

    def __init__(self, *args, **kwargs):
        super(FeedbackForm, self).__init__(*args, **kwargs)
        self.fields['rating'].widget.attrs.update({'class': 'form-control'})
        self.fields['comments'].widget.attrs.update({'class': 'form-control'})
class SessionFeedbackForm(forms.ModelForm):
    class Meta:
        model = SessionFeedback
        fields = ['rating', 'comments']

    def __init__(self, *args, **kwargs):
        super(SessionFeedbackForm, self).__init__(*args, **kwargs)
        self.fields['rating'].widget.attrs.update({'class': 'form-control'})
        self.fields['comments'].widget.attrs.update({'class': 'form-control'})

class CareSessionForm(forms.ModelForm):
    class Meta:
        model = CareSession
        fields = ['start_time', 'end_time', 'notes']
        widgets = {
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if start_time and end_time:
            if start_time < timezone.now():
                raise forms.ValidationError("Start time cannot be in the past.")
            if end_time <= start_time:
                raise forms.ValidationError("End time must be after start time.")
            if (end_time - start_time).total_seconds() < 3600:  # Minimum 1 hour
                raise forms.ValidationError("Session must be at least 1 hour long.")

class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['payment_method']
        widgets = {
            'payment_method': forms.Select(choices=[
                ('Credit Card', 'Credit Card'),
                ('Debit Card', 'Debit Card'),
                ('Net Banking', 'Net Banking'),
                ('UPI', 'UPI'),
            ], attrs={'class': 'form-control'}),
        }

class ChatMessageForm(forms.ModelForm):
    class Meta:
        model = ChatMessage
        fields = ['message', 'attachment']
        widgets = {
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Type your message here...'
            }),
            'attachment': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*,.pdf,.doc,.docx'
            })
        }

