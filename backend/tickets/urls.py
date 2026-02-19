"""
URL patterns for the tickets app
"""
from django.urls import path
from . import views

urlpatterns = [
    # Ticket CRUD endpoints
    path('tickets/', views.ticket_list, name='ticket-list'),
    path('tickets/<int:pk>/', views.ticket_detail, name='ticket-detail'),
    
    # Statistics endpoint
    path('tickets/stats/', views.ticket_stats, name='ticket-stats'),
    
    # LLM classification endpoint
    path('tickets/classify/', views.classify_ticket, name='ticket-classify'),
]