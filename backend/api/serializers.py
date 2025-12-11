from rest_framework import serializers
from .models import User, Credit, Transaction, Card
from django.contrib.auth import authenticate
from decimal import Decimal
from django.db import transaction as db_transaction


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email','role', 'balance', 'is_locked', 'rating'] # 'balance' will use the @property


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for creating new users (write-only)."""
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ('username', 'password', 'email')

    def create(self, validated_data):
        # Use the create_user helper to properly hash the password
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            email=validated_data.get('email', ''),
            role=User.Role.USER  # Ensure new users are always created with the 'USER' role
        )
        return user

class AdminUserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['role', 'is_locked', 'rating'] # Admin can't directly edit balance anymore

class AdminCardUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Card
        fields = ['status']

class AdminCreditUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for an admin to manage a credit:
    - Approve/Reject a PENDING credit.
    - Update rates for an ACTIVE credit.
    """
    class Meta:
        model = Credit
        fields = ['status', 'interest_rate', 'penalty_rate']

    def validate_status(self, value):
        # This validation is now context-dependent (can only approve/reject PENDING)
        # We will move this logic to the view.
        return value


class CreditSerializer(serializers.ModelSerializer):
    """Serializer for creating and viewing credit requests."""
    user = serializers.ReadOnlyField(source='user.username')
    card_id = serializers.IntegerField(write_only=True, required=True)
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal('0.01'), required=True)
    months = serializers.IntegerField(min_value=1, required=True)

    class Meta:
        model = Credit
        fields = ['id', 'user', 'card_id', 'amount', 'months', 'interest_rate', 'monthly_payment', 'current_debt', 'status', 'created_at']
        # User only provides amount and months. The rest is calculated/set by the backend.
        read_only_fields = ['interest_rate', 'monthly_payment', 'current_debt', 'status']

    def validate_card_id(self, value):
        """Check that the card exists and belongs to the user."""
        user = self.context['request'].user
        try:
            card = Card.objects.get(id=value, user=user)
            if card.status != Card.Status.ACTIVE:
                raise serializers.ValidationError("Cannot request a credit for a non-active card.")
            return card  # Return the card object instead of the ID
        except Card.DoesNotExist:
            raise serializers.ValidationError("Card not found or does not belong to you.")


class CreditPaymentSerializer(serializers.Serializer):
    """
    Serializer for making a payment towards a credit.
    Validates that the payment amount is a positive number.
    """
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal('0.01'))
    card_id = serializers.IntegerField(write_only=True)

class CreditFullRepaymentSerializer(serializers.Serializer):
    """
    Serializer for making a full repayment towards a credit.
    Only requires the card_id.
    """
    card_id = serializers.IntegerField(write_only=True)

class TransactionSerializer(serializers.ModelSerializer):
    from_card = serializers.CharField(source="from_card.card_number", read_only=True)
    to_card = serializers.CharField(source="to_card.card_number", read_only=True)

    class Meta:
        model = Transaction
        fields = ['id', 'type', 'amount', 'timestamp', 'status', 'comments', 'from_card', 'to_card']

class DepositSerializer(serializers.Serializer):
    """
    Serializer for deposit operations.
    """
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal('0.01'))
    card_id = serializers.IntegerField(write_only=True)

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be positive.")
        return value


class WithdrawSerializer(serializers.Serializer):
    """
    Serializer for withdraw operations.
    """
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal('0.01'))
    card_id = serializers.IntegerField(write_only=True)

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be positive.")
        # Further balance validation will happen in the view to access request.user
        return value


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login. Handles authentication and locking out users
    after too many failed login attempts.
    """
    username = serializers.CharField(write_only=True)
    password = serializers.CharField(
        style={'input_type': 'password'},
        trim_whitespace=False,
        write_only=True
    )
    token = serializers.CharField(read_only=True)

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        if not (username and password):
            raise serializers.ValidationError('Must include "username" and "password".', code='authorization')

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise serializers.ValidationError('Unable to log in with provided credentials.', code='authorization')

        if user.is_locked:
            raise serializers.ValidationError('Account is locked.', code='authorization')

        authenticated_user = authenticate(request=self.context.get('request'), username=username, password=password)

        if not authenticated_user:
            user.failed_attempts += 1
            if user.failed_attempts >= 5:
                user.is_locked = True
            user.save()
            raise serializers.ValidationError('Unable to log in with provided credentials.', code='authorization')

        user.failed_attempts = 0
        user.save(update_fields=['failed_attempts'])
        attrs['user'] = authenticated_user
        return attrs


class CardSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source="user.username")

    class Meta:
        model = Card
        fields = ["id", "user", "card_number", "balance", "status", "created_at"]
        read_only_fields = ["card_number", "balance", "status", "created_at"]

class CardTransferSerializer(serializers.Serializer):
    """Serializer for transferring money between cards with 1% commission."""
    from_card_number = serializers.CharField(max_length=16)
    to_card_number = serializers.CharField(max_length=16)
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal("0.01"))

    def validate(self, attrs):
        from_card_number = attrs["from_card_number"]
        to_card_number = attrs["to_card_number"]
        amount = attrs["amount"]

        if from_card_number == to_card_number:
            raise serializers.ValidationError("Cannot transfer to the same card.")

        try:
            from_card = Card.objects.get(card_number=from_card_number)
        except Card.DoesNotExist:
            raise serializers.ValidationError("Source card not found.")

        try:
            to_card = Card.objects.get(card_number=to_card_number)
        except Card.DoesNotExist:
            raise serializers.ValidationError("Destination card not found.")

        # Security check: Ensure the source card belongs to the authenticated user.
        if from_card.user != self.context['request'].user:
            raise serializers.ValidationError("The source card does not belong to you.")

        if from_card.status != Card.Status.ACTIVE or to_card.status != Card.Status.ACTIVE:
            raise serializers.ValidationError("Both cards must be ACTIVE.")

        commission = (amount * Decimal("0.01")).quantize(Decimal("0.01"))
        total_to_withdraw = amount + commission

        if from_card.balance < total_to_withdraw:
            raise serializers.ValidationError("Not enough money on the source card (including 1% commission).")

        attrs["from_card"] = from_card
        attrs["to_card"] = to_card
        attrs["commission"] = commission
        return attrs

    def save(self, **kwargs):
        user = self.context["request"].user
        from_card = self.validated_data["from_card"]
        to_card = self.validated_data["to_card"]
        amount = self.validated_data["amount"]
        commission = self.validated_data["commission"]

        total_to_withdraw = amount + commission

        with db_transaction.atomic():
            # Update card balances
            from_card.balance -= total_to_withdraw
            to_card.balance += amount
            from_card.save(update_fields=["balance"])
            to_card.save(update_fields=["balance"])

            # Повышаем рейтинг пользователя за активность
            user.rating += 1
            user.save(update_fields=["rating"])

            # History for sender
            Transaction.objects.create(
                user=user,
                type=Transaction.Type.CARD_TRANSFER,
                amount=amount,
                from_card=from_card,
                to_card=to_card,
                comments=f"Transfer to card {to_card.card_number} (1% commission {commission}).",
            )

            # Commission as a separate transaction (bank's profit).
            Transaction.objects.create(
                user=user,
                type=Transaction.Type.COMMISSION,
                amount=commission,
                from_card=from_card,
                comments="1% commission for card transfer.",
            )

        return {
            "from_card_balance": from_card.balance,
            "to_card_balance": to_card.balance,
            "commission": commission,
        }