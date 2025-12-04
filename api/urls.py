from django.urls import path
from .views import (
    UserListView,
    UserRegistrationView,
    AdminUserDetailUpdateView,
    CreditListCreateView,
    MicroloanListCreateView,
    TransactionHistoryView,
    DepositView,        # Import new views
    WithdrawView,       # Import new views
)

urlpatterns = [
    path('users/', UserListView.as_view(), name='user-list'),
    path('register/', UserRegistrationView.as_view(), name='user-register'),
    path('admin/users/<int:pk>/', AdminUserDetailUpdateView.as_view(), name='admin-user-detail-update'),
    path('credits/', CreditListCreateView.as_view(), name='credit-list-create'),
    path('microloans/', MicroloanListCreateView.as_view(), name='microloan-list-create'),
    path('history/', TransactionHistoryView.as_view(), name='transaction-history'),
    path('deposit/', DepositView.as_view(), name='deposit'),
    path('withdraw/', WithdrawView.as_view(), name='withdraw'),
]