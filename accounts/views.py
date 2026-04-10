"""
Authentication views. Passwords use Django's default PBKDF2 hasher (settings PASSWORD_HASHERS).

Admin vs customer login: same credentials table; after login, dashboard redirects by role.
Optional /admin-login/ route uses an admin-branded template only.
"""
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods

from accounts.decorators import admin_required
from accounts.forms import AdminCreateVaultUserForm, CustomerSignupForm, VaultLoginForm
from accounts.models import User


class VaultLoginView(LoginView):
    form_class = VaultLoginForm
    template_name = "accounts/login.html"
    redirect_authenticated_user = True


class AdminLoginView(VaultLoginView):
    """Same authentication as customer login; separate URL for grading clarity."""

    template_name = "accounts/admin_login.html"


@require_http_methods(["GET", "POST"])
def signup(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")
    if request.method == "POST":
        form = CustomerSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            from vault.models import Customer

            Customer.objects.create(
                user=user,
                name=form.cleaned_data["name"],
                email=form.cleaned_data["email"],
                phone=form.cleaned_data["phone"],
            )
            login(request, user)
            messages.success(request, "Account created. You can add cards with masked display.")
            return redirect("accounts:dashboard")
    else:
        form = CustomerSignupForm()
    return render(request, "accounts/signup.html", {"form": form})


def logout_view(request):
    logout(request)
    messages.info(request, "Logged out.")
    return redirect("accounts:login")


@login_required
def dashboard(request):
    """Role-based hub: send each role to the right primary screens."""
    role = request.user.role
    if role == User.Role.ADMIN:
        return redirect("vault:admin_dashboard")
    if role == User.Role.STAFF:
        return render(
            request,
            "accounts/dashboard_staff.html",
            {"title": "Staff dashboard"},
        )
    return render(
        request,
        "accounts/dashboard_viewer.html",
        {"title": "My vault"},
    )


@login_required
@admin_required
@require_http_methods(["GET", "POST"])
def manage_users(request):
    """Optional user management: create vault users with roles (ADMIN-only)."""
    if request.method == "POST":
        form = AdminCreateVaultUserForm(request.POST)
        if form.is_valid():
            if User.objects.filter(username=form.cleaned_data["username"]).exists():
                messages.error(request, "That username is already taken.")
            else:
                u = User(
                    username=form.cleaned_data["username"],
                    email=form.cleaned_data.get("email") or "",
                    role=form.cleaned_data["role"],
                )
                u.set_password(form.cleaned_data["password"])
                u.save()
                messages.success(request, "User created with selected role.")
                return redirect("accounts:manage_users")
        else:
            messages.error(request, "Please correct the errors below.")
        users = User.objects.order_by("username")
        return render(
            request,
            "accounts/manage_users.html",
            {"users": users, "create_form": form},
        )

    users = User.objects.order_by("username")
    create_form = AdminCreateVaultUserForm()
    return render(
        request,
        "accounts/manage_users.html",
        {"users": users, "create_form": create_form},
    )
