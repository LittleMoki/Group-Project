from django.urls import path
from . import views

urlpatterns = [
    # --- User and Authentication ---
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),
    path('login/', views.LoginView.as_view(), name='user-login'),
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('users/', views.UserListView.as_view(), name='user-list'),
    path('users/<int:pk>/', views.AdminUserDetailUpdateView.as_view(), name='admin-user-detail'),

    # --- Credits ---
    path('credits/', views.CreditListCreateView.as_view(), name='credit-list-create'),
    path('credits/<int:pk>/', views.CreditDetailView.as_view(), name='credit-detail'),
    path('admin/credits/<int:pk>/', views.AdminCreditManageView.as_view(), name='admin-credit-manage'),
    path('credits/<int:pk>/pay/', views.CreditPaymentView.as_view(), name='credit-pay'),
    path('credits/<int:pk>/repay-full/', views.CreditFullRepaymentView.as_view(), name='credit-repay-full'),

    # --- Transactions & Balance ---
    path('transactions/', views.TransactionHistoryView.as_view(), name='transaction-history'),
    path('deposit/', views.DepositView.as_view(), name='deposit'),
    path('withdraw/', views.WithdrawView.as_view(), name='withdraw'),

    # --- Cards ---
    path('cards/', views.CardListCreateView.as_view(), name='card-list-create'),
	path('admin/cards/<int:pk>/', views.AdminCardManageView.as_view(), name='admin-card-manage'),
    path('cards/<int:pk>/', views.CardDetailView.as_view(), name='card-detail'),
    path('cards/transfer/', views.CardTransferView.as_view(), name='card-transfer'),
]