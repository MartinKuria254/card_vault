"""
Vault views: encrypt on write; decrypt only for ADMIN on admin-dashboard.
STAFF/VIEWER paths pass masked strings to templates only.
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import QuerySet
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from accounts.decorators import admin_required, role_required
from accounts.models import User
from utils.encryption import decrypt_data, mask_card_number

from vault.forms import AddCardForm, CustomerRecordForm
from vault.models import Card, Customer


def _cards_queryset_for(user: User) -> QuerySet[Card]:
    if user.role == User.Role.VIEWER:
        return Card.objects.filter(customer=user.customer_profile)
    return Card.objects.select_related("customer").all()


def _card_rows_for_display(user: User, *, decrypt: bool):
    """
    Build list of dicts for template. If decrypt is False (STAFF/VIEWER or /cards),
    mask PAN and never expose CVV/expiry as plaintext (mask expiry partially).
    """
    qs = _cards_queryset_for(user)
    rows = []
    for card in qs:
        if decrypt:
            rows.append(
                {
                    "card": card,
                    "card_number": decrypt_data(card.encrypted_card_number),
                    "cvv": decrypt_data(card.encrypted_cvv),
                    "expiry": decrypt_data(card.encrypted_expiry),
                    "masked_number": None,
                }
            )
        else:
            pan = decrypt_data(card.encrypted_card_number)
            rows.append(
                {
                    "card": card,
                    "card_number": None,
                    "cvv": "***",
                    "expiry": _mask_expiry(decrypt_data(card.encrypted_expiry)),
                    "masked_number": mask_card_number(pan),
                }
            )
    return rows


def _mask_expiry(expiry_plain: str) -> str:
    """Do not show full expiry to non-admin; keep MM/** style."""
    if len(expiry_plain) >= 2:
        return expiry_plain[:2] + "/**"
    return "**/**"


@login_required
@require_http_methods(["GET", "POST"])
def add_card(request):
    """
    VIEWER: add card for self. STAFF/ADMIN: pick customer.
    Role enforcement: only these roles may POST new ciphertext rows.
    """
    user = request.user
    if user.role not in (User.Role.VIEWER, User.Role.STAFF, User.Role.ADMIN):
        messages.error(request, "You do not have permission to add cards.")
        return redirect("accounts:dashboard")
    if user.role == User.Role.VIEWER and not hasattr(user, "customer_profile"):
        messages.error(request, "No customer profile is linked to your account.")
        return redirect("accounts:dashboard")

    if request.method == "POST":
        form = AddCardForm(request.POST, user=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Card stored securely (encrypted).")
            return redirect("vault:cards")
    else:
        form = AddCardForm(user=user)

    return render(request, "vault/add_card.html", {"form": form})


@login_required
def cards_list(request):
    """
    Masked card list for all roles on this URL.
    Decrypt happens server-side only to compute mask; template never receives full PAN for non-admin flows
    (we still decrypt in Python for STAFF/VIEWER — consider HSM/KMS in production).
    """
    user = request.user
    if user.role == User.Role.VIEWER and not hasattr(user, "customer_profile"):
        messages.error(request, "No customer profile.")
        return redirect("accounts:dashboard")

    rows = _card_rows_for_display(user, decrypt=False)
    return render(
        request,
        "vault/cards_list.html",
        {"rows": rows, "show_full": False},
    )


@login_required
@admin_required
def admin_dashboard(request):
    """ADMIN only: full decrypted fields for operational vault management."""
    customers = Customer.objects.select_related("user").order_by("name")
    rows = _card_rows_for_display(request.user, decrypt=True)
    cust_form = CustomerRecordForm()
    return render(
        request,
        "vault/admin_dashboard.html",
        {
            "customers": customers,
            "rows": rows,
            "cust_form": cust_form,
        },
    )


@login_required
@admin_required
@require_http_methods(["POST"])
def admin_add_customer(request):
    form = CustomerRecordForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "Customer created.")
    else:
        messages.error(request, "Could not create customer.")
    return redirect("vault:admin_dashboard")


@login_required
@role_required(User.Role.ADMIN, User.Role.STAFF)
def customers_list(request):
    """STAFF/ADMIN: PII listing; card numbers stay on /cards masked."""
    qs = Customer.objects.select_related("user").order_by("name")
    return render(request, "vault/customers_list.html", {"customers": qs})


@login_required
@admin_required
@require_http_methods(["POST"])
def admin_delete_card(request, pk: int):
    card = get_object_or_404(Card, pk=pk)
    card.delete()
    messages.success(request, "Card removed.")
    return redirect("vault:admin_dashboard")
