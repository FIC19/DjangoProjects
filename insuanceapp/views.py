from django.shortcuts import render, redirect,  get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login
from .models import Client, ContactMessage
from datetime import timedelta, date
from django.db.models import Sum, Count
from .forms import ContactMessage
from django.utils import timezone
from datetime import datetime
import random
import string
import json
from .forms import ClientRegisterForm, LoginForm
from django.shortcuts import render
from .models import Client
from .models import Client, ServiceProvider, Claim, Policies, ContactMessage, PaymentRecord


def admin_dashboard_view(request):
    """
    Admin Dashboard View with all analytics and data
    """
    today = date.today()
    first_day_of_month = today.replace(day=1)
    
    # ===== Quick Stats =====
    total_clients = Client.objects.count()
    
    # New clients this month
    new_clients_month = Client.objects.filter(
        start_date__gte=first_day_of_month
    ).count()
    
    # Active policies (not expired)
    active_policies = Client.objects.filter(
        expiry_date__gte=today
    ).count()
    
    # Policy growth calculation (vs last month)
    last_month = first_day_of_month - timedelta(days=1)
    last_month_start = last_month.replace(day=1)
    active_last_month = Client.objects.filter(
        expiry_date__gte=last_month_start,
        start_date__lt=first_day_of_month
    ).count()
    
    policy_growth = 0
    if active_last_month > 0:
        policy_growth = round(((active_policies - active_last_month) / active_last_month) * 100, 1)
    
    # Pending claims
    pending_claims = Claim.objects.filter(status='Pending').count()
    
    # Total revenue (sum of all payments)
    total_revenue = PaymentRecord.objects.aggregate(
        total=Sum('payment_amount')
    )['total'] or 0
    
    # Revenue growth (this month vs last month)
    revenue_this_month = PaymentRecord.objects.filter(
        payment_date__gte=first_day_of_month
    ).aggregate(total=Sum('payment_amount'))['total'] or 0
    
    revenue_last_month = PaymentRecord.objects.filter(
        payment_date__gte=last_month_start,
        payment_date__lt=first_day_of_month
    ).aggregate(total=Sum('payment_amount'))['total'] or 0
    
    revenue_growth = 0
    if revenue_last_month > 0:
        revenue_growth = round(((revenue_this_month - revenue_last_month) / revenue_last_month) * 100, 1)

        # ===== Chart Data =====
    
    # Market Size (Member Growth)
    market_size_data = Client.get_member_growth()
    market_size_json = json.dumps(market_size_data)
    
    # Demographics (Age Breakdown)
    demographics_data = Client.get_age_demographics()
    demographics_json = json.dumps(demographics_data)
    
    # Insurance Demand
    insurance_demand_data = Client.get_insurance_demand()
    insurance_demand_json = json.dumps(insurance_demand_data)
    
    # Location Growth
    location_growth_data = Client.get_location_growth()
    location_growth_json = json.dumps(location_growth_data)
    
    # ===== Recent Activities =====
    recent_activities = []
    
    # Recent clients (last 5)
    recent_clients = Client.objects.order_by('-start_date')[:5]
    for client in recent_clients:
        recent_activities.append({
            'type': 'client',
            'icon': 'user-plus',
            'title': 'New Client Registered',
            'description': f'{client.name} joined with {client.insurance_policy}',
            'time': timezone.now() - timezone.make_aware(
                timezone.datetime.combine(client.start_date, timezone.datetime.min.time())
            )
        })
    
    # Recent claims (last 5)
    recent_claims = Claim.objects.order_by('-claim_date')[:5]
    for claim in recent_claims:
        recent_activities.append({
            'type': 'claim',
            'icon': 'file-invoice-dollar',
            'title': f'Claim {claim.status}',
            'description': f'{claim.client.name} - UGX {claim.claim_amount:,.0f}',
            'time': timezone.now() - timezone.make_aware(
                timezone.datetime.combine(claim.claim_date, timezone.datetime.min.time())
            )
        })
    
    # Recent payments (last 5)
    recent_payments = PaymentRecord.objects.order_by('-payment_date')[:5]
    for payment in recent_payments:
        recent_activities.append({
            'type': 'payment',
            'icon': 'money-bill-wave',
            'title': 'Payment Received',
            'description': f'{payment.client.name} - UGX {payment.payment_amount:,.0f}',
            'time': timezone.now() - timezone.make_aware(
                timezone.datetime.combine(payment.payment_date, timezone.datetime.min.time())
            )
        })
    
    # Sort all activities by time
    recent_activities.sort(key=lambda x: x['time'])
    recent_activities = recent_activities[:10]  # Keep only 10 most recent
    
    # Format time for display
    for activity in recent_activities:
        time_diff = activity['time']
        if time_diff.days > 0:
            activity['time'] = f"{time_diff.days}d ago"
        elif time_diff.seconds >= 3600:
            activity['time'] = f"{time_diff.seconds // 3600}h ago"
        elif time_diff.seconds >= 60:
            activity['time'] = f"{time_diff.seconds // 60}m ago"
        else:
            activity['time'] = "Just now"
    
    # ===== Contact Messages =====
    contact_messages = ContactMessage.objects.order_by('-date_sent')[:20]
    unread_messages = contact_messages.count()
    
    # ===== Context =====
    context = {
        # Quick Stats
        'total_clients': total_clients,
        'new_clients_month': new_clients_month,
        'active_policies': active_policies,
        'policy_growth': policy_growth,
        'pending_claims': pending_claims,
        'total_revenue': total_revenue,
        'revenue_growth': revenue_growth,
        
        # Chart Data (JSON)
        'market_size_json': market_size_json,
        'demographics_json': demographics_json,
        'insurance_demand_json': insurance_demand_json,
        'location_growth_json': location_growth_json,
        
        # Activities & Messages
        'recent_activities': recent_activities,
        'contact_messages': contact_messages,
        'unread_messages': unread_messages,
    }
    
    return render(request, 'admin_dashboard.html', context)


def message_view(request, message_id):
   
    from django.shortcuts import get_object_or_404
    message = get_object_or_404(ContactMessage, id=message_id)
    
    context = {
        'message': message
    }
    return render(request, 'view_message.html', context)



def update_client_view(request, client_id):
    client = get_object_or_404(Client, id=client_id)

    if request.method == "POST":
        client.name = request.POST.get("name")
        client.gender = request.POST.get("gender")
        client.phone_number = request.POST.get("phone_number")
        client.email = request.POST.get("email")
        client.address = request.POST.get("address")
        client.date_of_birth = request.POST.get("date_of_birth")
        client.insurance_policy = request.POST.get("insurance_policy")
        client.coverage_amount = request.POST.get("coverage_amount")   
        client.Effective_date = request.POST.get("Effective_date")
        client.Expiry_date = request.POST.get("Expiry_date") 
        client.nationality = request.POST.get("nationality")

        
        client.save()

        messages.success(request, "Client information updated successfully.")

        return redirect("viewclients")

   
    return render(request, "edit_client.html", {"client": client})

def viewclients_view(request):
    clients = Client.objects.all().order_by('name')
    return render(request, 'viewclients.html', {'clients': clients})


def edit_client_view(request, client_id):
    client = get_object_or_404(Client, id=client_id)

    if request.method == 'POST':
        client.full_name = request.POST.get('full_name')
        client.email = request.POST.get('email')
        client.password = request.POST.get('password')  
        client.save()
        return redirect('viewclients')

    return render(request, 'edit_client.html', {'client': client})


def delete_client_view(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == "POST":
        client.delete()
        messages.success(request, f"Client '{client.name}' deleted successfully!")
        return redirect('viewclients')
    return redirect('viewclients')  

def register_view(request):
    if request.method == 'POST':
        form = ClientRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration successful!")
            return redirect('register')
    else:
        form = ClientRegisterForm()
    return render(request, 'register_login.html', {'register_form': form})


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_superuser:
            login(request, user)
            return redirect('admin_dashboard')  
        else:
            messages.error(request, "Access denied! Only staff members can log in.")
            return redirect('login')

    return render(request, "register_login.html")

def contact_view(request):
    success = False
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')

       
        if name and email and message:
            ContactMessage.objects.create(
                name=name,
                email=email,
                message=message
            )
            success = True

    return render(request, 'MK insurance_home.html',  {'success': success})
    messages.success(request, "Your message has been sent successfully.")
     
    
def verify_client(request):
    if request.method == "POST":
        cid = request.POST.get("client_id")
        name = request.POST.get("name")
        phone = request.POST.get("phone")

        client = Client.objects.filter(
            client_id=cid,
            name__icontains=name,
            phone=phone
        ).first()

        if not client:
            messages.error(request, "Client not found. Check details again.")
            return redirect("verify_client")

        return redirect("select_policy_for_payment", client_id=client.id)

    return render(request, "payments/client_verify.html")


def make_payment(request, client_id, policy_id):
    client = Client.objects.get(id=client_id)
    policy = Policies.objects.get(id=policy_id)

    if request.method == "POST":
        PaymentRecord.objects.create(
            client=client,
            policy=policy,
            amount=request.POST.get("amount"),
            payment_method=request.POST.get("payment_method")
        )
        messages.success(request, "Payment recorded successfully.")
        return redirect("verify_client")

    return render(request, "payments/make_payment.html", {
        "client": client,
        "policy": policy
    })


def select_policy_for_payment(request, client_id):
    client = Client.objects.get(id=client_id)
    policies = Policies.objects.filter(client=client)

    return render(request, "payments/select_policy.html", {
        "client": client,
        "policies": policies
    })



def home_view(request):
    clients = Client.objects.all()
    return render(request, 'MK insurance_home.html', {'clients': clients})

def service_view(request):
    services = ServiceProvider.objects.all()
    return render(request, "MK insurance_service.html", {"services": services})

def policies_view(request):
    policies = Policies.objects.all()
    return render(request, "MK insurance_policies.html", {"policies": policies})

def payment_view(request):
    policies = Policies.objects.all()
    return render(request, "MK insurance_payment.html", {"payments": policies})

def coverage_view(request):
    policies = Policies.objects.all()
    return render(request, "MK insurance_coverage.html", {"coverage": policies})

def logout_view(request):
    request.session.flush()
    return redirect('login')


# ===== Helper Function =====
def is_staff(user):
    """Check if user is staff"""
    return user.is_staff


# ===== TRACK CLAIM VIEW =====
def track_claim_view(request):
    """
    Allow clients to track their claims using client ID and phone
    """
    claims = None
    
    if request.method == 'POST':
        client_id = request.POST.get('client_id')
        phone = request.POST.get('phone')
        
        try:
            # Verify client
            client = Client.objects.get(
                client_id=client_id,
                phone_number=phone
            )
            
            # Get all claims for this client
            claims = Claim.objects.filter(client=client).order_by('-claim_date')
            
            if not claims:
                messages.info(request, 'No claims found for this account.')
        
        except Client.DoesNotExist:
            messages.error(request, 'Invalid client ID or phone number.')
    
    context = {
        'claims': claims
    }
    return render(request, 'track_claim.html', context)


def all_payments_view(request):
    """
    Display all payment records (Admin only)
    """
    payments = PaymentRecord.objects.all().order_by('-payment_date')
    
    context = {
        'payments': payments
    }
    return render(request, 'all_payments.html', context)


# ===== PENDING CLAIMS VIEW =====

def pending_claims_view(request):
    """
    Display all pending claims (Admin only)
    """
    pending_claims = Claim.objects.filter(status='Pending').order_by('-claim_date')
    
    context = {
        'pending_claims': pending_claims
    }
    return render(request, 'pending_claims.html', context)


# ===== APPROVE CLAIM =====
def approve_claim_view(request, claim_id):
    """
    Approve a claim
    """
    claim = get_object_or_404(Claim, claim_id=claim_id)
    claim.status = 'Approved'
    claim.save()
    
    messages.success(request, f'Claim #{claim_id} has been approved.')
    return redirect('pending_claims')


# ===== REJECT CLAIM =====
def reject_claim_view(request, claim_id):
    """
    Reject a claim
    """
    claim = get_object_or_404(Claim, claim_id=claim_id)
    claim.status = 'Rejected'
    claim.save()
    
    messages.success(request, f'Claim #{claim_id} has been rejected.')
    return redirect('pending_claims')


# ===== CONTACT VIEW =====
def contact(request):
    """
    Handle contact form submission
    """
    success = False
    
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message_text = request.POST.get('message')
        
        # Create contact message
        ContactMessage.objects.create(
            name=name,
            email=email,
            message=message_text
        )
        
        success = True
        messages.success(request, 'Your message has been sent successfully!')
    
    context = {
        'success': success
    }
    return render(request, 'home.html', context)



# ===== SELECT POLICY VIEW (if not already created) =====
def select_policy_view(request):
    """
    Allow client to select a policy for payment
    This view should verify client first
    """
    if request.method == 'POST':
        client_id = request.POST.get('client_id')
        phone = request.POST.get('phone')
        
        try:
            client = Client.objects.get(
                client_id=client_id,
                phone_number=phone
            )
            
            # Get client's policy
            if client.policy:
                return redirect('make_payment', client_id=client.client_id, policy_id=client.policy.policy_id)
            else:
                messages.error(request, 'No active policy found for this client.')
        
        except Client.DoesNotExist:
            messages.error(request, 'Invalid client ID or phone number.')
    
    return render(request, 'select_policy.html')


# ===== VERIFY CLIENT VIEW (if not already created) =====
def verify_client_view(request):
    """
    Verify client details
    """
    if request.method == 'POST':
        client_id = request.POST.get('client_id')
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        
        try:
            client = Client.objects.get(
                client_id=client_id,
                name=name,
                phone_number=phone
            )
            
            messages.success(request, f'Client verified: {client.name}')
            # Optionally redirect to client details page
            return redirect('client_details', client_id=client.client_id)
        
        except Client.DoesNotExist:
            messages.error(request, 'Client verification failed. Please check your details.')
    
    return render(request, 'verify_client.html')


# ===== CLIENT DETAILS VIEW =====
def client_details_view(request, client_id):
    """
    Display detailed information about a client
    """
    client = get_object_or_404(Client, client_id=client_id)
    
    # Get client's claims
    claims = Claim.objects.filter(client=client).order_by('-claim_date')
    
    # Get client's payments
    payments = PaymentRecord.objects.filter(client=client).order_by('-payment_date')
    
    context = {
        'client': client,
        'claims': claims,
        'payments': payments
    }
    return render(request, 'client_details.html', context)

def generate_client_id():
    """
    Generate a unique client ID in the format: MKI-YYYYMMDD-XXXX
    Example: MKI-20241202-A7F3
    """
    # Get current date
    date_str = datetime.now().strftime('%Y%m%d')
    
    # Generate random alphanumeric code (4 characters)
    random_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    
    # Combine to create client ID
    client_id = f"MKI-{date_str}-{random_code}"
    
    # Check if ID already exists in database (optional but recommended)
    from .models import Client  # Import your Client model
    while Client.objects.filter(client_id=client_id).exists():
        random_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        client_id = f"MKI-{date_str}-{random_code}"
    
    return client_id


def generate_simple_client_id():
    """
    Alternative: Generate simpler sequential ID
    Example: MKI-00001, MKI-00002, etc.
    """
    from .models import Client
    
    # Get the last client
    last_client = Client.objects.order_by('-id').first()
    
    if last_client and last_client.client_id:
        # Extract number from last ID (assuming format MKI-00001)
        try:
            last_number = int(last_client.client_id.split('-')[-1])
            new_number = last_number + 1
        except:
            new_number = 1
    else:
        new_number = 1
    
    # Format with leading zeros (5 digits)
    client_id = f"MKI-{new_number:05d}"
    
    return client_id


def register_view(request):
    """
    Registration view with auto-generated client ID
    """
    # Generate client ID for display
    auto_generated_id = generate_client_id()  # or use generate_simple_client_id()
    
    if request.method == 'POST':
        from .forms import ClientRegistrationForm  # Import your form
        
        form = ClientRegistrationForm(request.POST)
        
        if form.is_valid():
            # Create client instance but don't save yet
            client = form.save(commit=False)
            
            # Assign the auto-generated client ID
            client.client_id = request.POST.get('client_id', auto_generated_id)
            
            # Save the client
            client.save()
            
            messages.success(request, f'Registration successful! Your Client ID is {client.client_id}')
            return redirect('home')  # or wherever you want to redirect
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        from .forms import ClientRegistrationForm
        form = ClientRegistrationForm()
    
    context = {
        'register_form': form,
        'auto_generated_id': auto_generated_id,
    }
    
    return render(request, 'login_register.html', context)




