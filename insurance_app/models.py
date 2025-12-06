from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime
import random
import string

def generate_client_id():
    """Generate unique client ID: MKI-YYYYMMDD-XXXX"""
    date_str = datetime.now().strftime('%Y%m%d')
    random_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"MKI-{date_str}-{random_code}"


class Customer(models.Model):
    """Extended user profile for insurance clients"""
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]
    
    INSURANCE_TYPES = [
        ('health', 'Health Insurance'),
        ('education', 'Education Insurance'),
        ('accidents', 'Accident Insurance'),
        ('life', 'Life Insurance'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    client_id = models.CharField(max_length=50, unique=True, default=generate_client_id)
    full_name = models.CharField(max_length=200)
    contact = models.CharField(max_length=20)
    email = models.EmailField()
    address = models.TextField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Male')
    date_of_birth = models.DateField(null=True, blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    insurance_type = models.CharField(max_length=50, choices=INSURANCE_TYPES, default='health')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.client_id} - {self.full_name}"
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'


class ServiceProvider(models.Model):
    """Service providers for insurance policies"""
    PROVIDER_TYPES = [
        ('hospital', 'Hospital'),
        ('clinic', 'Clinic'),
        ('pharmacy', 'Pharmacy'),
        ('laboratory', 'Laboratory'),
        ('school', 'Educational Institution'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=200)
    address = models.TextField()
    contact = models.CharField(max_length=20)
    email = models.EmailField()
    provider_type = models.CharField(max_length=50, choices=PROVIDER_TYPES, default='hospital')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.name} ({self.provider_type})"
    
    class Meta:
        ordering = ['name']
        verbose_name = 'Service Provider'
        verbose_name_plural = 'Service Providers'


class Policy(models.Model):
    """Insurance policies for customers"""
    POLICY_TYPES = [
        ('health', 'Health Insurance'),
        ('education', 'Education Insurance'),
        ('accidents', 'Accident Insurance'),
        ('life', 'Life Insurance'),
        ('disability', 'Disability Insurance'),
        ('vehicle', 'Vehicle Insurance'),
        ('property', 'Property Insurance'),
        ('travel', 'Travel Insurance'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
        ('pending', 'Pending'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='policies')
    service_provider = models.ForeignKey(ServiceProvider, on_delete=models.SET_NULL, null=True, blank=True, related_name='policies')
    policy_type = models.CharField(max_length=50, choices=POLICY_TYPES)
    coverage_amount = models.DecimalField(max_digits=10, decimal_places=2)
    premium_amount = models.DecimalField(max_digits=10, decimal_places=2)
    effective_date = models.DateField()
    expiration_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Coverage details (stored as text fields)
    coverage_details = models.TextField(blank=True, help_text="Detailed coverage information")
    terms_conditions = models.TextField(blank=True, help_text="Policy terms and conditions")
    
    def __str__(self):
        return f"{self.policy_type} - {self.customer.full_name}"
    
    @property
    def is_active(self):
        return self.status == 'active' and self.expiration_date >= timezone.now().date()
    
    @property
    def days_until_expiration(self):
        if self.expiration_date:
            delta = self.expiration_date - timezone.now().date()
            return delta.days
        return None
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Policy'
        verbose_name_plural = 'Policies'


class Payment(models.Model):
    """Payment records for insurance policies"""
    PAYMENT_METHODS = [
        ('cash', 'Cash'),
        ('mobile_money', 'Mobile Money'),
        ('bank_transfer', 'Bank Transfer'),
        ('card', 'Card'),
    ]
    
    PAYMENT_TYPES = [
        ('premium', 'Premium'),
        ('installment', 'Installment'),
    ]
    
    policy = models.ForeignKey(Policy, on_delete=models.CASCADE, related_name='payments')
    payment_date = models.DateTimeField(default=timezone.now)
    payment_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=50, choices=PAYMENT_METHODS)
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPES, default='premium')
    reference_number = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Payment #{self.id} - {self.policy.customer.full_name} - ${self.payment_amount}"
    
    class Meta:
        ordering = ['-payment_date']
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'


class Claim(models.Model):
    """Insurance claims submitted by customers"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('processing', 'Processing'),
    ]
    
    policy = models.ForeignKey(Policy, on_delete=models.CASCADE, related_name='claims')
    description = models.TextField()
    claim_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    date_filed = models.DateTimeField(default=timezone.now)
    date_processed = models.DateTimeField(null=True, blank=True)
    admin_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Claim #{self.id} - {self.policy.customer.full_name} - {self.status}"
    
    class Meta:
        ordering = ['-date_filed']
        verbose_name = 'Claim'
        verbose_name_plural = 'Claims'


class Message(models.Model):
    """Messages/notifications for customers"""
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='messages', null=True, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.subject} - {self.customer.full_name if self.customer else 'General'}"
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'