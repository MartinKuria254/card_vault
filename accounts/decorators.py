"""
Role-based access control decorators.

Combine with login_required: views must check role before decrypting or showing data.
ADMIN: full card decrypt + user management.
STAFF: create/list customers and cards; templates receive masked card strings only.
VIEWER: own customer record only; masked cards.
"""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect

from accounts.models import User


def role_required(*allowed_roles):
    """Restrict view to users whose User.role is one of allowed_roles (e.g. ADMIN)."""

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped(request, *args, **kwargs):
            if request.user.role not in allowed_roles:
                raise PermissionDenied
            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator


def admin_required(view_func):
    return role_required(User.Role.ADMIN)(view_func)


def staff_or_admin_required(view_func):
    """STAFF and ADMIN may add cards and view customer lists (not full PAN for STAFF)."""
    return role_required(User.Role.ADMIN, User.Role.STAFF)(view_func)


def customer_portal_required(view_func):
    """VIEWER (customer) must have a linked vault.Customer row."""
    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if request.user.role != User.Role.VIEWER:
            return redirect("accounts:dashboard")
        if not hasattr(request.user, "customer_profile"):
            raise PermissionDenied("No customer profile linked to this account.")
        return view_func(request, *args, **kwargs)

    return _wrapped
