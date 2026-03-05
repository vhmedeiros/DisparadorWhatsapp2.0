from django.shortcuts import render
from .client import WhatsappClient
from .models import WhatsappSession

def whatsapp_dashboard(request):
    """
    View Principal: Entrega a 'casca' do HTML (dashboard.html).
    Ela também dá o 'pontapé inicial' mandando o Node.js acordar.
    """
    # Hardcoded temporariamente para focarmos na infraestrutura visual
    session_id = "sessao_teste"
    
    # 1. Acorda o Node.js: "Gere o QR Code ou me diga se já está logado"
    WhatsappClient.start_session(session_id)
    
    # 2. Garante que temos um registro no nosso banco PostgreSQL
    session_obj, created = WhatsappSession.objects.get_or_create(session_id=session_id)
    
    # 3. Renderiza a tela base
    return render(request, 'core_whatsapp/dashboard.html', {
        'session': session_obj
    })

def check_status_api(request):
    """
    View HTMX: Esta é a função que será chamada a cada 5 segundos pelo front-end
    sem que a página do usuário recarregue.
    """
    session_id = request.GET.get('session_id', 'sessao_teste')
    
    # 1. Bate na API do Node.js usando nosso Client
    response = WhatsappClient.get_state(session_id)
    
    # 2. Extrai os dados com segurança (usando fallbacks)
    status = response.get('state', 'UNKNOWN')
    qr_code = response.get('qrCode', None)

    # 3. Atualiza nossa base de dados com a verdade atual (Single Source of Truth)
    WhatsappSession.objects.filter(session_id=session_id).update(
        status=status,
        last_qr_code=qr_code
    )

    # 4. Devolve apenas o 'pedaço' de HTML correspondente ao status atual
    return render(request, 'core_whatsapp/partials/qr_status.html', {
        'status': status,
        'qr_code': qr_code
    })