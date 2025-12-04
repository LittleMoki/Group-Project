from rest_framework import serializers
from .models import User, Credit, Microloan, Transaction
from django.db import transaction


class UserSerializer(serializers.ModelSerializer):
    """Serializer for listing and retrieving users (read-only)."""
    class Meta:
        model = User
        # Fields to include in the API response
        fields = ['id', 'username', 'role', 'balance', 'is_locked']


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
    """Serializer for admins to update user details like role and lock status."""
    class Meta:
        model = User
        # Define the fields an admin is allowed to change
        fields = ['role', 'balance', 'is_locked']


class CreditSerializer(serializers.ModelSerializer):
    """Serializer for creating and viewing credit requests."""
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Credit
        fields = ['id', 'user', 'amount', 'months', 'interest_rate', 'monthly_payment', 'current_debt', 'status', 'created_at']
        # User only provides amount and months. The rest is calculated/set by the backend.
        read_only_fields = ['interest_rate', 'monthly_payment', 'current_debt', 'status']


class MicroloanSerializer(serializers.ModelSerializer):
    """Serializer for creating and viewing microloan requests."""
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Microloan
        fields = ['id', 'user', 'amount', 'days', 'interest_rate', 'penalty_rate', 'current_debt', 'due_date', 'status', 'created_at']
        # User only provides amount and days. The rest is calculated/set by the backend.
        read_only_fields = ['interest_rate', 'penalty_rate', 'current_debt', 'due_date', 'status']


class TransactionSerializer(serializers.ModelSerializer):
    """Read-only serializer for viewing transaction history."""
    class Meta:
        model = Transaction
        fields = ['id', 'type', 'amount', 'timestamp', 'status', 'comments']


class DepositSerializer(serializers.Serializer):
    """
    Serializer for deposit operations.
    """
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0.01)

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be positive.")
        return value


class WithdrawSerializer(serializers.Serializer):
    """
    Serializer for withdraw operations.
    """
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0.01)

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be positive.")
        # Further balance validation will happen in the view to access request.user
        return value