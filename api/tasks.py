from django.utils import timezone
from django.db import transaction as db_transaction
from decimal import Decimal

from .models import User, Credit, Microloan, Transaction


def calculate_interest_and_penalties():
    """
    Background task to:
    - Add interest to deposits (user balances)
    - Update credit debts
    - Update microloan penalties and statuses
    - Log all relevant operations as transactions.
    """
    print(f"Running interest calculation and penalty update at {timezone.now()}")

    # Define rates (these could be in settings or a separate config model)
    DEPOSIT_INTEREST_RATE = Decimal('0.0001')  # 0.01% per minute (for example)
    CREDIT_MONTHLY_INTEREST_RATE = Decimal('0.01') # 1% per month, applied proportionally per minute
    MICROLOAN_DAILY_PENALTY_RATE = Decimal('0.001') # 0.1% per day, applied proportionally per minute

    # --- 1. Add interest to deposits ---
    for user in User.objects.filter(balance__gt=0):
        with db_transaction.atomic():
            interest_amount = user.balance * DEPOSIT_INTEREST_RATE
            if interest_amount > 0:
                user.balance += interest_amount
                user.save(update_fields=['balance'])
                Transaction.objects.create(
                    user=user,
                    type=Transaction.Type.DEPOSIT,
                    amount=interest_amount,
                    comments="Interest added to balance"
                )
                print(f"User {user.username}: Added {interest_amount:.2f} interest to balance.")

    # --- 2. Update credit debts ---
    # Assuming monthly interest is applied proportionally per minute
    # For simplicity, let's apply a small fraction of monthly interest every minute
    # A more robust solution would track last applied date and apply full monthly interest once a month.
    for credit in Credit.objects.filter(status=Credit.Status.ACTIVE, current_debt__gt=0):
        with db_transaction.atomic():
            # Example: 1/30th of monthly interest applied daily, then 1/1440th of daily interest per minute
            # This is a simplification. Real-world would be more complex.
            proportional_interest = credit.current_debt * (credit.interest_rate / Decimal('100')) / Decimal('30') / Decimal('1440')
            if proportional_interest > 0:
                credit.current_debt += proportional_interest
                credit.save(update_fields=['current_debt'])
                Transaction.objects.create(
                    user=credit.user,
                    type=Transaction.Type.CREDIT,
                    amount=proportional_interest,
                    comments=f"Interest applied to Credit ID {credit.id}"
                )
                print(f"Credit {credit.id}: Applied {proportional_interest:.2f} interest. New debt: {credit.current_debt:.2f}")

    # --- 3. Update microloan penalties and statuses ---
    now = timezone.now()
    for microloan in Microloan.objects.filter(status__in=[Microloan.Status.ACTIVE, Microloan.Status.OVERDUE], due_date__lt=now):
        with db_transaction.atomic():
            # If active and overdue, change status
            if microloan.status == Microloan.Status.ACTIVE:
                microloan.status = Microloan.Status.OVERDUE
                print(f"Microloan {microloan.id}: Changed status to OVERDUE.")

            # Apply penalty if overdue
            if microloan.status == Microloan.Status.OVERDUE:
                penalty_amount = microloan.current_debt * (microloan.penalty_rate / Decimal('100')) / Decimal('1440') # Per minute penalty
                if penalty_amount > 0:
                    microloan.current_debt += penalty_amount
                    Transaction.objects.create(
                        user=microloan.user,
                        type=Transaction.Type.MICROLOAN,
                        amount=penalty_amount,
                        comments=f"Penalty applied to Microloan ID {microloan.id}"
                    )
                    print(f"Microloan {microloan.id}: Applied {penalty_amount:.2f} penalty. New debt: {microloan.current_debt:.2f}")
            
            microloan.save(update_fields=['status', 'current_debt'])

    print(f"Finished interest calculation and penalty update at {timezone.now()}")


# Schedule the task to run every minute
# NOTE: Scheduling tasks at the module level can cause issues during startup.
# It's better to run this from a management command or the Django shell one time.
# from django_q.tasks import schedule, Schedule
#
# if not Schedule.objects.filter(name='interest_and_penalties_calculator').exists():
#     schedule(
#         'api.tasks.calculate_interest_and_penalties',
#         name='interest_and_penalties_calculator',
#         schedule_type=Schedule.MINUTELY,
#         repeats=-1 # Run indefinitely
#     )