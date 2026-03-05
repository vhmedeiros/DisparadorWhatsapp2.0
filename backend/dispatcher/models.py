from django.db import models
from core_whatsapp.models import WhatsappSession

class Campaign(models.Model):
    TYPE_CHOICES = [
        ('UNICO', 'Único'),
        ('MULTIPLO', 'Múltiplo'),
    ]

    # relacionamento, qual conta vai disparar?
    session = models.ForeignKey(WhatsappSession, on_delete=models.CASCADE, related_name='campaigns')
    
    # destino
    group_jid = models.CharField(max_length=100, help_text="ID interno do Grupo no WhatsApp")
    group_name = models.CharField(max_length=200, help_text="Nome do grupo para exibição")
    
    # O Conteúdo
    dynamic_url = models.URLField(max_length=500, help_text="URL base do Clipping")
    
    # Regras de Tempo
    schedule_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='UNICO')
    
    # Para tipo ÚNICO:
    single_time = models.TimeField(blank=True, null=True, help_text="Ex: 08:00")
    
    # Para tipo MÚLTIPLO (guardaremos os horários separados por vírgula. Ex: '08:00,12:00,20:00'):
    weekday_times = models.CharField(max_length=100, blank=True, null=True, help_text="Seg a Sex")
    weekend_times = models.CharField(max_length=100, blank=True, null=True, help_text="Sáb e Dom")
    
    # Controle de Fluxo
    is_active = models.BooleanField(default=True, help_text="Desmarque para pausar os disparos")
    created_at = models.DateTimeField(auto_now_add=True)

    # memoria do disparador
    last_sent = models.DateTimeField(blank=True, null=True, help_text="Data e hora do último disparo")

    def __str__(self):
        return f"Campanha: {self.group_name} - {self.schedule_type}"
    