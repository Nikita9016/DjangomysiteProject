# from django import forms
# from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
# from .models import CustomUser
 

# class CustomUserCreationForm(UserCreationForm):


#     class Meta:
#         model = CustomUser
#         fields = ("email", "name")

# class CustomAuthenticationForm(AuthenticationForm):
#     username = forms.EmailField(label="Email")




from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser

 
class CustomUserCreationForm(UserCreationForm):
     
    # otp = forms.CharField(max_length=6, required=False, label="OTP (will be sent to email)")
    # otp = forms.CharField(max_length=6, required=False)

    class Meta:
        model = CustomUser
        fields = ("email", "name", "password1", "password2")



class CustomAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(label="Email")



class OTPVerificationForm(forms.Form):
    otp = forms.CharField(max_length=6, required=True, label="Enter OTP")

