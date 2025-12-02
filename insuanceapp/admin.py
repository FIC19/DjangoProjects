from django.contrib import admin
from .models import Client, Policies, ServiceProvider, PaymentRecord, ContactMessage, Claim


class ClientAdmin(admin.ModelAdmin):
    list_display = (
        'client_id', 'name', 'gender', 'phone_number', 'email',
        'address', 'date_of_birth', 'insurance_policy', 'coverage_amount',
        'effective_date', 'expiry_date', 'nationality'
    )
    search_fields = ('name', 'phone_number', 'email')
    list_filter = ('gender', 'insurance_policy', 'nationality')


class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'date_sent')
    search_fields = ('name', 'email')


class ServiceAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'email', 'contact', 'address')
    search_fields = ('company_name',)


class PolicyAdmin(admin.ModelAdmin):
    list_display = ('name', 'provider', 'coverage_amount', 'premium_amount', 'period')
    search_fields = ('name',)
    list_filter = ('period', 'provider')


class PaymentAdmin(admin.ModelAdmin):
    list_display = ('client', 'policy', 'payment_amount', 'payment_method', 'payment_date')
    search_fields = ('client__name',)
    list_filter = ('payment_method',)


class ClaimAdmin(admin.ModelAdmin):
    list_display = ('claim_id', 'client', 'policy', 'claim_amount', 'status', 'claim_date')
    list_filter = ('status', 'claim_date')


admin.site.register(Client, ClientAdmin)
admin.site.register(Policies, PolicyAdmin)
admin.site.register(ServiceProvider, ServiceAdmin)
admin.site.register(PaymentRecord, PaymentAdmin)
admin.site.register(Claim, ClaimAdmin)
admin.site.register(ContactMessage, ContactMessageAdmin)
