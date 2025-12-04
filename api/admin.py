from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin
from django.db import transaction
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import path, reverse
from django import forms
from .models import User, Credit, Microloan, Transaction


class TransactionAmountForm(forms.Form):
    """A simple form to get the amount for a transaction."""
    amount = forms.DecimalField(max_digits=10, decimal_places=2, required=True, label="Amount")

 
class CustomUserAdmin(UserAdmin):
    """
    Customizes the admin interface for the User model.
    """
    # Add custom fields to the list display in the admin
    list_display = ('username', 'email', 'role', 'balance', 'is_locked', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active', 'groups')

    # Add custom fields to the fieldsets for the user detail/edit page
    # This adds a new section called "Custom Fields" to the user edit page
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('role', 'balance', 'is_locked', 'failed_attempts')}),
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
                self.message_user(request, f"Successfully processed {action_name} of {amount} for {queryset.count()} users.", messages.SUCCESS)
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

# Customize Credit Admin
@admin.register(Credit)
class CreditAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'months', 'interest_rate', 'monthly_payment', 'current_debt', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__username',)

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
