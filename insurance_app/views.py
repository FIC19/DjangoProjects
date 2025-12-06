# insurance_app/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum, Count
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Customer, ServiceProvider, Policy, Payment, Claim, Message
from .forms import (CustomerRegistrationForm, CustomerEditForm, ServiceProviderForm,
                    PolicyForm, PaymentForm, ClaimForm, ClaimStatusForm, 
                    MessageForm, ClientVerificationForm)
from .decorators import admin_required, client_required
from django.contrib.auth.models import User


# ============================================
# AUTHENTICATION VIEWS
# ============================================

def register_login_view(request):
    """Combined registration and login page"""
    register_form = None
    show_register = request.GET.get('register', False) or request.path == '/register/'
    
    # Handle Registration
    if request.method == 'POST' and 'register' in request.POST:
        register_form = CustomerRegistrationForm(request.POST)
        if register_form.is_valid():
            # Create user account
            username = register_form.cleaned_data['email']
            password = register_form.cleaned_data['password']
            
            # Check if user already exists
            if User.objects.filter(username=username).exists():
                messages.error(request, 'An account with this email already exists.')
                show_register = True
            else:
                # Create user
                user = User.objects.create_user(
                    username=username,
                    email=username,
                    password=password,
                    first_name=register_form.cleaned_data['full_name'].split()[0],
                    last_name=' '.join(register_form.cleaned_data['full_name'].split()[1:]) if len(register_form.cleaned_data['full_name'].split()) > 1 else ''
                )
                
                # Create customer profile
                customer = register_form.save(commit=False)
                customer.user = user
                customer.save()
                
                messages.success(request, f'Registration successful! Your Client ID is {customer.client_id}. Please login.')
                return redirect('login')
        else:
            show_register = True
    
    # Handle Login
    if request.method == 'POST' and 'login' in request.POST:
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            
            # Redirect based on user type
            if user.is_staff:
                return redirect('admin_dashboard')
            else:
                return redirect('claim_dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    # Prepare context
    if show_register:
        register_form = CustomerRegistrationForm()
    
    context = {
        'register_form': register_form,
        'show_register': show_register,
    }
    
    return render(request, 'register_login.html', context)


def login_view(request):
    """Separate login view"""
    return register_login_view(request)


def register_view(request):
    """Separate register view"""
    return register_login_view(request)


def logout_view(request):
    """Logout user"""
    logout(request)
    messages.success(request, 'You have been successfully logged out.')
    return redirect('home')


# ============================================
# HOME & DASHBOARD VIEWS
# ============================================

def home_view(request):
    """Homepage"""
    context = {
        'total_clients': Customer.objects.filter(is_active=True).count(),
        'active_policies': Policy.objects.filter(status='active').count(),
        'total_claims': Claim.objects.count(),
        'service_providers': ServiceProvider.objects.filter(is_active=True)[:6],
    }
    return render(request, 'MK_insurance_home.html', context)


@admin_required
def admin_dashboard_view(request):
    """Admin dashboard with statistics"""
    # Statistics
    total_customers = Customer.objects.filter(is_active=True).count()
    total_policies = Policy.objects.count()
    active_policies = Policy.objects.filter(status='active').count()
    pending_claims = Claim.objects.filter(status='pending').count()
    
    # Recent activities
    recent_customers = Customer.objects.all()[:5]
    recent_policies = Policy.objects.all()[:5]
    recent_claims = Claim.objects.all()[:5]
    recent_payments = Payment.objects.all()[:5]
    
    # Financial summary
    total_premium = Payment.objects.filter(payment_type='premium').aggregate(Sum('payment_amount'))['payment_amount__sum'] or 0
    total_payments = Payment.objects.aggregate(Sum('payment_amount'))['payment_amount__sum'] or 0
    
    context = {
        'total_customers': total_customers,
        'total_policies': total_policies,
        'active_policies': active_policies,
        'pending_claims': pending_claims,
        'recent_customers': recent_customers,
        'recent_policies': recent_policies,
        'recent_claims': recent_claims,
        'recent_payments': recent_payments,
        'total_premium': total_premium,
        'total_payments': total_payments,
    }
    
    return render(request, 'admin_dashboard.html', context)


@client_required
def claim_dashboard_view(request):
    """Client dashboard"""
    customer = request.user.customer
    
    # Get customer's data
    policies = Policy.objects.filter(customer=customer)
    active_policies = policies.filter(status='active')
    payments = Payment.objects.filter(policy__customer=customer)
    claims = Claim.objects.filter(policy__customer=customer)
    
    # Statistics
    total_coverage = policies.aggregate(Sum('coverage_amount'))['coverage_amount__sum'] or 0
    total_paid = payments.aggregate(Sum('payment_amount'))['payment_amount__sum'] or 0
    pending_claims = claims.filter(status='pending').count()
    
    context = {
        'customer': customer,
        'policies': policies,
        'active_policies': active_policies,
        'recent_payments': payments[:5],
        'recent_claims': claims[:5],
        'total_coverage': total_coverage,
        'total_paid': total_paid,
        'pending_claims': pending_claims,
    }
    
    return render(request, 'claim_dashboard.html', context)


# ============================================
# CUSTOMER MANAGEMENT (ADMIN)
# ============================================

@admin_required
def viewclients_view(request):
    """View all clients"""
    customers = Customer.objects.all()
    
    # Search functionality
    search = request.GET.get('search', '')
    if search:
        customers = customers.filter(
            Q(client_id__icontains=search) |
            Q(full_name__icontains=search) |
            Q(email__icontains=search) |
            Q(contact__icontains=search)
        )
    
    # Statistics
    today = timezone.now().date()
    active_customers = customers.filter(is_active=True)
    
    context = {
        'customers': customers,
        'active_customers': active_customers,
        'today': today,
        'search': search,
    }
    
    return render(request, 'viewclients.html', context)

@admin_required
def edit_client_view(request, client_id):
    """Edit client information"""
    customer = get_object_or_404(Customer, id=client_id)
    
    if request.method == 'POST':
        form = CustomerEditForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, f'Client {customer.full_name} updated successfully.')
            return redirect('viewclients')
    else:
        form = CustomerEditForm(instance=customer)
    
    context = {
        'customer': customer,
        'form': form,
    }
    
    return render(request, 'edit_client.html', context)


@admin_required
def delete_client_view(request, client_id):
    customer = get_object_or_404(Customer, id=client_id)
    
    if request.method == 'POST':
        customer_name = customer.full_name
        customer.delete()
        messages.success(request, f'Client "{customer_name}" has been deleted successfully.')
        return redirect('viewclients')
    
    # If GET request → show confirmation page (optional but nice)
    return render(request, 'clients/delete_confirm.html', {
        'customer': customer
    })


def client_verify_view(request):
    """Verify client identity"""
    if request.method == 'POST':
        form = ClientVerificationForm(request.POST)
        if form.is_valid():
            client_id = form.cleaned_data['client_id']
            full_name = form.cleaned_data['full_name']
            contact = form.cleaned_data['contact']
            
            # Try to find matching customer
            try:
                customer = Customer.objects.get(
                    client_id=client_id,
                    full_name__iexact=full_name,
                    contact=contact
                )
                messages.success(request, f'Verification successful! Welcome, {customer.full_name}.')
                
                # If they have a user account, log them in
                if customer.user:
                    login(request, customer.user)
                    return redirect('claim_dashboard')
                else:
                    messages.info(request, 'Please contact admin to activate your online account.')
                    return redirect('home')
            
            except Customer.DoesNotExist:
                messages.error(request, 'Verification failed. Please check your details and try again.')
    else:
        form = ClientVerificationForm()
    
    context = {'form': form}
    return render(request, 'client_verify.html', context)

# insurance_app/views.py (PART 2 - Continue from Part 1)

# ============================================
# POLICY VIEWS
# ============================================

@login_required
def policies_list_view(request):
    """List all policies (filtered by user type)"""
    if request.user.is_staff:
        policies = Policy.objects.all()
    else:
        policies = Policy.objects.filter(customer=request.user.customer)
    
    # Filter by type
    policy_type = request.GET.get('type', '')
    if policy_type:
        policies = policies.filter(policy_type=policy_type)
    
    context = {
        'policies': policies,
        'policy_type': policy_type,
    }
    
    return render(request, 'MK_insurance_policies.html', context)


@client_required
def select_policy_view(request):
    """Client selects policy for payment"""
    customer = request.user.customer
    policies = Policy.objects.filter(customer=customer, status='active')
    
    context = {
        'customer': customer,
        'policies': policies,
    }
    
    return render(request, 'select_policy.html', context)


@login_required
def coverage_view(request):
    """View coverage details"""
    if request.user.is_staff:
        policies = Policy.objects.all()
    else:
        policies = Policy.objects.filter(customer=request.user.customer)
    
    context = {
        'policies': policies,
    }
    
    return render(request, 'MK insurance_coverage.html', context)


# ============================================
# PAYMENT VIEWS
# ============================================

@client_required
def make_payment_view(request, policy_id):
    """Make payment for a policy"""
    customer = request.user.customer
    policy = get_object_or_404(Policy, id=policy_id, customer=customer)
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.policy = policy
            payment.save()
            
            messages.success(request, f'Payment of ${payment.payment_amount} submitted successfully!')
            return redirect('payment_list')
    else:
        form = PaymentForm()
    
    context = {
        'policy': policy,
        'customer': customer,
        'form': form,
    }
    
    return render(request, 'make_payment.html', context)


@login_required
def payment_list_view(request):
    """List payments (filtered by user type)"""
    if request.user.is_staff:
        payments = Payment.objects.all()
    else:
        payments = Payment.objects.filter(policy__customer=request.user.customer)
    
    # Calculate totals
    total_paid = payments.aggregate(Sum('payment_amount'))['payment_amount__sum'] or 0
    
    context = {
        'payments': payments,
        'total_paid': total_paid,
    }
    
    return render(request, 'MK_insurance_payment.html', context)


@admin_required
def all_payments_view(request):
    """Admin view of all payments"""
    payments = Payment.objects.all()
    
    # Search functionality
    search = request.GET.get('search', '')
    if search:
        payments = payments.filter(
            Q(policy__customer__full_name__icontains=search) |
            Q(policy__policy_type__icontains=search) |
            Q(reference_number__icontains=search)
        )
    
    # Statistics
    total_payments = payments.aggregate(Sum('payment_amount'))['payment_amount__sum'] or 0
    premium_payments = payments.filter(payment_type='premium').aggregate(Sum('payment_amount'))['payment_amount__sum'] or 0
    installment_payments = payments.filter(payment_type='installment').aggregate(Sum('payment_amount'))['payment_amount__sum'] or 0
    
    context = {
        'payments': payments,
        'total_payments': total_payments,
        'premium_payments': premium_payments,
        'installment_payments': installment_payments,
        'search': search,
    }
    
    return render(request, 'all_payments.html', context)


# ============================================
# CLAIM VIEWS
# ============================================

@client_required
def claim_submit_view(request):
    """Submit a new claim"""
    customer = request.user.customer
    
    if request.method == 'POST':
        form = ClaimForm(request.POST, customer=customer)
        if form.is_valid():
            claim = form.save()
            messages.success(request, f'Claim #{claim.id} submitted successfully! Status: {claim.status}')
            return redirect('track_claim')
    else:
        form = ClaimForm(customer=customer)
    
    context = {
        'form': form,
        'customer': customer,
    }
    
    return render(request, 'claim_submit.html', context)


@client_required
def track_claim_view(request):
    """Track claim status"""
    customer = request.user.customer
    claims = Claim.objects.filter(policy__customer=customer)
    
    # Statistics
    pending_claims = claims.filter(status='pending').count()
    approved_claims = claims.filter(status='approved').count()
    rejected_claims = claims.filter(status='rejected').count()
    
    context = {
        'claims': claims,
        'pending_claims': pending_claims,
        'approved_claims': approved_claims,
        'rejected_claims': rejected_claims,
    }
    
    return render(request, 'track_claim.html', context)


@admin_required
def pending_claims_view(request):
    """View and manage pending claims"""
    claims = Claim.objects.filter(status='pending')
    
    # Handle status update
    if request.method == 'POST':
        claim_id = request.POST.get('claim_id')
        action = request.POST.get('action')
        
        if claim_id and action:
            claim = get_object_or_404(Claim, id=claim_id)
            
            if action == 'approve':
                claim.status = 'approved'
                claim.date_processed = timezone.now()
                claim.save()
                messages.success(request, f'Claim #{claim.id} has been approved.')
            elif action == 'reject':
                claim.status = 'rejected'
                claim.date_processed = timezone.now()
                claim.save()
                messages.success(request, f'Claim #{claim.id} has been rejected.')
            
            return redirect('pending_claims')
    
    # All claims for reference
    all_claims = Claim.objects.all()
    
    # Statistics
    total_claims = all_claims.count()
    approved_claims = all_claims.filter(status='approved').count()
    rejected_claims = all_claims.filter(status='rejected').count()
    
    context = {
        'claims': claims,
        'all_claims': all_claims,
        'total_claims': total_claims,
        'approved_claims': approved_claims,
        'rejected_claims': rejected_claims,
    }
    
    return render(request, 'pending_claims.html', context)


# ============================================
# SERVICE PROVIDER VIEWS
# ============================================

@login_required
def service_providers_view(request):
    """View service providers"""
    providers = ServiceProvider.objects.filter(is_active=True)
    
    # Filter by type
    provider_type = request.GET.get('type', '')
    if provider_type:
        providers = providers.filter(provider_type=provider_type)
    
    context = {
        'providers': providers,
        'provider_type': provider_type,
    }
    
    return render(request, 'MK_insurance_service.html', context)


# ============================================
# MESSAGE VIEWS
# ============================================

@client_required
def view_message_view(request):
    """View messages for client"""
    customer = request.user.customer
    messages_list = Message.objects.filter(customer=customer)
    
    # Mark as read if viewing specific message
    message_id = request.GET.get('id')
    if message_id:
        message = get_object_or_404(Message, id=message_id, customer=customer)
        message.is_read = True
        message.save()
    
    context = {
        'messages_list': messages_list,
        'unread_count': messages_list.filter(is_read=False).count(),
    }
    
    return render(request, 'view_message.html', context)


# ============================================
# UTILITY VIEWS
# ============================================

def handler404(request, exception):
    """Custom 404 page"""
    return render(request, '404.html', status=404)


def handler500(request):
    """Custom 500 page"""
    return render(request, '500.html', status=500)