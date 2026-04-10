from django.contrib import admin

from vault.models import Card, Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "user")


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ("id", "customer", "created_at")
    readonly_fields = ("encrypted_card_number", "encrypted_cvv", "encrypted_expiry", "created_at")
