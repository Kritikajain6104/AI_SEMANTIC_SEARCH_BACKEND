# core/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('api/search/', views.search_view, name='search_view'),
    path('api/upload/', views.upload_view, name='upload_view'),
]