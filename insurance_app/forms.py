# insurance_app/forms.py
# Complete forms for MK Insurance Management System

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Customer, ServiceProvider, Policy, Payment, Claim, Message


class CustomerRegistrationForm(forms.ModelForm):
    """
    Form for customer registration
    Creates both User account and Customer profile
    """
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Create a strong password',
            'class': 'form-control'
        }),
        label='Password',
        min_length=8,
        help_text='Password must be at least 8 characters long'
    )
    
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Confirm your password',
            'class': 'form-control'
        }),
        label='Confirm Password'
    )
    
    class Meta:
        model = Customer
        fields = [
            'full_name', 
            'contact', 
            'email', 
            'address', 
            'gender', 
            'date_of_birth', 
            'nationality', 
            'insurance_type'
        ]
        
        widgets = {
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Enter your full name',
                'class': 'form-control'
            }),
            'contact': forms.TextInput(attrs={
                'placeholder': 'Phone number (e.g., 0700123456)',
                'class': 'form-control'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'your.email@example.com',
                'class': 'form-control'
            }),
            'address': forms.Textarea(attrs={
                'placeholder': 'Enter your full address',
                'rows': 3,
                'class': 'form-control'
            }),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'date_of_birth': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'nationality': forms.TextInput(attrs={
                'placeholder': 'Your nationality',
                'class': 'form-control'
            }),
            'insurance_type': forms.Select(attrs={'class': 'form-control'}),
        }
        
        labels = {
            'full_name': 'Full Name',
            'contact': 'Phone Number',
            'email': 'Email Address',
            'address': 'Physical Address',
            'gender': 'Gender',
            'date_of_birth': 'Date of Birth',
            'nationality': 'Nationality',
            'insurance_type': 'Type of Insurance',
        }
    
    def clean_email(self):
        """Validate that email is unique"""
        email = self.cleaned_data.get('email')
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        if Customer.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email
    
    def clean_contact(self):
        """Validate phone number format"""
        contact = self.cleaned_data.get('contact')
        if not contact.isdigit() or len(contact) < 10:
            raise forms.ValidationError('Please enter a valid phone number (at least 10 digits).')
        return contact
    
    def clean(self):
        """Validate that passwords match"""
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        
        if password and password_confirm:
            if password != password_confirm:
                raise forms.ValidationError('Passwords do not match. Please try again.')
        
        return cleaned_data


class CustomerEditForm(forms.ModelForm):
    """
    Form for editing existing customer information
    Used by admin to update customer details
    """
    class Meta:
        model = Customer
        fields = [
            'full_name', 
            'contact', 
            'email', 
            'address', 
            'gender', 
            'date_of_birth', 
            'nationality', 
            'insurance_type',
            'is_active'
        ]
        
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'contact': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'nationality': forms.TextInput(attrs={'class': 'form-control'}),
            'insurance_type': forms.Select(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ServiceProviderForm(forms.ModelForm):
    """
    Form for creating and editing service providers
    Used by admin to manage hospitals, clinics, etc.
    """
    class Meta:
        model = ServiceProvider
        fields = ['name', 'address', 'contact', 'email', 'provider_type', 'is_active']
        
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Provider name',
                'class': 'form-control'
            }),
            'address': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Full address',
                'class': 'form-control'
            }),
            'contact': forms.TextInput(attrs={
                'placeholder': 'Contact number',
                'class': 'form-control'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Email address',
                'class': 'form-control'
            }),
            'provider_type': forms.Select(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class PolicyForm(forms.ModelForm):
    """
    Form for creating and editing insurance policies
    Used by admin to manage customer policies
    """
    class Meta:
        model = Policy
        fields = [
            'customer', 
            'service_provider', 
            'policy_type', 
            'coverage_amount', 
            'premium_amount', 
            'effective_date', 
            'expiration_date', 
            'status',
            'coverage_details', 
            'terms_conditions'
        ]
        
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-control'}),
            'service_provider': forms.Select(attrs={'class': 'form-control'}),
            'policy_type': forms.Select(attrs={'class': 'form-control'}),
            'coverage_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': '0.00'
            }),
            'premium_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': '0.00'
            }),
            'effective_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'expiration_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'coverage_details': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Describe what this policy covers...',
                'class': 'form-control'
            }),
            'terms_conditions': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Enter terms and conditions...',
                'class': 'form-control'
            }),
        }
    
    def clean(self):
        """Validate that expiration date is after effective date"""
        cleaned_data = super().clean()
        effective_date = cleaned_data.get('effective_date')
        expiration_date = cleaned_data.get('expiration_date')
        
        if effective_date and expiration_date:
            if expiration_date <= effective_date:
                raise forms.ValidationError('Expiration date must be after effective date.')
        
        return cleaned_data


class PaymentForm(forms.ModelForm):
    """
    Form for making insurance payments
    Used by clients to pay premiums or installments
    """
    class Meta:
        model = Payment
        fields = [
            'payment_amount', 
            'payment_method', 
            'payment_type', 
            'reference_number', 
            'notes'
        ]
        
        widgets = {
            'payment_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': '0.00',
                'required': True
            }),
            'payment_method': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'payment_type': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'reference_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Transaction reference (optional)'
            }),
            'notes': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control',
                'placeholder': 'Additional notes (optional)'
            }),
        }
        
        labels = {
            'payment_amount': 'Payment Amount ($)',
            'payment_method': 'Payment Method',
            'payment_type': 'Payment Type',
            'reference_number': 'Reference Number',
            'notes': 'Additional Notes',
        }
    
    def clean_payment_amount(self):
        """Validate that payment amount is positive"""
        amount = self.cleaned_data.get('payment_amount')
        if amount and amount <= 0:
            raise forms.ValidationError('Payment amount must be greater than zero.')
        return amount


class ClaimForm(forms.ModelForm):
    """
    Form for submitting insurance claims
    Used by clients to file new claims
    """
    class Meta:
        model = Claim
        fields = ['policy', 'description', 'claim_amount']
        
        widgets = {
            'policy': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'description': forms.Textarea(attrs={
                'rows': 6,
                'class': 'form-control',
                'placeholder': 'Provide detailed information about your claim...',
                'required': True
            }),
            'claim_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': '0.00',
                'required': True
            }),
        }
        
        labels = {
            'policy': 'Select Your Policy',
            'description': 'Claim Description',
            'claim_amount': 'Claim Amount ($)',
        }
    
    def __init__(self, *args, **kwargs):
        """
        Initialize form and filter policies by customer
        Only show active policies for the logged-in customer
        """
        customer = kwargs.pop('customer', None)
        super().__init__(*args, **kwargs)
        
        if customer:
            # Only show active policies for this customer
            self.fields['policy'].queryset = Policy.objects.filter(
                customer=customer,
                status='active'
            )
            
            # Update the empty label
            self.fields['policy'].empty_label = "Choose your policy"
    
    def clean_claim_amount(self):
        """Validate that claim amount is positive and within coverage"""
        amount = self.cleaned_data.get('claim_amount')
        policy = self.cleaned_data.get('policy')
        
        if amount and amount <= 0:
            raise forms.ValidationError('Claim amount must be greater than zero.')
        
        if policy and amount and amount > policy.coverage_amount:
            raise forms.ValidationError(
                f'Claim amount (${amount}) cannot exceed policy coverage (${policy.coverage_amount}).'
            )
        
        return amount


class ClaimStatusForm(forms.ModelForm):
    """
    Form for admin to update claim status
    Used by admin to approve, reject, or process claims
    """
    class Meta:
        model = Claim
        fields = ['status', 'admin_notes']
        
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'admin_notes': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control',
                'placeholder': 'Enter admin comments or notes about this claim...'
            }),
        }
        
        labels = {
            'status': 'Claim Status',
            'admin_notes': 'Admin Notes/Comments',
        }


class MessageForm(forms.ModelForm):
    """
    Form for sending messages to customers
    Used by admin to communicate with clients
    """
    class Meta:
        model = Message
        fields = ['customer', 'subject', 'message']
        
        widgets = {
            'customer': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Message subject',
                'required': True
            }),
            'message': forms.Textarea(attrs={
                'rows': 5,
                'class': 'form-control',
                'placeholder': 'Type your message here...',
                'required': True
            }),
        }
        
        labels = {
            'customer': 'Send To',
            'subject': 'Subject',
            'message': 'Message',
        }


class ClientVerificationForm(forms.Form):
    """
    Form for verifying client identity
    Used to verify client without requiring login
    """
    client_id = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter Client ID (e.g., MKI-20241202-A7F3)',
            'class': 'form-control'
        }),
        label='Client ID',
        help_text='Your unique client identification number'
    )
    
    full_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your full name as registered',
            'class': 'form-control'
        }),
        label='Full Name'
    )
    
    contact = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your phone number',
            'class': 'form-control'
        }),
        label='Phone Number'
    )
    
    def clean_client_id(self):
        """Validate client ID format"""
        client_id = self.cleaned_data.get('client_id')
        if not client_id.startswith('MKI-'):
            raise forms.ValidationError('Invalid Client ID format. Should start with MKI-')
        return client_id


class SearchForm(forms.Form):
    """
    Generic search form
    Used for searching clients, policies, payments, etc.
    """
    search_query = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Search...',
            'class': 'form-control'
        }),
        label='Search'
    )