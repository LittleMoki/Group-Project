from django.utils import timezone
from django.db import transaction as db_transaction
from django.db.models import Sum, F
from decimal import Decimal
from django.conf import settings
from dateutil.relativedelta import relativedelta

from .models import User, Credit, Transaction, Card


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
def process_credits_and_rating():
    """
    Background task to:
    1. Accrue interest on active credits.
    2. Process automatic monthly credit payments.
    3. Update user ratings based on their financial activity.
    """
    now = timezone.now()
    print(f"Running credit and rating processing at {now}")

    # --- Lists for bulk operations ---
    users_to_update = []
    credits_to_update = []
    cards_to_update = []
    transactions_to_create = []
    
    # Get all active credits for processing
    active_credits = Credit.objects.select_for_update().filter(
        status=Credit.Status.ACTIVE, current_debt__gt=0
    )

    for credit in active_credits:
        user = credit.user
        
        # --- 1. Accrue monthly interest every minute ---
        # Annual rate / 12 months
        monthly_interest_rate = (credit.interest_rate / Decimal("100")) / 12
        interest_to_add = credit.current_debt * monthly_interest_rate

        if interest_to_add > 0:
            credit.current_debt += interest_to_add
            print(f"Credit {credit.id}: Accrued monthly interest {interest_to_add:.2f}. New debt: {credit.current_debt:.2f}")

        # --- 2. Attempt to deduct the monthly payment every minute ---
        payment_amount = credit.monthly_payment

        # Find a suitable card for payment
        card_for_payment = user.cards.filter(
            balance__gte=payment_amount, status=Card.Status.ACTIVE
        ).order_by('-balance').first()

        if payment_amount and card_for_payment:
            # Sufficient funds: process payment
            card_for_payment.balance -= payment_amount
            credit.current_debt -= payment_amount
            
            # Shift the next payment date one month forward
            if credit.next_payment_date:
                credit.next_payment_date += relativedelta(months=1)

            # --- REWARD: Increase rating for on-time payment ---
            user.rating += 10
            print(f"User {user.username}: Monthly payment {payment_amount} deducted from card {card_for_payment.card_number[-4:]}. Rating increased by 10.")

            if credit.current_debt <= 0:
                credit.status = Credit.Status.PAID
                credit.current_debt = 0

            transactions_to_create.append(Transaction(
                user=user,
                type=Transaction.Type.PAYMENT,
                amount=payment_amount,
                from_card=card_for_payment,
                comments=f"Automatic monthly payment for Credit #{credit.id}"
            ))
            if card_for_payment not in cards_to_update:
                cards_to_update.append(card_for_payment)
        else:
            # Insufficient funds: decrease rating and set status to "Overdue"
            credit.status = Credit.Status.OVERDUE

            # --- PENALTY: Decrease rating for missed payment ---
            user.rating -= 20
            print(f"User {user.username}: Insufficient funds for payment on credit #{credit.id}. Rating decreased by 20. New rating: {user.rating}")

        # Add objects to lists for bulk update
        # Using a set for users would be safer to avoid duplicates, but a list is fine here
        if user not in users_to_update:
            users_to_update.append(user)
        if credit not in credits_to_update:
            credits_to_update.append(credit)

        # Check if the user should be locked
        check_and_lock_user_for_debt(user)


    # --- 3. Execute bulk operations at the end of the loop ---
    if users_to_update:
        User.objects.bulk_update(users_to_update, ["rating"])
        print(f"Bulk updated {len(users_to_update)} users (rating).")
    if cards_to_update:
        Card.objects.bulk_update(cards_to_update, ["balance"])
        print(f"Bulk updated {len(cards_to_update)} cards (balance).")
    if credits_to_update:
        Credit.objects.bulk_update(credits_to_update, ["current_debt", "status", "next_payment_date"])
        print(f"Bulk updated {len(credits_to_update)} credits.")
    if transactions_to_create:
        Transaction.objects.bulk_create(transactions_to_create)
        print(f"Bulk created {len(transactions_to_create)} transactions.")

    print(f"Finished credit and rating processing at {timezone.now()}")
