# api/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_file, name='upload_file'),
    path('process/', views.process_file, name='process_file'),
    path('customers/', views.get_customers, name='get_customers'),
    path('properties/', views.get_properties, name='get_properties'),
    path('export/', views.export_data, name='export_data'),
    path('stats/', views.stats, name='stats'),
]