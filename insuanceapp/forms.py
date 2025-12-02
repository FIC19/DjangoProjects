from django import forms
from .models import Client, ContactMessage

class ClientRegisterForm(forms.ModelForm):

  class Meta:
        model = Client
        fields = '__all__'
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Enter full name', 'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'phone_number': forms.TextInput(attrs={'placeholder': 'Enter phone number', 'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Enter email address', 'class': 'form-control'}),
            'address': forms.TextInput(attrs={'placeholder': 'Enter your address', 'class': 'form-control'}),
            'insurance_policy': forms.Select(attrs={'class': 'form-select'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date','placeholder': ' YYYY-MM-DD','class': 'form-control'}),
            'coverage_amount': forms.NumberInput(attrs={'placeholder': 'Enter coverage amount', 'class': 'form-control'}),
            'Effective date': forms.DateInput(attrs={'type': 'date','placeholder': ' YYYY-MM-DD','class': 'form-control'}),
            'Expiry date': forms.DateInput(attrs={'type': 'date','placeholder': ' YYYY-MM-DD','class': 'form-control'}),
            'nationality': forms.TextInput(attrs={'placeholder': 'Enter nationality', 'class': 'form-control'}),

        }

        labels = {
            'name': 'Full Name',
            'gender': 'Gender',
            'phone_number': 'Phone Number',
            'email': 'Email Address',
            'location': 'Location',
            'date_of_birth': 'Date of Birth',
            'insurance_policy': 'Type of Insurance',
            'coverage_amount': 'Coverage Amount',
            'start_date': 'Start Date',
            'end_date': 'End Date',
            'nationality': 'Nationality',
        }

class LoginForm(forms.Form):
    username = forms.CharField(label='Username',
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your username',
        })
    )
    password = forms.CharField(label='Password',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter your password',
        })
    )

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Your Name', 'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Your Email', 'class': 'form-control'}),
            'message': forms.Textarea(attrs={'placeholder': 'Your Message', 'class': 'form-control', 'rows': 5}),
        }
