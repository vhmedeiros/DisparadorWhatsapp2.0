from django.urls import path
from . import views

urlpatterns = [
    # form de nova campanha
    path('novo/', views.campaign_create, name='campaign_create'),
    path('load-groups/', views.load_groups, name='load_groups'),
    path('preview-url/', views.preview_url, name='preview_url'),

    # gerenciamento de sessões (contas)
    path('sessoes/', views.lista_sessoes, name='lista_sessoes'),
    path('sessoes/nova/', views.nova_sessao, name='nova_sessao'),
    path('sessoes/status/<int:sessao_id>/', views.status_sessao_parcial, name='status_sessao_parcial'),
    path('sessoes/apagar/<int:sessao_id>/', views.apagar_sessao, name='apagar_sessao'),
    path('sessao/relogar/<int:sessao_id>/', views.relogar_sessao, name='relogar_sessao'),

    # gerenciamento de camapanhas
    path('campanhas/', views.lista_campanhas, name='lista_campanhas'),
    path('campanhas/editar/<int:campanha_id>/', views.editar_campanha, name='editar_campanha'),
    path('campanhas/toggle/<int:campanha_id>/', views.toggle_campanha_status, name='toggle_campanha_status'),
    path('campanhas/apagar/<int:campanha_id>/', views.apagar_campanha, name='apagar_campanha'),

    # dashboard
    path('dashboard/', views.dashboard_home, name='dashboard_home'),
]
