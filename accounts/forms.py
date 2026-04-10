from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from accounts.models import User

_INPUT = {
    "class": (
        "mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 "
        "text-slate-100 placeholder-slate-500 focus:border-sky-500 focus:outline-none focus:ring-1 focus:ring-sky-500"
    )
}


class CustomerSignupForm(UserCreationForm):
    """Collects public/confidential customer fields; creates User(role=VIEWER)."""

    name = forms.CharField(
        max_length=255,
        label="Full name",
        widget=forms.TextInput(attrs={**_INPUT, "autocomplete": "name"}),
    )
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={**_INPUT, "autocomplete": "email"}),
    )
    phone = forms.CharField(
        max_length=32,
        label="Phone",
        widget=forms.TextInput(attrs={**_INPUT, "autocomplete": "tel"}),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(_INPUT)
        self.fields["password1"].widget.attrs.update(_INPUT)
        self.fields["password2"].widget.attrs.update(_INPUT)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.VIEWER
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class AdminCreateVaultUserForm(forms.Form):
    """ADMIN-only: provision STAFF/VIEWER/ADMIN accounts with hashed passwords."""

    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs=_INPUT))
    email = forms.EmailField(required=False, widget=forms.EmailInput(attrs=_INPUT))
    password = forms.CharField(widget=forms.PasswordInput(attrs=_INPUT))
    role = forms.ChoiceField(choices=User.Role.choices, widget=forms.Select(attrs=_INPUT))


class VaultLoginForm(AuthenticationForm):
    """Standard Django auth; passwords hashed with PBKDF2 via default hasher."""

    username = forms.CharField(
        widget=forms.TextInput(attrs={**_INPUT, "autocomplete": "username"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={**_INPUT, "autocomplete": "current-password"})
    )
