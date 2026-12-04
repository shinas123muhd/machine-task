from django.urls import path

from .views import (
    LoginView,
    LoginNotificationListView
)

urlpatterns = [
    path('login/', LoginView.as_view(), name='login'),
    path(
        'login-notifications/',
        LoginNotificationListView.as_view(),
        name='login-notifications'
    ),
]