from rest_framework import generics, permissions
from .models import User, Credit, Transaction, Card
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import (
    UserSerializer,
    UserRegistrationSerializer,
    AdminUserUpdateSerializer,
    AdminCreditUpdateSerializer,
    AdminCardUpdateSerializer,
    CreditSerializer,
    CreditPaymentSerializer,
    TransactionSerializer,
    DepositSerializer,
    WithdrawSerializer,
    LoginSerializer,
    CardSerializer,
    CardTransferSerializer,
    CreditFullRepaymentSerializer

)
from .permissions import IsAdminRole
from datetime import timedelta
from rest_framework import status
from django.db import transaction as db_transaction
from django.utils import timezone
from dateutil.relativedelta import relativedelta
from .tasks import check_and_lock_user_for_debt
from rest_framework_simplejwt.tokens import RefreshToken
import random


def generate_unique_card_number():
    """Generates a unique 16-digit card number."""
    while True:
        card_number = "".join([str(random.randint(0, 9)) for _ in range(16)])
        if not Card.objects.filter(card_number=card_number).exists():
            return card_number


class UserListView(generics.ListAPIView):
    """View to list all users."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminRole] # Only admins can see the full user list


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
        
        # 1. Создаем токен для аутентифицированного пользователя
        refresh = RefreshToken.for_user(user)
        
        # 2. Добавляем кастомные данные в токен
        refresh.access_token["role"] = user.role
        
        # 3. Возвращаем access_token в виде строки
        return Response({'token': str(refresh.access_token)}, status=status.HTTP_200_OK)


class UserRegistrationView(generics.CreateAPIView):
    """View to create/register a new user."""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        refresh = RefreshToken.for_user(user)
        
        # Add custom claims to the token, just like in LoginView
        refresh.access_token["username"] = user.username
        refresh.access_token["role"] = user.role
        
        headers = self.get_success_headers(serializer.data)
        return Response({'token': str(refresh.access_token)}, status=status.HTTP_201_CREATED, headers=headers)


class UserProfileView(generics.RetrieveAPIView):
    """
    View for an authenticated user to retrieve their own profile details.
    """
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = self.request.user
        # Принудительно ограничиваем рейтинг максимальным значением 20
        if user.rating > 100:
            user.rating = 100
            # Сохраняем изменение в базе данных, если оно было необходимо
            user.save(update_fields=['rating'])
            
        serializer = self.get_serializer(user)
        return Response(serializer.data)

class AdminUserDetailUpdateView(generics.RetrieveUpdateAPIView):
    """View for an Admin to retrieve and update a user's details."""
    queryset = User.objects.all()
    serializer_class = AdminUserUpdateSerializer
    permission_classes = [IsAdminRole]


class AdminCreditManageView(generics.UpdateAPIView):
    """
    View for an Admin to manage a credit:
    - Approve/Reject a PENDING application.
    - Update rates for an ACTIVE credit.
    """
    queryset = Credit.objects.all()
    serializer_class = AdminCreditUpdateSerializer
    permission_classes = [IsAdminRole]

    def update(self, request, *args, **kwargs):
        credit = self.get_object()
        new_status = request.data.get('status') # For approval/rejection

        # --- Logic for PENDING credits (Approve/Reject) ---
        if credit.status == Credit.Status.PENDING:
            if new_status not in [Credit.Status.APPROVED, Credit.Status.REJECTED]:
                return Response({"error": "For a PENDING credit, status must be 'APPROVED' or 'REJECTED'."}, status=status.HTTP_400_BAD_REQUEST)
            
            if new_status == Credit.Status.REJECTED:
                return self.reject_credit(credit)

            # --- Logic for approving and disbursing funds ---
            with db_transaction.atomic():
                user = credit.user
                # Find a card to deposit the credit amount.
                card_to_deposit = credit.card
                if not card_to_deposit:
                    return Response({"error": "The card associated with this credit no longer exists."}, status=status.HTTP_400_BAD_REQUEST)
                if card_to_deposit.status != Card.Status.ACTIVE:
                    return Response({"error": "The card associated with this credit is not active."}, status=status.HTTP_400_BAD_REQUEST)
                
                # Update card's balance
                card_to_deposit.balance += credit.amount
                card_to_deposit.save(update_fields=['balance'])

                # Update credit details
                credit.status = Credit.Status.ACTIVE
                credit.current_debt = credit.amount
                # Set the first payment date
                credit.next_payment_date = (timezone.now().date() + relativedelta(months=1))
                # Set the final due date for the credit
                credit.due_date = timezone.now() + timedelta(days=credit.months * 30) # Approximation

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

                # Create a transaction record for the disbursement
                Transaction.objects.create(
                    user=user,
                    type=Transaction.Type.DEPOSIT, # Or a new 'CREDIT_DISBURSEMENT' type
                    amount=credit.amount,
                    to_card=card_to_deposit,
                    status=Transaction.Status.SUCCESSFUL,
                    comments=f"Credit #{credit.id} approved and disbursed."
                )
                # Save all changes to the credit object at the end of the transaction block
                credit.save(update_fields=['status', 'current_debt', 'monthly_payment', 'due_date', 'next_payment_date'])
            
            # Use the full CreditSerializer to show the updated credit object
            response_serializer = CreditSerializer(credit)
            return Response(response_serializer.data, status=status.HTTP_200_OK)

        # --- Logic for ACTIVE credits (Update rates) ---
        elif credit.status == Credit.Status.ACTIVE:
            # For active credits, we only allow updating rates, not status.
            if 'status' in request.data:
                return Response({"error": "Cannot change the status of an ACTIVE credit here."}, status=status.HTTP_400_BAD_REQUEST)
            
            # Use the default update logic from the parent class, which will use our serializer
            return super().update(request, *args, **kwargs)
        
        # For any other status (REJECTED, PAID, etc.), no changes are allowed.
        else:
            return Response(
                {"error": f"No modifications are allowed for a credit with status '{credit.status}'."},
                status=status.HTTP_400_BAD_REQUEST
            )

    def reject_credit(self, credit):
        """Helper method to handle rejection."""
        credit.status = Credit.Status.REJECTED
        credit.save(update_fields=['status'])
        response_serializer = CreditSerializer(credit)
        return Response(response_serializer.data, status=status.HTTP_200_OK)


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
        if self.request.user.is_locked:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Your account is locked. You cannot apply for new credits.")

        card = serializer.validated_data.pop('card_id')
        # Устанавливаем процентную ставку по умолчанию 20%
        serializer.save(user=self.request.user, card=card, interest_rate=20.0)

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
        card_id = serializer.validated_data['card_id']
        user = request.user
        credit_pk = self.kwargs.get('pk')

        with db_transaction.atomic():
            try:
                # Lock both user and credit to prevent race conditions
                credit = Credit.objects.select_for_update().get(pk=credit_pk)
                card = Card.objects.select_for_update().get(pk=card_id, user=user)
            except Credit.DoesNotExist:
                return Response({"error": f"Credit with ID {credit_pk} not found."}, status=status.HTTP_404_NOT_FOUND)
            except Card.DoesNotExist:
                return Response({"error": "Card not found or does not belong to you."}, status=status.HTTP_404_NOT_FOUND)

            
            if credit.status not in [Credit.Status.ACTIVE, Credit.Status.OVERDUE]:
                return Response({"error": f"You can only make payments on ACTIVE or OVERDUE credits. This credit is {credit.status}."}, status=status.HTTP_400_BAD_REQUEST)
            
            if card.status != Card.Status.ACTIVE:
                return Response({"error": "Payment card is not active."}, status=status.HTTP_400_BAD_REQUEST)

            if payment_amount > card.balance:
                return Response({"error": "Insufficient balance on the selected card to make this payment."}, status=status.HTTP_400_BAD_REQUEST)

            # Ensure payment does not exceed the debt
            actual_payment = min(payment_amount, credit.current_debt)

            # Update balances
            card.balance -= actual_payment
            card.save(update_fields=['balance'])
            credit.current_debt -= actual_payment

            # If debt is paid off, update status
            if credit.current_debt <= 0:
                credit.status = Credit.Status.PAID
                credit.current_debt = 0 # Ensure it's not negative
                # Add 10 points for full repayment
                user.rating += 10
            else:
                # Add 2 points for a partial payment
                user.rating += 2

            user.save(update_fields=['rating'])
            credit.save(update_fields=['current_debt', 'status'])

            Transaction.objects.create(
                user=user,
                type=Transaction.Type.PAYMENT,
                amount=actual_payment,
                from_card=card,
                comments=f"Payment for Credit #{credit.id} from card {card.card_number}"
            )

            # Check if the user can be unlocked after payment
            check_and_lock_user_for_debt(user)

        response_serializer = CreditSerializer(credit)
        return Response(response_serializer.data, status=status.HTTP_200_OK)


class CreditFullRepaymentView(generics.GenericAPIView):
    """
    View for a user to fully repay an active credit.
    """
    serializer_class = CreditFullRepaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs): # Expects card_id in request body
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        credit_pk = self.kwargs.get('pk')
        card_id = serializer.validated_data['card_id']

        with db_transaction.atomic():
            try:
                # Lock both user and credit to prevent race conditions
                credit = Credit.objects.select_for_update().get(pk=credit_pk)
                card = Card.objects.select_for_update().get(pk=card_id, user=user)
            except Credit.DoesNotExist:
                return Response({"error": f"Credit with ID {credit_pk} not found."}, status=status.HTTP_404_NOT_FOUND)
            except Card.DoesNotExist:
                return Response({"error": "Card not found or does not belong to you."}, status=status.HTTP_404_NOT_FOUND)
            
            if card.user != user:
                return Response({"error": "The selected card does not belong to you."}, status=status.HTTP_403_FORBIDDEN)

            if card.status != Card.Status.ACTIVE:
                return Response({"error": "Payment card is not active."}, status=status.HTTP_400_BAD_REQUEST)

            if credit.status != Credit.Status.ACTIVE:
                return Response({"error": f"You can only repay ACTIVE credits. This credit is {credit.status}."}, status=status.HTTP_400_BAD_REQUEST)

            repayment_amount = credit.current_debt
            if repayment_amount <= 0:
                return Response({"error": "This credit has no outstanding debt."}, status=status.HTTP_400_BAD_REQUEST)

            if card.balance < repayment_amount:
                return Response({"error": f"Insufficient balance on card. Required: {repayment_amount}, Available: {card.balance}"}, status=status.HTTP_400_BAD_REQUEST)

            # Update balances and status
            card.balance -= repayment_amount
            credit.current_debt = 0
            credit.status = Credit.Status.PAID

            # Add 10 points for full repayment
            user.rating += 10
            user.save(update_fields=['rating'])
            card.save(update_fields=['balance'])
            credit.save(update_fields=['current_debt', 'status'])
            Transaction.objects.create(
                user=user, type=Transaction.Type.PAYMENT, amount=repayment_amount,
                from_card=card, comments=f"Full repayment for Credit #{credit.id} from card {card.card_number}"
            )

            # Check if the user can be unlocked after full repayment
            check_and_lock_user_for_debt(user)

        output_serializer = CreditSerializer(credit)
        return Response(output_serializer.data, status=status.HTTP_200_OK)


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
        card_id = serializer.validated_data['card_id']

        # Use a database transaction to ensure atomicity
        with db_transaction.atomic():
            try:
                card = Card.objects.select_for_update().get(pk=card_id, user=user)
            except Card.DoesNotExist:
                return Response({"error": "Card not found or does not belong to you."}, status=status.HTTP_404_NOT_FOUND)

            if card.status != Card.Status.ACTIVE:
                return Response({"error": "Cannot deposit to a non-active card."}, status=status.HTTP_400_BAD_REQUEST)

            card.balance += amount
            card.save(update_fields=['balance'])

            Transaction.objects.create(
                user=user,
                type=Transaction.Type.DEPOSIT,
                amount=amount,
                status=Transaction.Status.SUCCESSFUL,
                comments=f"Deposit of {amount} successful."
            )
        
        return Response(
            {
                "card_number": f"{card.card_number}",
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
        card_id = serializer.validated_data['card_id']

        # Use a database transaction to ensure atomicity
        with db_transaction.atomic():
            try:
                card = Card.objects.select_for_update().get(pk=card_id, user=user)
            except Card.DoesNotExist:
                return Response({"error": "Card not found or does not belong to you."}, status=status.HTTP_404_NOT_FOUND)

            if user.is_locked:
                return Response(
                    {"error": "Your account is locked. Withdrawals are disabled."},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            if card.status != Card.Status.ACTIVE:
                return Response({"error": "Cannot withdraw from a non-active card."}, status=status.HTTP_400_BAD_REQUEST)

            if card.balance < amount:
                return Response(
                    {"error": "Insufficient balance on the selected card."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            card.balance -= amount
            card.save(update_fields=['balance'])

            Transaction.objects.create(
                user=user,
                type=Transaction.Type.WITHDRAW,
                amount=amount,
                status=Transaction.Status.SUCCESSFUL,
                comments=f"Withdrawal of {amount} successful."
            )
            
        return Response(
            {
                "card_number": f"{card.card_number}",
                "balance": f"{user.balance}",
                "amount":f"{amount}",
                "status": f"{Transaction.Status.SUCCESSFUL}",
                "comments":f"Withdrawal of {amount} successful."
            },
            status=status.HTTP_200_OK
        )


class CardListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CardSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.ADMIN:
            return Card.objects.all()
        return Card.objects.filter(user=user)

    def perform_create(self, serializer):
        card_number = generate_unique_card_number()
        serializer.save(user=self.request.user, card_number=card_number)

class AdminCardManageView(generics.UpdateAPIView):
    queryset = Card.objects.all()
    serializer_class = AdminCardUpdateSerializer
    permission_classes = [IsAdminRole]


class CardDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    View for a user to retrieve, update, or delete a specific card.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CardSerializer

    def get_queryset(self):
        """Users can only access their own cards."""
        return Card.objects.filter(user=self.request.user)
    def delete (self, request, *args, **kwargs):
        card = self.get_object()
        if card.balance > 0:
            return Response({"error": "Cannot delete a card with a non-zero balance."}, status=status.HTTP_400_BAD_REQUEST)
        super().delete(request, *args, **kwargs)
        return Response({"message": "Card deleted successfully."}, status=status.HTTP_200_OK,  )
    
class CardTransferView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CardTransferSerializer

    def post(self, request, *args, **kwargs):
        if request.user.is_locked:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Your account is locked. Card transfers are disabled.")

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = serializer.save()
        return Response(result, status=status.HTTP_200_OK)