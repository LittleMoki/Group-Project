from django.utils import timezone
from django.db import transaction as db_transaction
from django.db.models import Sum, F
from decimal import Decimal
from django.conf import settings
from dateutil.relativedelta import relativedelta

from .models import User, Credit, Transaction


def check_and_lock_user_for_debt(user):
    """Checks user's total debt and locks or unlocks the account based on the debt limit and balance."""
    total_debt = (Credit.objects.filter(user=user, status__in=[Credit.Status.ACTIVE, Credit.Status.OVERDUE]).aggregate(total=Sum('current_debt'))['total'] or 0)

    # Determine if the user *should* be locked based on current conditions
    should_be_locked = total_debt > Decimal(settings.DEBT_LIMIT) and user.balance < total_debt

    if not user.is_locked and should_be_locked:
        # Lock the user if they are not locked but should be
        user.is_locked = True
        user.save(update_fields=['is_locked'])
        print(f"User {user.username} has been LOCKED due to exceeding debt limit ({total_debt}) with insufficient balance ({user.balance}).")
    elif user.is_locked and not should_be_locked:
        # Unlock the user if they are locked but no longer meet the lock conditions
        user.is_locked = False
        user.save(update_fields=['is_locked'])
        print(f"User {user.username} has been UNLOCKED. Debt is now {total_debt}.")

@db_transaction.atomic
def calculate_interest_and_penalties():
    """
    Optimized background task using bulk operations to:
    - Add interest to deposits (user balances)
    - Update credit debts
    - Log all relevant operations as transactions.
    This function is wrapped in a single atomic transaction.
    """
    print(f"Running interest calculation and penalty update at {timezone.now()}")

    # --- Prepare lists for bulk operations ---
    users_to_update = []
    credits_to_update = []
    transactions_to_create = []

    # --- Define dynamic rate modifiers ---
    # Rate decreases by 1% for on-time payment
    INTEREST_REDUCTION_FACTOR = Decimal("0.99")
    # Penalty rate increases by 10% for missed payment
    PENALTY_INCREASE_FACTOR = Decimal("1.10")

    # --- 2. Update credit debts ---
    # A more robust solution would track last applied date. This is a simplification.
    for credit in Credit.objects.select_for_update().filter(
        status=Credit.Status.ACTIVE, current_debt__gt=0
    ):
        # Proportional interest per minute (simplified)
        proportional_interest = (
            credit.current_debt * (credit.interest_rate / Decimal("100")) / Decimal("43200") # 30 days * 1440 minutes
        )
        if proportional_interest > 0:
            credit.current_debt += proportional_interest
            credits_to_update.append(credit)
            print(f"Credit {credit.id}: Queued {proportional_interest:.2f} interest. New debt: {credit.current_debt:.2f}")
        check_and_lock_user_for_debt(credit.user)

    # --- 2.2. Process automatic credit payments ---
    today = timezone.now().date()
    for credit in Credit.objects.select_for_update().filter(
        status=Credit.Status.ACTIVE, next_payment_date__lte=today, current_debt__gt=0
    ):
        user = credit.user
        payment_amount = credit.monthly_payment

        if user.balance >= payment_amount:
            # Sufficient funds: process payment
            user.balance -= payment_amount
            credit.current_debt -= payment_amount
            # Schedule next payment exactly one month from the current payment date
            # This maintains a fixed day of the month for payments.
            credit.next_payment_date += relativedelta(months=1)

            # --- REWARD: Lower interest rate for on-time payment ---
            new_interest_rate = credit.interest_rate * INTEREST_REDUCTION_FACTOR
            credit.interest_rate = max(new_interest_rate, Decimal("1.00")) # Set a minimum rate of 1%
            print(f"Credit #{credit.id}: Rewarded on-time payment. Interest rate lowered to {credit.interest_rate:.2f}%.")

            if credit.current_debt <= 0:
                credit.status = Credit.Status.PAID
                credit.current_debt = 0

            users_to_update.append(user)
            credits_to_update.append(credit)
            transactions_to_create.append(Transaction(
                user=user, type=Transaction.Type.PAYMENT, amount=payment_amount,
                comments=f"Automatic monthly payment for Credit #{credit.id}"
            ))
            print(f"User {user.username}: Automatically deducted {payment_amount} for Credit #{credit.id}")
        else:
            # Insufficient funds: apply penalty and mark as overdue
            credit.status = Credit.Status.OVERDUE
            
            # --- PENALTY: Increase penalty rate for missed payment ---
            new_penalty_rate = credit.penalty_rate * PENALTY_INCREASE_FACTOR
            credit.penalty_rate = min(new_penalty_rate, Decimal("99.00")) # Set a maximum rate of 99%
            print(f"Credit #{credit.id}: Missed payment. Penalty rate increased to {credit.penalty_rate:.2f}%.")

            credits_to_update.append(credit)
            print(f"User {user.username}: Insufficient funds for Credit #{credit.id} payment. Marked as OVERDUE.")
            # The penalty will be applied in the next section (2.5)

        check_and_lock_user_for_debt(user)

    # --- 2.5. Update Credit penalties and statuses ---
    now = timezone.now()
    today = now.date()
    # --- 4. Execute bulk operations ---
    if users_to_update:
        User.objects.bulk_update(users_to_update, ["balance"])
        print(f"Bulk updated {len(users_to_update)} user balances.")
    if credits_to_update:
        Credit.objects.bulk_update(credits_to_update, ["current_debt", "status", "last_penalty_date", "next_payment_date", "interest_rate", "penalty_rate"])
        print(f"Bulk updated {len(credits_to_update)} credit debts.")
    if transactions_to_create:
        Transaction.objects.bulk_create(transactions_to_create)
        print(f"Bulk created {len(transactions_to_create)} transactions.")

    print(f"Finished interest calculation update at {timezone.now()}")
