from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password

class SignupUser(models.Model):
    """
    Stores original signup data (name, phone, email, raw password hash).
    Login uses Django's User; this table is only for record/analytics.
    """
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)  # hashed

    created_at = models.DateTimeField(auto_now_add=True)

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def __str__(self):
        return f"{self.name} ({self.email})"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    location = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_email_verified = models.BooleanField(default=False)
    email_token = models.CharField(max_length=64, blank=True)
    def __str__(self):
        return f"{self.user.username}'s Profile"


class Event(models.Model):
    CATEGORY_CHOICES = [
        ('seminars', 'Seminars'),
        ('sports', 'Sports'),
        ('cultural', 'Cultural'),
        ('music', 'Music'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    description = models.TextField()
    date = models.DateField()
    time = models.TimeField()
    location = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    contractor_number = models.CharField(max_length=15, default="Not Provided")
    status = models.CharField(max_length=50, default="Pending")

    def __str__(self):
        return self.title


class EventRegistration(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Payment Pending'),
        ('completed', 'Payment Completed'),
        ('failed', 'Payment Failed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    registered_at = models.DateTimeField(auto_now_add=True)
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending'
    )
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    payment_date = models.DateTimeField(blank=True, null=True)

    class Meta:
        unique_together = ('user', 'event')

    def __str__(self):
        return f"{self.user.username} - {self.event.title}"


# ---------- NEW TABLE 1: ADMIN_DETAILS ----------
class AdminDetails(models.Model):
    """
    Maps to your ADMIN_DETAILS table but reuses Django's User as the ID/password.
    One row per admin user.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='admin_details'
    )
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, default='Administrator')

    def __str__(self):
        return f"{self.user.username} ({self.role})"


# ---------- NEW TABLE 2: PAYMENT_DETAILS ----------
class PaymentDetails(models.Model):
    """
    Separate payment table linked to a registration.
    Matches your PAYMENT_DETAILS table.
    """
    PAYMENT_MODE_CHOICES = [
        ('Online', 'Online'),
        ('Offline', 'Offline'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('Completed', 'Completed'),
        ('Pending', 'Pending'),
        ('Failed', 'Failed'),
    ]

    registration = models.OneToOneField(
        EventRegistration,
        on_delete=models.CASCADE,
        related_name='payment'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_mode = models.CharField(max_length=20, choices=PAYMENT_MODE_CHOICES)
    payment_date = models.DateField(auto_now_add=True)
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='Completed'
    )

    def __str__(self):
        return f"Payment for Reg #{self.registration.id} - {self.payment_status}"


class Report(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports')
    subject = models.CharField(max_length=200)
    page = models.CharField(max_length=255, blank=True)   # which page had problem
    message = models.TextField()

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    admin_response = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.subject}"