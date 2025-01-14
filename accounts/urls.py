from django.urls import include, path
from rest_framework import routers

from .views import LoginViewSet, UserInfoViewSet


urlpatterns = [
    path('api/auth/login/', LoginViewSet.as_view()),
    path('api/user-info/', UserInfoViewSet.as_view()), 
]