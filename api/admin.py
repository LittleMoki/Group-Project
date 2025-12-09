from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin
from django.db import transaction
from django.utils import timezone
from dateutil.relativedelta import relativedelta
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import path, reverse
from django import forms
from decimal import Decimal
from datetime import timedelta  # 👈 добавили это
from .models import User, Credit, Microloan, Transaction, Card  # 👈 добавили Card


class TransactionAmountForm(forms.Form):
    """A simple form to get the amount for a transaction."""
    amount = forms.DecimalField(max_digits=10, decimal_places=2, required=True, label="Amount")


class CustomUserAdmin(UserAdmin):
    """
    Customizes the admin interface for the User model.
    """
    # Add custom fields to the list display in the admin
    list_display = ('username', 'email', 'role', 'balance', 'rating', 'is_locked', 'is_staff')  # 👈 rating добавили
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active', 'groups')

    # Add custom fields to the fieldsets for the user detail/edit page
    # This adds a new section called "Custom Fields" to the user edit page
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('role', 'balance', 'rating', 'is_locked', 'failed_attempts')}),  # 👈 rating тут
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Custom Fields', {'fields': ('role', 'balance')}),
    )
    actions = ['deposit_action', 'withdraw_action']

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                'transaction/',
                self.admin_site.admin_view(self.process_transaction),
                name='account-transaction',
            )
        ]
        return custom_urls + urls

    def process_transaction(self, request):
        """
        Processes the deposit or withdrawal form submission from the admin.
        """
        form = TransactionAmountForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            action_name = request.POST.get('action')
            user_ids = request.POST.getlist(admin.helpers.ACTION_CHECKBOX_NAME)
            queryset = User.objects.filter(pk__in=user_ids)

            try:
                with transaction.atomic():
                    for user in queryset:
                        if action_name == 'deposit':
                            user.balance += amount
                            user.save(update_fields=['balance'])
                            Transaction.objects.create(
                                user=user, type=Transaction.Type.DEPOSIT, amount=amount,
                                comments=f"Admin deposit by {request.user.username}"
                            )
                        elif action_name == 'withdraw':
                            if user.balance < amount:
                                # Raise an exception to roll back the transaction for all users
                                raise ValueError(f"User {user.username} has insufficient funds.")
                            user.balance -= amount
                            user.save(update_fields=['balance'])
                            Transaction.objects.create(
                                user=user, type=Transaction.Type.WITHDRAW, amount=amount,
                                comments=f"Admin withdrawal by {request.user.username}"
                            )
                self.message_user(
                    request,
                    f"Successfully processed {action_name} of {amount} for {queryset.count()} users.",
                    messages.SUCCESS
                )
            except ValueError as e:
                self.message_user(request, f"Action failed: {e}", messages.ERROR)

        return HttpResponseRedirect(request.get_full_path("../"))

    def _create_action_view(self, request, queryset, action_name, title):
        """Helper to render the intermediate form page for an action."""
        form = TransactionAmountForm()
        context = {
            **self.admin_site.each_context(request),
            'title': title,
            'queryset': queryset,
            'count': queryset.count(),
            'form': form,
            'action_name': action_name,
            # Pass selected user IDs to the template
            'opts': self.model._meta,
            'action_checkbox_name': admin.helpers.ACTION_CHECKBOX_NAME,
        }
        return render(request, 'admin/api/user/action_form.html', context)

    @admin.action(description='Deposit funds to selected users')
    def deposit_action(self, request, queryset):
        if 'post' in request.POST:
            return self.process_transaction(request)
        return self._create_action_view(request, queryset, 'deposit', 'Deposit Funds')

    @admin.action(description='Withdraw funds from selected users')
    def withdraw_action(self, request, queryset):
        if 'post' in request.POST:
            return self.process_transaction(request)
        return self._create_action_view(request, queryset, 'withdraw', 'Withdraw Funds')


# Register your custom User model with the customized admin class
admin.site.register(User, CustomUserAdmin)


# 👇 НОВОЕ: админка для Card
@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ('user', 'card_number', 'balance', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__username', 'card_number')
    readonly_fields = ('created_at',)


# Customize Credit Admin
@admin.register(Credit)
class CreditAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'months', 'interest_rate', 'monthly_payment',
                    'current_debt', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__username',)
    # Make fields read-only when credit is not in PENDING state
    readonly_fields = ('created_at',)

    def get_readonly_fields(self, request, obj=None):
        if obj and obj.status != Credit.Status.PENDING:
            # For existing credits not in PENDING, make most fields read-only
            return self.readonly_fields + ('user', 'amount', 'months', 'interest_rate', 'penalty_rate')
        return self.readonly_fields

    def save_model(self, request, obj, form, change):
        # 'change' is True if we are editing an existing object
        if change and 'status' in form.changed_data and obj.status == Credit.Status.PENDING:
            new_status = form.cleaned_data['status']
            if new_status == Credit.Status.APPROVED:
                # Replicate the logic from AdminCreditManageView for approval
                try:
                    with transaction.atomic():
                        user = User.objects.select_for_update().get(pk=obj.user.pk)
                        user.balance += obj.amount
                        user.save(update_fields=['balance'])

                        obj.status = Credit.Status.ACTIVE
                        obj.current_debt = obj.amount
                        obj.next_payment_date = (timezone.now().date() + relativedelta(months=1))
                        obj.due_date = timezone.now() + timedelta(days=obj.months * 30)

                        monthly_rate = (obj.interest_rate / 100) / 12
                        n_months = obj.months
                        if n_months > 0 and monthly_rate > 0:
                            annuity_factor = (monthly_rate * (1 + monthly_rate) ** n_months) / (
                                (1 + monthly_rate) ** n_months - 1
                            )
                            obj.monthly_payment = obj.amount * annuity_factor

                        Transaction.objects.create(
                            user=user, type=Transaction.Type.DEPOSIT, amount=obj.amount,
                            comments=f"Credit #{obj.id} approved and disbursed by admin {request.user.username}."
                        )
                        self.message_user(
                            request,
                            f"Credit #{obj.id} has been approved and funds disbursed.",
                            messages.SUCCESS
                        )
                except Exception as e:
                    self.message_user(request, f"Failed to approve credit: {e}", messages.ERROR)
                    return  # Prevent saving if an error occurs

            elif new_status == Credit.Status.REJECTED:
                obj.status = Credit.Status.REJECTED
                self.message_user(request, f"Credit #{obj.id} has been rejected.", messages.WARNING)

        super().save_model(request, obj, form, change)


# Customize Microloan Admin
@admin.register(Microloan)
class MicroloanAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'days', 'interest_rate', 'current_debt', 'status', 'due_date', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__username',)
    readonly_fields = ('due_date', 'created_at')


# Customize Transaction Admin
@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'type', 'amount', 'status', 'timestamp')
    list_filter = ('type', 'status', 'timestamp')
    search_fields = ('user__username', 'comments')
    # Make all fields read-only as transactions should be immutable records
    readonly_fields = ('user', 'type', 'amount', 'timestamp', 'status', 'comments')