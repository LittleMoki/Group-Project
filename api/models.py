from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    Custom User model extending Django's built-in AbstractUser.
    'user_id' is handled by the default 'id' primary key field.
    'username' and 'password' (hashed) are handled by AbstractUser.
    """
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        USER = "USER", "User"

    # We use DecimalField for currency to avoid floating-point rounding errors.
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # The 'role' field with predefined choices.
    role = models.CharField(max_length=50, choices=Role.choices, default=Role.USER)

    # is_locked is the inverse of AbstractUser's 'is_active' field.
    # We can use 'is_active' for this purpose, but to match your spec:
    is_locked = models.BooleanField(default=False)

    failed_attempts = models.IntegerField(default=0)

    # рейтинг пользователя (чем больше – тем лучше)
    rating = models.IntegerField(default=0)

    def __str__(self):
        return self.username


class Card(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        BLOCKED = "BLOCKED", "Blocked"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="cards")
    card_number = models.CharField(max_length=16, unique=True)
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.card_number} ({self.user.username})"
    
class Transaction(models.Model):
    class Type(models.TextChoices):
        DEPOSIT = "DEPOSIT", "Deposit"
        WITHDRAW = "WITHDRAW", "Withdraw"
        CREDIT_INTEREST = "CREDIT_INTEREST", "Credit Interest"
        CREDIT_PENALTY = "CREDIT_PENALTY", "Credit Penalty"
        MICROLOAN_INTEREST = "MICROLOAN_INTEREST", "Microloan Interest"
        MICROLOAN_PENALTY = "MICROLOAN_PENALTY", "Microloan Penalty"
        PAYMENT = "PAYMENT", "Payment"
        CARD_TRANSFER = "CARD_TRANSFER", "Card transfer"
        COMMISSION = "COMMISSION", "Commission"

    ...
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
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    months = models.IntegerField(default=0)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    penalty_rate = models.DecimalField(max_digits=5, decimal_places=2, default=10.00) # Default penalty rate
    monthly_payment = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    current_debt = models.DecimalField(max_digits=10, decimal_places=2, default=0.00) # New field
    next_payment_date = models.DateField(null=True, blank=True) # Date for the next scheduled payment
    due_date = models.DateTimeField(null=True, blank=True) # Final due date for the credit
    last_penalty_date = models.DateField(null=True, blank=True) # Date of the last penalty application
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)


class Microloan(models.Model):
    """
    Represents a microloan for a user.
    """
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        OVERDUE = "OVERDUE", "Overdue"
        PAID = "PAID", "Paid"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='microloans')
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    days = models.IntegerField(default=0)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    penalty_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00) # New field
    current_debt = models.DecimalField(max_digits=8, decimal_places=2, default=0.00) # New field
    due_date = models.DateTimeField(null=True) # Allow null, as it's set upon creation
    last_penalty_date = models.DateField(null=True, blank=True) # Date of the last penalty application
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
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
        MICROLOAN_INTEREST = "MICROLOAN_INTEREST", "Microloan Interest"
        MICROLOAN_PENALTY = "MICROLOAN_PENALTY", "Microloan Penalty"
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
