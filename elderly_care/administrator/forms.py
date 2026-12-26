from django import forms
from .models import Emergency

class EmergencyServiceForm(forms.ModelForm):
    class Meta:
        model = Emergency
        fields = ['service_name', 'location', 'description', 'phone', 'latitude', 'longitude']
        widgets = {
            'service_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter service name'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter location'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter service description', 'rows': 4}),
            'phone': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter phone number'}),
            'latitude': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter latitude'}),
            'longitude': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter longitude'}),
        }
