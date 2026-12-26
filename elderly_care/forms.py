from django import forms
from .models import *
from django.contrib.auth.forms import PasswordChangeForm
from django.core.exceptions import ValidationError

#Register Form
class RegisterForm(forms.ModelForm):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other')
    ]

    first_name = forms.CharField(max_length=100,label='First Name')
    last_name = forms.CharField(max_length=100,label='Last Name')
    email = forms.EmailField(label='Email')
    phone = forms.CharField(max_length=20,label='Phone')
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'placeholder': 'Date of Birth'
        }),
        label='Date of Birth'
    )
    gender = forms.ChoiceField(choices=GENDER_CHOICES,label='Gender')
    emergency_contact_name = forms.CharField(max_length=100,label='Emergency Contact Name')
    emergency_contact_phone = forms.CharField(max_length=20,label='Emergency Contact Phone')
    medical_conditions = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False,label='Medical Conditions')
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}),label='Address')
    place = forms.CharField(max_length=100,label='Place')
    password = forms.CharField(widget=forms.PasswordInput,label='Password')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Confirm Password')

    class Meta:
        model = users
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'date_of_birth', 
                 'gender', 'emergency_contact_name', 'emergency_contact_phone', 
                 'medical_conditions', 'address', 'image','password','place']
        help_texts = {
            'username': None,
            'medical_conditions': 'Please list any medical conditions or allergies',
        }
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'password': forms.PasswordInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({
                'class': 'form-control',
                'placeholder': self.fields[field].label
            })

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data

class CaretakerRegisterForm(forms.ModelForm):
    GENDER_CHOICES = [
        ('', 'Select Gender'),
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other')
    ]
    
    EXPERIENCE_CHOICES = [
        ('', 'Select Experience'),
        ('0-1', '0-1 years'),
        ('1-3', '1-3 years'),
        ('3-5', '3-5 years'),
        ('5+', '5+ years')
    ]

    SKILLS_CHOICES = [
        ('', 'Select Skill'),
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

    AVAILABILITY_CHOICES = [
        ('', 'Select Availability'),
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('morning', 'Morning Shift'),
        ('evening', 'Evening Shift'),
        ('weekends', 'Weekends Only')
    ]
    
    first_name = forms.CharField(max_length=100,label='First Name')
    last_name = forms.CharField(max_length=100,label='Last Name')
    email = forms.EmailField(label='Email')
    phone = forms.CharField(max_length=20,label='Phone')
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'placeholder': 'Date of Birth'
        }),
        label='Date of Birth'
    )
    gender = forms.ChoiceField(choices=GENDER_CHOICES,label='Gender')
    experience = forms.ChoiceField(
        choices=EXPERIENCE_CHOICES,
        label='Experience',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'placeholder': 'Select Experience'
        })
    )
    skills = forms.ChoiceField(
        choices=SKILLS_CHOICES,
        label='Skills',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'placeholder': 'Select Skills'
        })
    )
    certification = forms.FileField(required=True,label='Certification')
    availability = forms.ChoiceField(
        choices=AVAILABILITY_CHOICES,
        label='Availability',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'placeholder': 'Select Availability'
        })
    )
    address = forms.CharField(widget=forms.TextInput(),label='Address')
    place = forms.CharField(max_length=100,label='Place')
    password = forms.CharField(widget=forms.PasswordInput,label='Password')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Confirm Password')

    class Meta:
        model = users
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'date_of_birth', 
                 'gender', 'experience', 'certification','availability', 'address', 'image','place','skills']
        help_texts = {
            'username': None,
        }
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({
                'class': 'form-control',
                'placeholder': self.fields[field].label
            })

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data



#Profile Form
class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=100, label='First Name')
    last_name = forms.CharField(max_length=100, label='Last Name')
    email = forms.EmailField(label='Email')
    phone = forms.CharField(max_length=20, label='Phone')
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'placeholder': 'Date of Birth'
        }),
        label='Date of Birth'
    )
    gender = forms.ChoiceField(choices=RegisterForm.GENDER_CHOICES, label='Gender')
    emergency_contact_name = forms.CharField(max_length=100, label='Emergency Contact Name')
    emergency_contact_phone = forms.CharField(max_length=20, label='Emergency Contact Phone')
    medical_conditions = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3}), 
        required=False,
        label='Medical Conditions'
    )
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), label='Address')
    place = forms.CharField(max_length=100,label='Place')
    class Meta:
        model = users
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 
                 'date_of_birth', 'gender', 'emergency_contact_name', 
                 'emergency_contact_phone', 'medical_conditions', 'address', 'image','place']
        help_texts = {
            'username': None,
            'medical_conditions': 'Please list any medical conditions or allergies',
        }
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({
                'class': 'form-control',
                'placeholder': self.fields[field].label
            })


class CaretakerProfileForm(forms.ModelForm):
    EXPERIENCE_CHOICES = [
        ('', 'Select Experience'),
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
    

    AVAILABILITY_CHOICES = [
        ('', 'Select Availability'),
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('morning', 'Morning Shift'),
        ('evening', 'Evening Shift'),
        ('weekends', 'Weekends Only')
    ]

    first_name = forms.CharField(max_length=100, label='First Name')
    last_name = forms.CharField(max_length=100, label='Last Name')
    email = forms.EmailField(label='Email')
    phone = forms.CharField(max_length=20, label='Phone')
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'placeholder': 'Date of Birth'
        }),
        label='Date of Birth'
    )
    gender = forms.ChoiceField(choices=RegisterForm.GENDER_CHOICES, label='Gender')
    experience = forms.ChoiceField(
        choices=EXPERIENCE_CHOICES,
        label='Experience',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'placeholder': 'Select Experience'
        })
    )
    certification = forms.FileField(required=True, label='Certification')
    availability = forms.ChoiceField(
        choices=AVAILABILITY_CHOICES,
        label='Availability',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'placeholder': 'Select Availability'
        })
    )
    address = forms.CharField(widget=forms.TextInput(), label='Address')
    place = forms.CharField(max_length=100,label='Place')
    skills = forms.ChoiceField(
        choices=SKILLS_CHOICES,
        label='Skills',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'placeholder': 'Select Skills'
        })
    )
    class Meta:
        model = users
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 
                 'date_of_birth', 'gender', 'experience', 'certification',
                 'availability', 'address', 'image','place','skills']
        help_texts = {
            'username': None,
        }
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({
                'class': 'form-control',
                'placeholder': self.fields[field].label
            })


#Login Form
class LoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )


#Forgot Password Form
class ForgotPasswordForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        required=False,  
        widget=forms.TextInput(attrs={'class': 'form-group'}),
    )

    def clean(self):
        cleaned_data = super().clean()
        return cleaned_data


#PasswordChange Form
class PasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Old Password'}),
        label="Old Password"
    )
    new_password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'New Password'}),
        label="New Password"
    )
    new_password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm New Password'}),
        label="Confirm New Password"
    )
    
    
    @staticmethod
    def validate_password(password):
        if len(password) < 8:
            raise ValidationError("The password must be at least 8 characters long.")
        if not any(char.isdigit() for char in password):
            raise ValidationError("The password must contain at least one digit.")
        if not any(char.isalpha() for char in password):
             raise ValidationError("The password must contain at least one letter.")
        
        # Add custom validation logic here
    def clean_new_password1(self):
        new_password1 = self.cleaned_data.get('new_password1')
        self.validate_password(new_password1)
        return new_password1
       
    def clean(self):
        cleaned_data = super().clean()
        old_password = cleaned_data.get("old_password")
        new_password1 = cleaned_data.get("new_password1")

        # Ensure the new password is different from the old password
        if old_password and new_password1 and old_password == new_password1:
            self.add_error('new_password1', "The new password must be different from the old password.")
        return cleaned_data

#User Form
class UserForm(forms.ModelForm):
    class Meta:
        model = users
        fields = ['username', 'email', 'phone']
        help_texts = {'username':None}

class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['first_name', 'last_name', 'email', 'subject', 'message']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Subject'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Your Message', 'rows': 7}),
        }
