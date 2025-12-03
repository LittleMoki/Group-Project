from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Credit, Microloan, Transaction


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

# Register your custom User model with the customized admin class
admin.site.register(User, CustomUserAdmin)

# Customize Credit Admin
@admin.register(Credit)
class CreditAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'months', 'interest_rate', 'monthly_payment', 'current_debt', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__username',)

# Register the other models to make them manageable in the admin interface
admin.site.register(Microloan) # Consider customizing this too
admin.site.register(Transaction) # Consider customizing this too
