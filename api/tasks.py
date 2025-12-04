from django.utils import timezone
from django.db import transaction as db_transaction
from decimal import Decimal

from .models import User, Credit, Microloan, Transaction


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

    # Define rates (these could be in settings or a separate config model)
    DEPOSIT_INTEREST_RATE = Decimal("0.0001")  # 0.01% per minute (for example)

    # --- 1. Add interest to deposits ---
    # select_for_update locks the rows to prevent race conditions with other processes
    for user in User.objects.select_for_update().filter(balance__gt=0):
        interest_amount = user.balance * DEPOSIT_INTEREST_RATE
        if interest_amount > 0:
            user.balance += interest_amount
            users_to_update.append(user)
            transactions_to_create.append(Transaction(
                user=user,
                type=Transaction.Type.DEPOSIT,
                amount=interest_amount,
                comments="Interest added to balance",
            ))
            print(f"User {user.username}: Queued {interest_amount:.2f} interest to balance.")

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

    # --- 3. Update microloan penalties and statuses ---
    now = timezone.now()
    for microloan in Microloan.objects.select_for_update().filter(
        status__in=[Microloan.Status.ACTIVE, Microloan.Status.OVERDUE], due_date__lt=now
    ):
        # If active and overdue, change status
        if microloan.status == Microloan.Status.ACTIVE:
            microloan.status = Microloan.Status.OVERDUE
            print(f"Microloan {microloan.id}: Queued status change to OVERDUE.")

        # Apply penalty if overdue
        if microloan.status == Microloan.Status.OVERDUE:
            penalty_amount = (
                microloan.current_debt * (microloan.penalty_rate / Decimal("100")) / Decimal("1440")
            )  # Per minute penalty
            if penalty_amount > 0:
                microloan.current_debt += penalty_amount
                transactions_to_create.append(Transaction(
                    user=microloan.user,
                    type=Transaction.Type.MICROLOAN,
                    amount=penalty_amount,
                    comments=f"Penalty applied to Microloan ID {microloan.id}",
                ))
                print(f"Microloan {microloan.id}: Queued {penalty_amount:.2f} penalty. New debt: {microloan.current_debt:.2f}")
        
        microloans_to_update.append(microloan)

    # --- 4. Execute bulk operations ---
    if users_to_update:
        User.objects.bulk_update(users_to_update, ["balance"])
        print(f"Bulk updated {len(users_to_update)} user balances.")
    if credits_to_update:
        Credit.objects.bulk_update(credits_to_update, ["current_debt"])
        print(f"Bulk updated {len(credits_to_update)} credit debts.")
    if microloans_to_update:
        Microloan.objects.bulk_update(microloans_to_update, ["status", "current_debt"])
        print(f"Bulk updated {len(microloans_to_update)} microloan statuses/debts.")
    if transactions_to_create:
        Transaction.objects.bulk_create(transactions_to_create)
        print(f"Bulk created {len(transactions_to_create)} transactions.")

    print(f"Finished interest calculation and penalty update at {timezone.now()}")
