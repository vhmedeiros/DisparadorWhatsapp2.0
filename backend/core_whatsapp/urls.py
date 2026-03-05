from django.urls import path
from . import views

urlpatterns = [
    # dashboard e listagem
    path('dashboard/', views.whatsapp_dashboard, name='whatsapp_dashboard'),

    # ações de sessão (crud/controle)
    path('check-status/', views.check_status_api, name='check_status_api'),
]