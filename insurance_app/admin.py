from django.contrib import admin
from .models import Customer, ServiceProvider, Policy, Payment, Claim, Message


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['client_id', 'full_name', 'email', 'contact', 'insurance_type', 'is_active', 'created_at']
    list_filter = ['insurance_type', 'gender', 'is_active', 'created_at']
    search_fields = ['client_id', 'full_name', 'email', 'contact']
    readonly_fields = ['client_id', 'created_at']
    list_per_page = 25
    
    fieldsets = (
        ('Client Information', {
            'fields': ('client_id', 'user', 'full_name', 'email', 'contact')
        }),
        ('Personal Details', {
            'fields': ('gender', 'date_of_birth', 'nationality', 'address')
        }),
        ('Insurance Information', {
            'fields': ('insurance_type',)
        }),
        ('Status', {
            'fields': ('is_active', 'created_at')
        }),
    )


@admin.register(ServiceProvider)
class ServiceProviderAdmin(admin.ModelAdmin):
    list_display = ['name', 'provider_type', 'contact', 'email', 'is_active']
    list_filter = ['provider_type', 'is_active']
    search_fields = ['name', 'email', 'contact']
    list_per_page = 25


@admin.register(Policy)
class PolicyAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'policy_type', 'coverage_amount', 'premium_amount', 'status', 'effective_date', 'expiration_date']
    list_filter = ['policy_type', 'status', 'effective_date']
    search_fields = ['customer__full_name', 'customer__client_id']
    list_per_page = 25
    date_hierarchy = 'effective_date'
    
    fieldsets = (
        ('Policy Information', {
            'fields': ('customer', 'service_provider', 'policy_type', 'status')
        }),
        ('Financial Details', {
            'fields': ('coverage_amount', 'premium_amount')
        }),
        ('Dates', {
            'fields': ('effective_date', 'expiration_date')
        }),
        ('Coverage Details', {
            'fields': ('coverage_details', 'terms_conditions'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'get_customer_name', 'policy', 'payment_amount', 'payment_method', 'payment_type', 'payment_date']
    list_filter = ['payment_method', 'payment_type', 'payment_date']
    search_fields = ['policy__customer__full_name', 'reference_number']
    list_per_page = 25
    date_hierarchy = 'payment_date'
    readonly_fields = ['payment_date', 'created_at']
    
    def get_customer_name(self, obj):
        return obj.policy.customer.full_name
    get_customer_name.short_description = 'Customer'


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ['id', 'get_customer_name', 'policy', 'claim_amount', 'status', 'date_filed', 'date_processed']
    list_filter = ['status', 'date_filed']
    search_fields = ['policy__customer__full_name', 'description']
    list_per_page = 25
    date_hierarchy = 'date_filed'
    readonly_fields = ['date_filed', 'created_at']
    
    fieldsets = (
        ('Claim Information', {
            'fields': ('policy', 'description', 'claim_amount')
        }),
        ('Status', {
            'fields': ('status', 'date_filed', 'date_processed')
        }),
        ('Admin Notes', {
            'fields': ('admin_notes',)
        }),
    )
    
    def get_customer_name(self, obj):
        return obj.policy.customer.full_name
    get_customer_name.short_description = 'Customer'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'subject', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['customer__full_name', 'subject', 'message']
    list_per_page = 25
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']