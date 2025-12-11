from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator


class User(AbstractUser):
    """
    Custom User model extending Django's built-in AbstractUser.
    'user_id' is handled by the default 'id' primary key field.
    'username' and 'password' (hashed) are handled by AbstractUser.
    """
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        USER = "USER", "User"

    # The 'role' field with predefined choices.
    role = models.CharField(max_length=50, choices=Role.choices, default=Role.USER)

    # is_locked is the inverse of AbstractUser's 'is_active' field.
    # We can use 'is_active' for this purpose, but to match your spec:
    is_locked = models.BooleanField(default=False)

    failed_attempts = models.IntegerField(default=0)

    # User rating (the higher, the better)
    rating = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    @property
    def balance(self):
        """Calculates total balance from all user's cards."""
        return self.cards.aggregate(total=models.Sum('balance'))['total'] or 0.00

    def __str__(self):
        return self.username


class Card(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        BLOCKED = "BLOCKED", "Blocked"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="cards")
    card_number = models.CharField(
        max_length=16,
        unique=True,
        validators=[
            RegexValidator(regex=r'^\d{16}$', message='Card number must be 16 digits.')
        ]
    )
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.card_number} ({self.user.username})"

class Credit(models.Model):
    """
    Represents a credit loan for a user.
    """
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        ACTIVE = "ACTIVE", "Active"
        OVERDUE = "OVERDUE", "Overdue"
        PAID = "PAID", "Paid"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='credits')
    card = models.ForeignKey(Card, on_delete=models.SET_NULL, null=True, blank=True, related_name='credits_on_this_card')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    months = models.IntegerField(default=0)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    monthly_payment = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    current_debt = models.DecimalField(max_digits=10, decimal_places=2, default=0.00) # New field
    next_payment_date = models.DateField(null=True, blank=True) # Date for the next scheduled payment
    due_date = models.DateTimeField(null=True, blank=True) # Final due date for the credit
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

class Transaction(models.Model):
    """
    Represents a single transaction in a user's history.
    """
    class Type(models.TextChoices):
        DEPOSIT = "DEPOSIT", "Deposit"
        WITHDRAW = "WITHDRAW", "Withdraw"
        CREDIT_INTEREST = "CREDIT_INTEREST", "Credit Interest"
        CREDIT_PENALTY = "CREDIT_PENALTY", "Credit Penalty"
        PAYMENT = "PAYMENT", "Payment"
        CARD_TRANSFER = "CARD_TRANSFER", "Card transfer"
        COMMISSION = "COMMISSION", "Commission"

    class Status(models.TextChoices):
        SUCCESSFUL = "SUCCESSFUL", "Successful"
        FAILED = "FAILED", "Failed"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='history')
    type = models.CharField(max_length=20, choices=Type.choices, default=Type.PAYMENT)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    from_card = models.ForeignKey(
        Card,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="outgoing_transactions",
    )
    to_card = models.ForeignKey(
        Card,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="incoming_transactions",
    )
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.SUCCESSFUL)
    comments = models.CharField(max_length=255, blank=True, null=True)
