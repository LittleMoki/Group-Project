from django.urls import path
from .views import (
    UserListView,
    UserRegistrationView,
    AdminUserDetailUpdateView,
    AdminCreditManageView,
    CreditListCreateView,
    CreditDetailView,
    CreditPaymentView,
    CreditFullRepaymentView,
    CreditPartialRepaymentView,
    MicroloanListCreateView,
    TransactionHistoryView,
    DepositView,
    WithdrawView,
    LoginView,
    CardListCreateView,
    CardTransferView,
    )

urlpatterns = [
	# ADMIN API
	path('admin/users/<int:pk>/', AdminUserDetailUpdateView.as_view(), name='admin-user-detail-update'),
    path('admin/credits/<int:pk>/', AdminCreditManageView.as_view(), name='admin-credit-manage'),
	# USERS API
    path('users/', UserListView.as_view(), name='user-list'),
    path('register/', UserRegistrationView.as_view(), name='user-register'),
    path('login/', LoginView.as_view(), name='user-login'),
    path('credits/', CreditListCreateView.as_view(), name='credit-list-create'),
    path('credits/<int:pk>/', CreditDetailView.as_view(), name='credit-detail'),
    path('credits/<int:pk>/pay/', CreditPaymentView.as_view(), name='credit-pay'),
    path('credits/<int:pk>/repay-full/', CreditFullRepaymentView.as_view(), name='credit-repay-full'),
    path('credits/<int:pk>/repay-partial/', CreditPartialRepaymentView.as_view(), name='credit-repay-partial'),
    path('microloans/', MicroloanListCreateView.as_view(), name='microloan-list-create'),
    path('history/', TransactionHistoryView.as_view(), name='transaction-history'),
    path('deposit/', DepositView.as_view(), name='deposit'),
    path('withdraw/', WithdrawView.as_view(), name='withdraw'),
    path("cards/", CardListCreateView.as_view(), name="cards"),
    path("cards/transfer/", CardTransferView.as_view(), name="card-transfer"),
]