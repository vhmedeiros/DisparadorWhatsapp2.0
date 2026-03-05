from django.contrib import admin
from .models import WhatsappSession

@admin.register(WhatsappSession)
class WhatsappSessionAdmin(admin.ModelAdmin):
    list_display = ('session_id', 'status', 'created_at', 'updated_at')
    search_fields = ('session_id', 'status')
    readonly_fields = ('last_qr_code', )