from django.utils import timezone
from django.db import transaction as db_transaction
from django.db.models import Sum
from decimal import Decimal
from django.conf import settings

from .models import User, Credit, Microloan, Transaction


def check_and_lock_user_for_debt(user):
    """Checks user's total debt and locks the account if it exceeds the limit and balance is insufficient."""
    if user.is_locked:
        return # Already locked, no need to check

    total_debt = (Credit.objects.filter(user=user, status__in=[Credit.Status.ACTIVE, Credit.Status.OVERDUE]).aggregate(total=Sum('current_debt'))['total'] or 0) + \
                 (Microloan.objects.filter(user=user, status__in=[Microloan.Status.ACTIVE, Microloan.Status.OVERDUE]).aggregate(total=Sum('current_debt'))['total'] or 0)

    if total_debt > Decimal(settings.DEBT_LIMIT) and user.balance < total_debt:
        user.is_locked = True
        user.save(update_fields=['is_locked'])
        print(f"User {user.username} has been locked due to exceeding debt limit ({total_debt}) with insufficient balance ({user.balance}).")

@db_transaction.atomic
def calculate_interest_and_penalties():
    """
    Optimized background task using bulk operations to:
    - Add interest to deposits (user balances)
    - Update credit debts
    - Update microloan penalties and statuses
    - Log all relevant operations as transactions.
    This function is wrapped in a single atomic transaction.
    """
    print(f"Running interest calculation and penalty update at {timezone.now()}")

    # --- Prepare lists for bulk operations ---
    users_to_update = []
    credits_to_update = []
    microloans_to_update = []
    transactions_to_create = []

    # --- Define dynamic rate modifiers ---
    # Rate decreases by 1% for on-time payment
    INTEREST_REDUCTION_FACTOR = Decimal("0.99")
    # Penalty rate increases by 10% for missed payment
    PENALTY_INCREASE_FACTOR = Decimal("1.10")

    # --- 1. Add interest to deposits (DISABLED) ---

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
            transactions_to_create.append(Transaction(
                user=credit.user,
                type=Transaction.Type.CREDIT_INTEREST,
                amount=proportional_interest,
                comments=f"Interest applied to Credit ID {credit.id}",
            ))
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
            credit.next_payment_date += timedelta(days=30) # Schedule next payment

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
    for credit in Credit.objects.select_for_update().filter(
        status__in=[Credit.Status.ACTIVE, Credit.Status.OVERDUE], due_date__lt=now, current_debt__gt=0
    ):
        made_change = False
        if credit.status == Credit.Status.ACTIVE:
            credit.status = Credit.Status.OVERDUE
            made_change = True
            print(f"Credit {credit.id}: Queued status change to OVERDUE.")

        if credit.status == Credit.Status.OVERDUE and credit.last_penalty_date != today:
            # Daily penalty based on a percentage of the remaining debt
            # Assuming penalty_rate is an ANNUAL rate. We calculate the daily penalty.
            penalty_amount = credit.current_debt * (credit.penalty_rate / Decimal("100") / Decimal("365"))
            if penalty_amount > 0:
                credit.last_penalty_date = today
                made_change = True

                user = credit.user
                if user.balance >= penalty_amount:
                    # Sufficient funds to pay the penalty
                    user.balance -= penalty_amount
                    # The debt doesn't increase because the penalty is paid off immediately
                    users_to_update.append(user)
                    transactions_to_create.append(Transaction(user=user, type=Transaction.Type.CREDIT_PENALTY, amount=penalty_amount, comments=f"Overdue penalty for Credit #{credit.id} - PAID"))
                    print(f"Credit #{credit.id}: Penalty of {penalty_amount:.2f} was charged and paid from balance.")
                else:
                    # Insufficient funds, penalty is added to the debt
                    credit.current_debt += penalty_amount
                    transactions_to_create.append(Transaction(user=user, type=Transaction.Type.CREDIT_PENALTY, amount=penalty_amount, comments=f"Overdue penalty for Credit #{credit.id} - UNPAID"))
                    print(f"Credit #{credit.id}: Penalty of {penalty_amount:.2f} was added to debt due to insufficient funds.")

        if made_change:
            credits_to_update.append(credit)
            check_and_lock_user_for_debt(credit.user)

    # --- 3. Update microloan penalties and statuses ---
    now = timezone.now()
    today = now.date()
    for microloan in Microloan.objects.select_for_update().filter(
        status__in=[Microloan.Status.ACTIVE, Microloan.Status.OVERDUE], due_date__lt=now
    ):
        made_change = False
        # If active and overdue, change status
        if microloan.status == Microloan.Status.ACTIVE:
            microloan.status = Microloan.Status.OVERDUE
            made_change = True
            print(f"Microloan {microloan.id}: Queued status change to OVERDUE.")

        # Apply penalty if overdue and if it hasn't been applied today
        if microloan.status == Microloan.Status.OVERDUE and microloan.last_penalty_date != today:
            penalty_amount = (
                microloan.amount * (microloan.penalty_rate / Decimal("100"))
            )  # Daily penalty based on original amount
            if penalty_amount > 0:
                microloan.current_debt += penalty_amount
                microloan.last_penalty_date = today
                made_change = True
                transactions_to_create.append(Transaction(
                    user=microloan.user,
                    type=Transaction.Type.MICROLOAN_PENALTY,
                    amount=penalty_amount,
                    comments=f"Overdue penalty for Microloan #{microloan.id}",
                ))
                print(f"Microloan {microloan.id}: Queued {penalty_amount:.2f} penalty. New debt: {microloan.current_debt:.2f}")
        
        if made_change:
            microloans_to_update.append(microloan)
            check_and_lock_user_for_debt(microloan.user)

    # --- 4. Execute bulk operations ---
    if users_to_update:
        User.objects.bulk_update(users_to_update, ["balance"])
        print(f"Bulk updated {len(users_to_update)} user balances.")
    if credits_to_update:
        Credit.objects.bulk_update(credits_to_update, ["current_debt", "status", "last_penalty_date", "next_payment_date", "interest_rate", "penalty_rate"])
        print(f"Bulk updated {len(credits_to_update)} credit debts.")
    if microloans_to_update:
        Microloan.objects.bulk_update(microloans_to_update, ["status", "current_debt", "last_penalty_date"])
        print(f"Bulk updated {len(microloans_to_update)} microloan statuses/debts.")
    if transactions_to_create:
        Transaction.objects.bulk_create(transactions_to_create)
        print(f"Bulk created {len(transactions_to_create)} transactions.")

    print(f"Finished interest calculation and penalty update at {timezone.now()}")
