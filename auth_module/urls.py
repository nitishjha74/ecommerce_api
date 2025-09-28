from django.urls import path
from . import views

urlpatterns = [
    path('login', views.Login.as_view(),),
    path('logout', views.LogOut.as_view(),),
    path('forgot-password', views.ForgotPassword.as_view(), name='forgot-password'),
    path('reset-password', views.ResetPassword.as_view(), name='reset-password'),
    path('reset-password-page', views.ResetPasswordPage.as_view(), name='reset-password-page'),
]
