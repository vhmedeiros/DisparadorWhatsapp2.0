from django.contrib import admin
from .models import Campaign

@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('group_name', 'schedule_type', 'is_active', 'created_at')
    list_filter = ('schedule_type', 'is_active', 'session')
    search_fields = ('group_name', 'group_jid')