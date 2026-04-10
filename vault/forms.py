import re

from django import forms

from vault.models import Card, Customer

_TW = {
    "class": (
        "mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 "
        "text-slate-100 placeholder-slate-500 focus:border-sky-500 focus:outline-none focus:ring-1 focus:ring-sky-500"
    )
}


class AddCardForm(forms.Form):
    """Plain values only in cleaned_data during POST; save() encrypts before persist."""

    card_number = forms.CharField(
        max_length=19,
        label="Card number",
        widget=forms.TextInput(attrs={**_TW, "placeholder": "Digits only", "autocomplete": "off"}),
    )
    cvv = forms.CharField(
        max_length=4,
        label="CVV",
        widget=forms.PasswordInput(render_value=False, attrs={**_TW, "autocomplete": "off"}),
    )
    expiry = forms.CharField(
        max_length=7,
        label="Expiry (MM/YY)",
        widget=forms.TextInput(attrs={**_TW, "placeholder": "MM/YY", "autocomplete": "off"}),
    )

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        from accounts.models import User

        if user and user.role == User.Role.VIEWER:
            if hasattr(user, "customer_profile"):
                self.fields["customer"] = forms.ModelChoiceField(
                    queryset=Customer.objects.filter(pk=user.customer_profile.pk),
                    initial=user.customer_profile,
                    widget=forms.HiddenInput(),
                )
        elif user and user.role in (User.Role.ADMIN, User.Role.STAFF):
            self.fields["customer"] = forms.ModelChoiceField(
                queryset=Customer.objects.all().order_by("name"),
                label="Customer",
                widget=forms.Select(attrs=_TW),
            )

    def clean_card_number(self):
        raw = self.cleaned_data["card_number"]
        digits = re.sub(r"\D", "", raw)
        if len(digits) < 13 or len(digits) > 19:
            raise forms.ValidationError("Enter a valid card number length (13–19 digits).")
        return digits

    def clean_cvv(self):
        cvv = self.cleaned_data["cvv"].strip()
        if not re.fullmatch(r"\d{3,4}", cvv):
            raise forms.ValidationError("CVV must be 3 or 4 digits.")
        return cvv

    def clean_expiry(self):
        exp = self.cleaned_data["expiry"].strip()
        if not re.fullmatch(r"\d{2}/\d{2}", exp):
            raise forms.ValidationError("Use MM/YY format.")
        return exp

    def save(self):
        from utils.encryption import encrypt_data

        customer = self.cleaned_data["customer"]
        card = Card(
            customer=customer,
            encrypted_card_number=encrypt_data(self.cleaned_data["card_number"]),
            encrypted_cvv=encrypt_data(self.cleaned_data["cvv"]),
            encrypted_expiry=encrypt_data(self.cleaned_data["expiry"]),
        )
        card.save()
        return card


class CustomerRecordForm(forms.ModelForm):
    """Admin/staff optional: create a customer without a login (no User link)."""

    class Meta:
        model = Customer
        fields = ("name", "email", "phone")
        widgets = {
            "name": forms.TextInput(attrs=_TW),
            "email": forms.EmailInput(attrs=_TW),
            "phone": forms.TextInput(attrs=_TW),
        }
