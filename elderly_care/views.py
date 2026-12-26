from django.contrib import messages
from django.shortcuts import render,redirect
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import auth
from django.contrib.auth import authenticate, login
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from . models import *
from . forms import *
from django.urls import reverse_lazy
import secrets
import string
import datetime
import geocoder
from geopy.distance import geodesic

# Create your views here.
def index(request):
    return render(request,'index.html')


def services(request):
    return render(request, 'services.html')

def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            email = form.cleaned_data['email']
            messages.success(request, 'Your message has been sent successfully! We will get back to you soon.')
            subject = 'Contact Form Submission'
            message = f"Name: {form.cleaned_data['name']}\nEmail: {form.cleaned_data['email']}\nSubject: {form.cleaned_data['subject']}\nMessage: {form.cleaned_data['message']}"
            email_from = settings.EMAIL_HOST_USER
            recepient_list = ['pgayathri892@gmail.com',email]
            send_mail(subject, message, email_from, recepient_list)
            return redirect('contact')
    else:
        form = ContactForm()
    
    return render(request, 'contact.html', {'form': form})

def about(request):
    return render(request, 'about.html')

#User Login
def doLogin(request):
    form = LoginForm()
    if request.method == "POST":
        user = authenticate(request,username=request.POST["username"],password=request.POST["password"] )
        if user is None:
            if not users.objects.filter(username=request.POST["username"]).exists():
                messages.error(request, f'Invalid username or password', extra_tags='log')
            registered_user = users.objects.get(username=request.POST["username"])
            if not registered_user.is_approved:
                messages.error(request, f'You cannot login until admin\'s approval.', extra_tags='log')
            return render(request,'login.html',{'form':form,'k':True})   
        else:
            login(request, user)
            data = users.objects.get(username=user)
            request.session['ut']=data.user_type
            request.session['uid']=data.id
            messages.success(request, f'Login Successfull!! Welcome {data.username}', extra_tags='log')
            return redirect('/')
    else:
        form = LoginForm()
    return render(request,'login.html',{'form':form})  


#User Logout
def logout(request):
    auth.logout(request)    
    messages.success(request, 'Logged out successfully.', extra_tags='log')            
    return redirect('/') 


#User Register
def user_register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                user = form.save(commit=False)
                user.password = make_password(form.cleaned_data['password1'])
                user.user_type = 1
                user.is_approved = True
                user.save()
                subject = 'Registration Confirmation'
                message = f"Dear {user.username},\n\nThank you for registering with us. Your account has been successfully created.\n\nPlease use the following credentials to login:\n\nUsername: {user.username}\nPassword: {form.cleaned_data['password1']}\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
                email_from = settings.EMAIL_HOST_USER
                recepient_list = [user.email]
                send_mail(subject, message, email_from, recepient_list)
                messages.success(request, 'Your registration has been successful! You can login now.')
                return redirect('/login/')
            except Exception as e:
                messages.error(request, f'An error occurred during registration: {str(e)}')
                return render(request, 'register.html', {'form': form})
        else:
            return render(request, 'register.html', {'form': form})
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


#vendor register
def caretaker_register(request):
    if request.method == 'POST':
        form = CaretakerRegisterForm(request.POST, request.FILES)
        if form.is_valid():
                email = form.cleaned_data["email"]
                if users.objects.filter(email=email).exists():
                    messages.error(request, 'Email already registered. Please log in.')
                    return redirect('/login/') # Fallback if location cannot be determined
                else:
                    user = form.save(commit=False)
                    user.user_type = 2
                    user.password = make_password(form.cleaned_data['password'])
                    user.is_approved = False
                    user.is_active = False
                    user.save()

                    subject = 'Caretaker Registration Confirmation'
                    message = f"Dear {user.username},\n\nThank you for registering with us. Your account has been successfully created.\n\nPlease use the following credentials to login after approval from admin:\n\nUsername: {user.username}\nPassword: {form.cleaned_data['password']}\n\nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
                    email_from = settings.EMAIL_HOST_USER
                    recepient_list = [user.email]
                    send_mail(subject, message, email_from, recepient_list)

                    messages.success(request, 'Caretaker Registration successful! You can login only after approval.', extra_tags='log')
                    return redirect('/login/')
        else:
            messages.error(request, 'Please correct the errors in the form.', extra_tags='log')
            print(form.errors)
    form = CaretakerRegisterForm()
    return render(request, 'caretaker_reg.html', {'form': form})
                    



#User ForgotPassword
def forgotpswd(request):
    return render(request, 'forgotpswd.html', {'user': request.user})


#User Generate Password
def generate_random_password(length=6):
    characters = string.ascii_letters + string.digits
    password = ''.join(secrets.choice(characters) for _ in range(length))
    return password


#User Reset Password
def reset_password(request):
    if request.method == "POST":
                user = users.objects.get(username=request.POST['username'])
                new_password = generate_random_password()
                user.password = make_password(new_password)
                user.save()

                subject = 'Password Reset'
                message = "your new password for Elderly Companion is: " + str(new_password) + "\nPlease change your password after login"
                email_from = settings.EMAIL_HOST_USER
                recepient_list = [user.email]  
                send_mail(subject,message,email_from,recepient_list)
    else:
        return render(request,"forgotpswd.html")
    return redirect('/login')



#User Profile
def profile(request):
    return render(request, 'profile.html', {'user': request.user})


#User Update Profile
def edit_user_profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            email = form.cleaned_data['email']
            if users.objects.filter(email=email).exclude(id=request.user.id).exists():
                form.add_error('email', 'Email already exists', extra_tags='log')
            else:
                try:
                    user = form.save(commit=False)
                    if form.cleaned_data.get('password'):
                        user.password = make_password(form.cleaned_data['password'])
                    user.save()
                    update_session_auth_hash(request, user)
                    messages.success(request, 'Profile updated successfully.', extra_tags='log')
                    return redirect('/profile')
                except Exception as e:
                    form.add_error(None, f'An error occurred while updating the profile: {e}', extra_tags='log')
        else:
            messages.error(request, 'Please correct the errors below.', extra_tags='log')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'register.html', {'form': form})

def edit_caretaker_profile(request):
    if request.method == 'POST':
        form = CaretakerProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.', extra_tags='log')
            return redirect('/profile')
        else:
            messages.error(request, 'Please correct the errors below.', extra_tags='log')
    else:
        form = CaretakerProfileForm(instance=request.user)
    return render(request, 'caretaker_reg.html', {'form': form})
            
#User Change Password
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            try:
                user = form.save()
                update_session_auth_hash(request, user)  
                subject = 'Password Changed'
                message = "your password has been changed successfully \nPlease log in to your account at your earliest convenience.\n\nBest regards,\nThe Elderly Companion Team"
                email_from = settings.EMAIL_HOST_USER
                recepient_list = [user.email]
                send_mail(subject, message, email_from, recepient_list)
                messages.success(request, 'Your password has been changed successfully.', extra_tags='log')
                return redirect('/login')
            except Exception as e:
                messages.error(request, 'An error occurred. Please try again.', extra_tags='log')
        else:
            messages.error(request, 'Please correct the error below.', extra_tags='log')
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, 'password_change_form.html', {'form': form})










