from django.urls import path
from .views import InstallView, CallbackView

app_name = 'vibeshop_auth'

urlpatterns = [
    path('install/', InstallView.as_view(), name='install'),
    path('callback/', CallbackView.as_view(), name='callback'),
]