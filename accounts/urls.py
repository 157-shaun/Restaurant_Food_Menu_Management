
from django.urls import path
from accounts import views
from accounts import account_api

urlpatterns = [
    path('register/', views.signUp, name='register'),
    path('login/', views.signIn, name='login'),
    path('logout/', views.logout, name='logout'),

    path('api/register/', account_api.RegisterAPI.as_view(), name='api_register'),
    path('api/login/', account_api.LoginAPI.as_view(), name='api_login'),

    path('api/profile/', account_api.ProfileAPI.as_view(), name='api_profile'),
    path('api/delete-account/',account_api.DeleteAccountAPI.as_view(),name='delete_account'),
    path('api/users/', account_api.AdminUsersAPI.as_view(), name='admin_users'),
    path('api/users/delete/<int:user_id>/', account_api.AdminDeleteUserAPI.as_view(), name='admin_delete_user'),
]
