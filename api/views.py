from rest_framework import generics, permissions
from .models import User, Credit, Microloan, Transaction
from rest_framework.response import Response
from .serializers import (
    UserSerializer,
    UserRegistrationSerializer,
    AdminUserUpdateSerializer,
    CreditApprovalSerializer,
    CreditSerializer,
    CreditPaymentSerializer,
    MicroloanSerializer,
    TransactionSerializer,
    DepositSerializer,
    WithdrawSerializer,
    LoginSerializer
)
from .permissions import IsAdminRole
from datetime import timedelta
from rest_framework import status
from django.db import transaction as db_transaction
from django.utils import timezone

from rest_framework_simplejwt.tokens import RefreshToken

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


class CreditApprovalView(generics.UpdateAPIView):
    """
    View for an Admin to approve or reject a credit application.
    Handles the logic of transferring funds upon approval.
    """
    queryset = Credit.objects.all()
    serializer_class = CreditApprovalSerializer
    permission_classes = [IsAdminRole]

    def update(self, request, *args, **kwargs):
        credit = self.get_object()
        new_status = request.data.get('status')

        if credit.status != Credit.Status.PENDING:
            return Response(
                {"error": f"Cannot change status of a credit that is already '{credit.status}'."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_status == Credit.Status.APPROVED:
            # --- Logic for approving and disbursing funds ---
            with db_transaction.atomic():
                user = User.objects.select_for_update().get(pk=credit.user.pk)
                
                # Update user's balance
                user.balance += credit.amount
                user.save(update_fields=['balance'])

                # Update credit details
                credit.status = Credit.Status.ACTIVE
                credit.current_debt = credit.amount
                # A simple monthly payment calculation (principal + interest) / months
                # Note: This is a simplified formula. Real-world calculations are more complex (e.g., annuity).
                # --- Improved Annuity Payment Calculation ---
                # Convert annual percentage rate to a monthly decimal rate
                monthly_rate = (credit.interest_rate / 100) / 12
                n_months = credit.months

                # Annuity payment formula: P * (r * (1+r)^n) / ((1+r)^n - 1)
                annuity_factor = (monthly_rate * (1 + monthly_rate) ** n_months) / ((1 + monthly_rate) ** n_months - 1)
                monthly_payment = credit.amount * annuity_factor
                if credit.months <= 0:
                    # This should ideally not happen if CreditSerializer validation is in place.
                    # But as a defensive measure for existing data or bypassed validation.
                    return Response(
                        {"error": "Credit duration (months) must be a positive number to approve."},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                credit.monthly_payment = monthly_payment
                credit.save(update_fields=['status', 'current_debt', 'monthly_payment'])

                # Create a transaction record for the disbursement
                Transaction.objects.create(
                    user=user,
                    type=Transaction.Type.DEPOSIT, # Or a new 'CREDIT_DISBURSEMENT' type
                    amount=credit.amount,
                    status=Transaction.Status.SUCCESSFUL,
                    comments=f"Credit #{credit.id} approved and disbursed."
                )
            
            # Use the full CreditSerializer to show the updated credit object
            response_serializer = CreditSerializer(credit)
            return Response(response_serializer.data, status=status.HTTP_200_OK)

        elif new_status == Credit.Status.REJECTED:
            # --- Logic for rejecting ---
            credit.status = Credit.Status.REJECTED
            credit.save(update_fields=['status'])
            response_serializer = CreditSerializer(credit)
            return Response(response_serializer.data, status=status.HTTP_200_OK)

        return super().update(request, *args, **kwargs)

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

class CreditDetailView(generics.RetrieveAPIView):
    """
    View for a user to see the details of a specific credit.
    An admin can see any credit's details.
    """
    serializer_class = CreditSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Admins see all credits, users see only their own."""
        user = self.request.user
        if user.role == User.Role.ADMIN:
            return Credit.objects.all()
        return Credit.objects.filter(user=user)


class CreditPaymentView(generics.GenericAPIView):
    """
    View for a user to make a payment on an active credit.
    """
    serializer_class = CreditPaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        payment_amount = serializer.validated_data['amount']
        user = request.user
        credit_pk = self.kwargs.get('pk')

        with db_transaction.atomic():
            try:
                # Lock both user and credit to prevent race conditions
                user = User.objects.select_for_update().get(pk=user.pk)
                credit = Credit.objects.select_for_update().get(pk=credit_pk, user=user)
            except Credit.DoesNotExist:
                return Response({"error": "Credit not found or you do not have permission to access it."}, status=status.HTTP_404_NOT_FOUND)

            if credit.status != Credit.Status.ACTIVE:
                return Response({"error": f"You can only make payments on ACTIVE credits. This credit is {credit.status}."}, status=status.HTTP_400_BAD_REQUEST)
            
            if payment_amount > user.balance:
                return Response({"error": "Insufficient balance to make this payment."}, status=status.HTTP_400_BAD_REQUEST)

            # Ensure payment does not exceed the debt
            actual_payment = min(payment_amount, credit.current_debt)

            # Update balances
            user.balance -= actual_payment
            credit.current_debt -= actual_payment

            # If debt is paid off, update status
            if credit.current_debt <= 0:
                credit.status = Credit.Status.PAID
                credit.current_debt = 0 # Ensure it's not negative

            user.save(update_fields=['balance'])
            credit.save(update_fields=['current_debt', 'status'])

            Transaction.objects.create(user=user, type=Transaction.Type.PAYMENT, amount=actual_payment, comments=f"Payment for Credit #{credit.id}")

        response_serializer = CreditSerializer(credit)
        return Response(response_serializer.data, status=status.HTTP_200_OK)


class CreditFullRepaymentView(generics.GenericAPIView):
    """
    View for a user to fully repay an active credit.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CreditSerializer # For output

    def post(self, request, *args, **kwargs):
        user = request.user
        credit_pk = self.kwargs.get('pk')

        with db_transaction.atomic():
            try:
                # Lock both user and credit to prevent race conditions
                user = User.objects.select_for_update().get(pk=user.pk)
                credit = Credit.objects.select_for_update().get(pk=credit_pk, user=user)
            except Credit.DoesNotExist:
                return Response({"error": "Credit not found or you do not have permission to access it."}, status=status.HTTP_404_NOT_FOUND)

            if credit.status != Credit.Status.ACTIVE:
                return Response({"error": f"You can only repay ACTIVE credits. This credit is {credit.status}."}, status=status.HTTP_400_BAD_REQUEST)

            repayment_amount = credit.current_debt
            if repayment_amount <= 0:
                return Response({"error": "This credit has no outstanding debt."}, status=status.HTTP_400_BAD_REQUEST)

            if user.balance < repayment_amount:
                return Response({"error": f"Insufficient balance. Required: {repayment_amount}, Available: {user.balance}"}, status=status.HTTP_400_BAD_REQUEST)

            # Update balances and status
            user.balance -= repayment_amount
            credit.current_debt = 0
            credit.status = Credit.Status.PAID

            user.save(update_fields=['balance'])
            credit.save(update_fields=['current_debt', 'status'])

            Transaction.objects.create(user=user, type=Transaction.Type.PAYMENT, amount=repayment_amount, comments=f"Full repayment for Credit #{credit.id}")

        response_serializer = self.get_serializer(credit)
        return Response(response_serializer.data, status=status.HTTP_200_OK)

class CreditPartialRepaymentView(generics.GenericAPIView):
    """
    View for a user to make a partial early repayment on a credit,
    which will trigger a recalculation of the monthly payment.
    """
    serializer_class = CreditPaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        payment_amount = serializer.validated_data['amount']
        user = request.user
        credit_pk = self.kwargs.get('pk')

        with db_transaction.atomic():
            try:
                user = User.objects.select_for_update().get(pk=user.pk)
                credit = Credit.objects.select_for_update().get(pk=credit_pk, user=user)
            except Credit.DoesNotExist:
                return Response({"error": "Credit not found or you do not have permission to access it."}, status=status.HTTP_404_NOT_FOUND)

            if credit.status != Credit.Status.ACTIVE:
                return Response({"error": f"You can only make payments on ACTIVE credits. This credit is {credit.status}."}, status=status.HTTP_400_BAD_REQUEST)
            
            if payment_amount > user.balance:
                return Response({"error": "Insufficient balance to make this payment."}, status=status.HTTP_400_BAD_REQUEST)

            if payment_amount >= credit.current_debt:
                return Response({"error": "Payment amount is greater than or equal to the current debt. Use the 'repay-full' endpoint instead."}, status=status.HTTP_400_BAD_REQUEST)

            # --- Apply payment and recalculate monthly payment ---
            user.balance -= payment_amount
            credit.current_debt -= payment_amount

            # Recalculate monthly payment based on the new principal (current_debt)
            # Note: A more accurate calculation would use the remaining term, not the original term.
            # This is a simplification.
            monthly_rate = (credit.interest_rate / 100) / 12
            n_months = credit.months
            if n_months > 0 and monthly_rate > 0:
                annuity_factor = (monthly_rate * (1 + monthly_rate) ** n_months) / ((1 + monthly_rate) ** n_months - 1)
                new_monthly_payment = credit.current_debt * annuity_factor
                credit.monthly_payment = new_monthly_payment

            user.save(update_fields=['balance'])
            credit.save(update_fields=['current_debt', 'monthly_payment'])

            Transaction.objects.create(user=user, type=Transaction.Type.PAYMENT, amount=payment_amount, comments=f"Partial early repayment for Credit #{credit.id}")

        response_serializer = CreditSerializer(credit)
        return Response(response_serializer.data, status=status.HTTP_200_OK)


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
        with db_transaction.atomic():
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
        with db_transaction.atomic():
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


class LoginView(generics.GenericAPIView):
    """
    Custom view for user login to obtain a JWT token.
    """
    permission_classes = [permissions.AllowAny]
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        
        # Manually create JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({'token': str(refresh.access_token)})
