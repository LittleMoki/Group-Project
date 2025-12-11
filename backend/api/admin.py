from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Card, Credit, Transaction


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """
    Custom admin configuration for the User model.
    """
    # Add custom fields to the list display in the admin
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'role', 'is_locked', 'balance')
    list_filter = UserAdmin.list_filter + ('role', 'is_locked')

    # Make the 'balance' property visible but not editable in the admin form.
    readonly_fields = ('balance',)

    # Copy the default fieldsets and add a new one for our custom fields.
    # We remove 'balance' from here as it's now a readonly property.
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('role', 'is_locked', 'rating', 'balance')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Custom Fields', {'fields': ('role', 'is_locked', 'rating')}),
    )


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ('card_number', 'user', 'balance', 'status', 'created_at')
    list_filter = ('status', 'user')
    search_fields = ('card_number', 'user__username')


@admin.register(Credit)
class CreditAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'amount', 'status', 'current_debt', 'created_at')
    list_filter = ('status', 'user')
    search_fields = ('user__username',)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'type', 'amount', 'status', 'timestamp')
    list_filter = ('type', 'status', 'user')
    search_fields = ('user__username',)