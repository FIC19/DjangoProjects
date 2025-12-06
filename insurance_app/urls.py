# insurance_app/urls.py

# insurance_app/urls.py

from django.contrib import admin
from django.urls import path

from insurance_app.views import (
    home_view,
    login_view,
    register_view,
    logout_view,

    # Dashboards
    admin_dashboard_view,
    claim_dashboard_view,

    # Clients (Admin)
    viewclients_view,
    edit_client_view,
    delete_client_view,
    client_verify_view,

    # Policies
    policies_list_view,
    select_policy_view,
    coverage_view,

    # Payments
    make_payment_view,
    payment_list_view,
    all_payments_view,

    # Claims
    claim_submit_view,
    track_claim_view,
    pending_claims_view,

    # Service Providers
    service_providers_view,

    # Messages
    view_message_view,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication
    path('', home_view, name='home'),
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),

    # Dashboards
    path('admin_dashboard/', admin_dashboard_view, name='admin_dashboard'),
    path('client_dashboard/', claim_dashboard_view, name='claim_dashboard'),

    # Client Management
    path('view/clients/', viewclients_view, name='viewclients'),
    path('clients/edit/<int:client_id>/', edit_client_view, name='edit_client'),
    path('clients/delete/<int:client_id>/', delete_client_view, name='delete_client'),
    path('verify/', client_verify_view, name='verify_client'),

    # Policies
    path('policies/', policies_list_view, name='policies'),
    path('policies/select/', select_policy_view, name='select_policy'),
    path('coverage/', coverage_view, name='coverage'),

    # Payments
    path('payments/', payment_list_view, name='payment_list'),
    path('payments/make/<int:policy_id>/', make_payment_view, name='make_payment'),
    path('payments/all/', all_payments_view, name='all_payments'),

    # Claims
    path('claims/submit/', claim_submit_view, name='submit_claim'),
    path('claims/track/', track_claim_view, name='track_claim'),
    path('claims/pending/', pending_claims_view, name='pending_claims'),

    # Service Providers
    path('services/', service_providers_view, name='services'),

    # Messages
    path('messages/', view_message_view, name='messages'),
]


# ============================================
# insurance_project/urls.py (Main project URLs)
# ============================================

"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('insurance_app.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
"""