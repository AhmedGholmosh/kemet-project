"""
URL configuration for journey-planner project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from journey_planner.views import ui_test_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('journey_planner.urls')),
    path('', ui_test_view, name='ui-test'),
]

