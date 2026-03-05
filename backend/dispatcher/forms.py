from django import forms
from core_whatsapp.models import WhatsappSession

class WhatsappSessionForm(forms.ModelForm):
    class Meta:
        model = WhatsappSession
        fields = ['session_id']
        widgets = {
            'session_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: comercial_01, suporte_02',
                'required': True
            })
        }