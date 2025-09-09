from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm, CustomAuthenticationForm
from django.contrib import messages
# for email
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import login

# celery integration
from django.http import HttpResponse
from .tasks import send_email_task
# for otp
import random
# from django.core.mail import send_mail
# from django.conf import settings
from django.contrib.auth import login
from .models import CustomUser
import pyotp


# def register_view(request):
#     if request.method == "POST":
#         form = CustomUserCreationForm(request.POST)
#         if form.is_valid():
#             user = form.save()
#             login(request, user)
#             return redirect("home")
#     else:
#         form = CustomUserCreationForm()
#     return render(request, "myapp/register.html", {"form": form})
    
# for email

# def register_view(request):
#     if request.method == "POST":
#         form = CustomUserCreationForm(request.POST)
#         if form.is_valid():
#             user = form.save()
#             login(request, user)
#             subject = "Welcome to My Website!"
#             message = f"Hi {user.email}, thank you for registering."
#             from_email = settings.EMAIL_HOST_USER   
#             recipient_list = [user.email]            

#             send_mail(subject, message, from_email, recipient_list)

#             return redirect("home")
#     else:
#         form = CustomUserCreationForm()
#     return render(request, "myapp/register.html", {"form": form})



def login_view(request):
    if request.method == "POST":
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Login successful")
            return redirect("home")
        else:
            messages.error(request, "Invalid email or password ")   
    else:
        form = CustomAuthenticationForm()

    return render(request, "myapp/login.html", {"form": form})



@login_required
def home_view(request):
    return render(request, "myapp/home.html")



@login_required
def add_more_details_view(request):
    if request.method == "POST":
        dob = request.POST.get("dob")
        aadhar = request.POST.get("aadhar")
         
        request.session['dob'] = dob
        request.session['aadhar'] = aadhar
        
        return redirect('show_profile')
    
    return render(request, "myapp/add_more_details.html")


@login_required
def show_profile_view(request):
     
    dob = request.session.get('dob', None)
    aadhar = request.session.get('aadhar', None)
    
    # message = None
    # if dob and aadhar:
         
    #     message = f"DOB: {dob}<br>AADHAR: {aadhar}"
    
    # return render(request, "myapp/show_profile.html", {"message": message})

    context = {
        "dob": dob,
        "aadhar": aadhar
    }
    return render(request, "myapp/show_profile.html", context)



def logout_view(request):
    logout(request)
    return redirect("login")



def test_email(request):
    send_email_task.delay(
        # "Hello from Celery",
        # "This is a test email",
        ["someone@example.com"]
    )
    return HttpResponse("Email task triggered!")


# for otp
 
# def generate_otp():
#     # return str(random.randint(100000, 999999))

 
def generate_otp():
    secret = pyotp.random_base32()  
    totp = pyotp.TOTP(secret, interval=300)  
    otp = totp.now()
    return otp, secret


def send_otp_email(user_email, otp):
    subject = 'Your Registration OTP'
    message = f'Your OTP for registration is: {otp}'
    email_from = settings.EMAIL_HOST_USER
    recipient_list = [user_email]
    send_mail(subject, message, email_from, recipient_list)


def register_view(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get("email")
            password = form.cleaned_data.get("password1")

            # otp = generate_otp()
            # request.session['registration_otp'] = otp
            # request.session['registration_email'] = email
            # request.session['registration_password'] = password

            # subject = "Your OTP for Registration"
            # message = f"Hi {email}, your OTP for registration is: {otp}"
            # from_email = settings.EMAIL_HOST_USER
            # recipient_list = [email]
            # send_mail(subject, message, from_email, recipient_list)

            # by pyotp
            otp, secret = generate_otp()
            request.session['registration_otp_secret'] = secret
            request.session['registration_email'] = email
            request.session['registration_password'] = password

# Email OTP send
            subject = "Your OTP for Registration"
            message = f"Hi {email}, your OTP is: {otp} (valid for 5 minutes)"
            send_mail(subject, message, settings.EMAIL_HOST_USER, [email])



            messages.success(request, "OTP sent to your email! Enter it below to complete registration.")
            return redirect("verify_otp")   
    else:
        form = CustomUserCreationForm()
    return render(request, "myapp/register.html", {"form": form})



def verify_otp_view(request):
    secret = request.session.get("registration_otp_secret")
    email = request.session.get("registration_email")
    password = request.session.get("registration_password")

    if not secret or not email or not password:
        messages.error(request, "Session expired or invalid access. Please register again.")
        return redirect("register")

    if request.method == "POST":
        input_otp = request.POST.get("otp")
        totp = pyotp.TOTP(secret, interval=300)

        if totp.verify(input_otp):
            user = CustomUser.objects.create_user(email=email, password=password)
            login(request, user)

          
            send_mail("Welcome to My Website!", f"Hi {user.email}, thank you for registering.",
                      settings.EMAIL_HOST_USER, [email])

            
            request.session.pop('registration_otp_secret', None)
            request.session.pop('registration_email', None)
            request.session.pop('registration_password', None)

            messages.success(request, "Registration successful!")
            return redirect("home")
        else:
            messages.error(request, "Invalid or expired OTP. Try again.")

    return render(request, "myapp/verify_otp.html")



# def verify_otp_view(request):
#     session_otp = request.session.get("registration_otp")
#     email = request.session.get("registration_email")
#     password = request.session.get("registration_password")

#     if not session_otp or not email or not password:
#         messages.error(request, "Session expired or invalid access. Please register again.")
#         return redirect("register")

#     if request.method == "POST":
#         input_otp = request.POST.get("otp")
#         if input_otp == session_otp:
#             user = CustomUser.objects.create_user(email=email, password=password)
#             login(request, user)

             
#             subject = "Welcome to My Website!"
#             message = f"Hi {user.email}, thank you for registering."
#             from_email = settings.EMAIL_HOST_USER
#             recipient_list = [email]
#             send_mail(subject, message, from_email, recipient_list)

             
#             request.session.pop('registration_otp', None)
#             request.session.pop('registration_email', None)
#             request.session.pop('registration_password', None)

#             messages.success(request, "Registration successful!")
#             return redirect("home")
#         else:
#             messages.error(request, "Invalid OTP. Try again.")

#     return render(request, "myapp/verify_otp.html")
