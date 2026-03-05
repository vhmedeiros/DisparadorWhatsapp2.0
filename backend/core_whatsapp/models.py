from django.db import models

class WhatsappSession(models.Model):
    session_id = models.CharField(max_length=100, unique=True, verbose_name='ID da Conta')
    status = models.CharField(max_length=20, default='NOT_INIT') # open, qr_required, connecting, etc
    last_qr_code = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Criado em')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Atualizado em')

    def __str__(self):
        return f"{self.session_id} - {self.status}"
    