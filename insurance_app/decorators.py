# insurance_app/decorators.py

from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def admin_required(view_func):
    """Decorator to require admin/staff access"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('login')
        
        if not request.user.is_staff:
            messages.error(request, 'You do not have permission to access this page.')
            return redirect('home')
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def client_required(view_func):
    """Decorator to require client access"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('login')
        
        if not hasattr(request.user, 'customer'):
            messages.error(request, 'You must be a registered client to access this page.')
            return redirect('home')
        
        return view_func(request, *args, **kwargs)
    
    return wrapper