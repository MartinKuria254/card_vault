from django.conf import settings
from django.db import models


class Customer(models.Model):
    """
    3NF customer entity. name is public; email and phone are confidential
    (treat carefully in templates — only show to authorized staff/admin).
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="customer_profile",
    )
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=32)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Card(models.Model):
    """
    Card PAN, CVV, and expiry are stored only as ciphertext (Fernet tokens).
    Plaintext exists only transiently in memory during encrypt (save) or decrypt (admin view).
    """

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="cards",
    )
    encrypted_card_number = models.TextField()
    encrypted_cvv = models.TextField()
    encrypted_expiry = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Card #{self.pk} ({self.customer})"
