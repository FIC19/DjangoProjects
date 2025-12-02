"""
URL configuration for insuarance project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from insuanceapp.views import select_policy_view, all_payments_view, reject_claim_view, approve_claim_view, track_claim_view, pending_claims_view, verify_client_view, client_details_view, message_view, admin_dashboard_view, contact_view, update_client_view, edit_client_view, delete_client_view, viewclients_view, logout_view, register_view, login_view, home_view, service_view, policies_view, payment_view, coverage_view



urlpatterns = [
    path('admin/', admin.site.urls),
    path('',home_view, name='home'),
    path('login/', login_view, name='login'),
    path('services/', service_view, name='services'),
    path('policies/', policies_view, name='policies'),
    path('payment/', payment_view, name='payment'),
    path('coverage/', coverage_view, name='coverage'),
    path('register/', register_view, name='register'),
    path('logout/',logout_view, name='logout'),
    path('contact/',contact_view, name='contact'),
    path('admin_dashboard/', admin_dashboard_view, name='admin_dashboard'),
    path('view/clients/',viewclients_view, name='viewclients'),
    path('clients/<int:client_id>/', client_details_view, name='client_details'),
    path('verify/', verify_client_view, name='verify_client'),
    path('admin/messages/<int:message_id>/', message_view, name='view_message'),
    path('claims/pending/',pending_claims_view, name='pending_claims'),
    path('claims/track/', track_claim_view, name='track_claim'),
    path('payments/', all_payments_view, name='all_payments'),
    path('select-policy/', select_policy_view, name='select_policy'),
    path('claims/approve/<int:claim_id>/', approve_claim_view, name='approve_claim'),
    path('claims/reject/<int:claim_id>/', reject_claim_view, name='reject_claim'),
    path('view/clients/edit/<int:client_id>/',edit_client_view, name='admin_edit_client'),
    path('view/clients/update/<int:client_id>/',update_client_view, name='admin_update_client'),
    path('clients/<int:pk>/delete/',delete_client_view, name='delete_client'),

]
