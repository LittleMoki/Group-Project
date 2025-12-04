from rest_framework import generics, permissions
from .models import User, Credit, Microloan, Transaction
from rest_framework.response import Response
from .serializers import (
    UserSerializer,
    UserRegistrationSerializer,
    AdminUserUpdateSerializer,
    CreditSerializer,
    MicroloanSerializer,
    TransactionSerializer,
)
from .serializers import DepositSerializer, WithdrawSerializer # Import new serializers
from .permissions import IsAdminRole
from datetime import timedelta
from rest_framework import status
from django.db import transaction
from django.utils import timezone


class UserListView(generics.ListAPIView):
    """View to list all users."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminRole] # Only admins can see the full user list


class UserRegistrationView(generics.CreateAPIView):
    """View to create/register a new user."""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer


class AdminUserDetailUpdateView(generics.RetrieveUpdateAPIView):
    """View for an Admin to retrieve and update a user's details."""
    queryset = User.objects.all()
    serializer_class = AdminUserUpdateSerializer
    permission_classes = [IsAdminRole]


class CreditListCreateView(generics.ListCreateAPIView):
    """View for users to request credits and for admins to see all credits."""
    serializer_class = CreditSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Admins see all credits, users see only their own."""
        user = self.request.user
        if user.role == User.Role.ADMIN:
            return Credit.objects.all()
        return Credit.objects.filter(user=user)

    def perform_create(self, serializer):
        """Associate the credit request with the logged-in user."""
        # In a real app, interest rate and payment would be calculated here.
        serializer.save(user=self.request.user, interest_rate=5.0)


class MicroloanListCreateView(generics.ListCreateAPIView):
    """View for users to request microloans and for admins to see all."""
    serializer_class = MicroloanSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Admins see all microloans, users see only their own."""
        user = self.request.user
        if user.role == User.Role.ADMIN:
            return Microloan.objects.all()
        return Microloan.objects.filter(user=user)

    def perform_create(self, serializer):
        """Associate the microloan with the user and set the due date."""
        days = serializer.validated_data.get('days')
        due_date = timezone.now() + timedelta(days=days)
        # High interest rate for microloans
        serializer.save(user=self.request.user, interest_rate=25.0, due_date=due_date)


class TransactionHistoryView(generics.ListAPIView):
    """Read-only view for a user's transaction history."""
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Users can only see their own transaction history."""
        return Transaction.objects.filter(user=self.request.user).order_by('-timestamp')


class DepositView(generics.CreateAPIView):
    """
    Allows an authenticated user to deposit funds into their balance.
    """
    serializer_class = DepositSerializer
    permission_classes = [permissions.IsAuthenticated]
    throttle_scope = 'deposit'

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = self.request.user
        amount = serializer.validated_data['amount']

        # Use a database transaction to ensure atomicity
        with transaction.atomic():
            # Select for update to lock the row and prevent race conditions
            user = User.objects.select_for_update().get(pk=user.pk)
            user.balance += amount
            user.save(update_fields=['balance'])

            Transaction.objects.create(
                user=user,
                type=Transaction.Type.DEPOSIT,
                amount=amount,
                status=Transaction.Status.SUCCESSFUL,
                comments=f"Deposit of {amount} successful."
            )
        
        return Response(
            {
                "username": f"{user}",
                "balance": f"{user.balance}",
                "amount":f"{amount}",
                "status": f"{Transaction.Status.SUCCESSFUL}",
                "comments":f"Deposit of {amount} successful."
            }
            ,
            status=status.HTTP_200_OK
        )


class WithdrawView(generics.CreateAPIView):
    """
    Allows an authenticated user to withdraw funds from their balance.
    """
    serializer_class = WithdrawSerializer
    permission_classes = [permissions.IsAuthenticated]
    throttle_scope = 'withdraw'

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = self.request.user
        amount = serializer.validated_data['amount']

        # Use a database transaction to ensure atomicity
        with transaction.atomic():
            # Lock the user row to prevent race conditions during the balance check and update
            user = User.objects.select_for_update().get(pk=user.pk)

            if user.balance < amount:
                return Response(
                    {"error": "Insufficient balance."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            user.balance -= amount
            user.save(update_fields=['balance'])

            Transaction.objects.create(
                user=user,
                type=Transaction.Type.WITHDRAW,
                amount=amount,
                status=Transaction.Status.SUCCESSFUL,
                comments=f"Withdrawal of {amount} successful."
            )
            
        return Response(
            {
                "username": f"{user}",
                "balance": f"{user.balance}",
                "amount":f"{amount}",
                "status": f"{Transaction.Status.SUCCESSFUL}",
                "comments":f"Withdrawal of {amount} successful."
            },
            status=status.HTTP_200_OK
        )
