from django.urls import path 
from .views import LoginView, RefreshView, RegisterView, first_view, second_view
urlpatterns = [
    path('first/<int:id>/', second_view),
    path('first/', first_view),
    path('login/', LoginView.as_view(), name='login'),
    path('refresh/', RefreshView.as_view(), name='refresh'),
    path('register/', RegisterView.as_view(), name='register'),
]