import httpx
# import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponse
from django.core.paginator import Paginator
from core_whatsapp.models import WhatsappSession
from core_whatsapp.client import WhatsappClient
from .models import Campaign
from .forms import WhatsappSessionForm


def campaign_create(request):
    """Renderiza a página com o formulário de nova campanha."""
    active_sessions = WhatsappSession.objects.filter(status='open')

    if request.method == 'POST':
        session_id = request.POST.get('session')
        group_raw = request.POST.get('group_jid')
        dynamic_url = request.POST.get('dynamic_url')
        schedule_type = request.POST.get('schedule_type')

        # Pega a data base (se o usuário preencheu no form)
        last_sent_raw = request.POST.get('last_sent')
        last_sent_val = last_sent_raw if last_sent_raw else None

        if '|' in group_raw:
            group_jid, group_name = group_raw.split('|', 1)
        else:
            group_jid, group_name = group_raw, "Grupo Desconhecido"

        session_obj = WhatsappSession.objects.get(session_id=session_id)

        Campaign.objects.create(
            session=session_obj,
            group_jid=group_jid,
            group_name=group_name,
            dynamic_url=dynamic_url,
            schedule_type=schedule_type,
            single_time=request.POST.get('single_time') or None,
            weekday_times=request.POST.get('weekday_times'),
            weekend_times=request.POST.get('weekend_times'),
            last_sent=last_sent_val  # Salva a data base inicial
        )

        messages.success(
            request, f"Regra salva com sucesso para o grupo: {group_name}")
        # Redireciona para a lista de campanhas bonita que criamos
        return redirect('lista_campanhas')

    return render(request, 'dispatcher/campaign_form.html', {
        'sessions': active_sessions
    })


def load_groups(request):
    """
    Endpoint HTMX: Chamado automaticamente quando o user seleciona uma conta.
    Busca os grupos APENAS da sessão selecionada, ordena de A a Z e ajusta o formato.
    """
    session_id = request.GET.get('session')
    grupos_formatados = {}

    if session_id:
        try:
            # 1. O Node devolve: {"Nome do Grupo": "12345@g.us", ...}
            groups_dict = WhatsappClient.get_groups(session_id)

            if groups_dict:
                # 2. Ordena alfabeticamente pelo NOME (que é a chave do dicionário original: item[0])
                itens_ordenados = sorted(
                    groups_dict.items(), key=lambda item: str(item[0]).lower())

                # 3. Inverte o dicionário para o formato padrão do HTML: {"12345@g.us": "Nome do Grupo"}
                grupos_formatados = {
                    jid: nome for nome, jid in itens_ordenados}

        except Exception:
            # Fallback limpo caso o Node.js falhe
            grupos_formatados = {}

    return render(request, 'dispatcher/partials/group_options.html', {
        'groups': grupos_formatados
    })


def preview_url(request):
    """
    Endpoint HTMX: Baixa o HTML da URL colada e devolve para o iframe.
    Isso simula o web scraping que o nosso robô Celery fará no momento do disparo.
    """
    url = request.GET.get('dynamic_url')

    if not url or not url.startswith('http'):
        return render(request, 'dispatcher/partials/url_preview.html', {
            'error': 'Por favor, digite uma URL válida começando com http:// ou https://'
        })

    try:
        # Finge ser um navegador real para não ser bloqueado pelos sites de notícias
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        response = httpx.get(url, headers=headers, timeout=10.0)
        response.raise_for_status()

        return render(request, 'dispatcher/partials/url_preview.html', {
            'html_content': response.text
        })
    except Exception as e:
        return render(request, 'dispatcher/partials/url_preview.html', {
            'error': f'Não foi possível acessar a URL. Detalhes: {str(e)}'
        })
# -------------------------------------------------------------------------------------


def lista_sessoes(request):
    """Página principal de listagem das contas."""
    sessoes = WhatsappSession.objects.all().order_by('-created_at')
    form = WhatsappSessionForm()
    return render(request, 'dispatcher/sessoes.html', {'sessoes': sessoes, 'form': form})


def nova_sessao(request):
    """Processa o formulário de criação de nova conta."""
    if request.method == 'POST':
        form = WhatsappSessionForm(request.POST)
        if form.is_valid():
            sessao = form.save(commit=False)
            sessao.status = 'connecting'
            sessao.save()

            # Aciona o Node.js para iniciar a sessão e gerar o QR Code
            try:
                WhatsappClient.start_session(sessao.session_id)
                messages.success(
                    request, f"Sessão '{sessao.session_id}' registrada. Verifique o status.")
            except Exception as e:
                messages.error(
                    request, "Conta criada no banco, mas a mensageria está offline.")
        else:
            messages.error(
                request, "Erro ao criar conta. O ID da sessão já existe ou é inválido.")
    return redirect('lista_sessoes')


def status_sessao_parcial(request, sessao_id):
    """HTMX: Atualiza os dados da sessão com a verdade do Node.js."""
    sessao = get_object_or_404(WhatsappSession, id=sessao_id)

    try:
        response = WhatsappClient.get_state(sessao.session_id)
        sessao.status = response.get('state', 'UNKNOWN')
        sessao.last_qr_code = response.get('qrCode', sessao.last_qr_code)
        sessao.save()
    except Exception:
        pass  # Mensageria indisponível momentaneamente

    return render(request, 'dispatcher/partials/sessao_card.html', {'sessao': sessao})


def relogar_sessao(request, sessao_id):
    """HTMX: Dá um 'restart' na conexão específica."""
    sessao = get_object_or_404(WhatsappSession, id=sessao_id)
    try:
        WhatsappClient.start_session(sessao.session_id)
    except Exception:
        pass
    # Devolve o card atualizado após o comando
    return status_sessao_parcial(request, sessao_id)


def apagar_sessao(request, sessao_id):
    """HTMX: Remove do banco e limpa da tela."""
    sessao = get_object_or_404(WhatsappSession, id=sessao_id)

    # Avisa o Node.js para deletar os arquivos locais da sessão
    try:
        httpx.delete(f"http://mensageria:3000/sessions/{sessao.session_id}")
    except Exception:
        pass

    sessao.delete()
    return HttpResponse("")

# ---------------------------------------------------------------------------------


def lista_campanhas(request):
    """Lista as campanhas com filtros dinâmicos via HTMX."""
    campanhas = Campaign.objects.all().order_by('-created_at')
    sessoes = WhatsappSession.objects.all()

    # Recebendo os filtros via GET
    session_filter = request.GET.get('session')
    group_filter = request.GET.get('group')
    status_filter = request.GET.get('status')
    type_filter = request.GET.get('type')

    # Aplicando a lógica de filtro
    if session_filter:
        campanhas = campanhas.filter(session__id=session_filter)
    if group_filter:
        campanhas = campanhas.filter(group_name__icontains=group_filter)
    if status_filter:
        is_active = status_filter == 'active'
        campanhas = campanhas.filter(is_active=is_active)
    if type_filter:
        campanhas = campanhas.filter(schedule_type=type_filter)

    # logica do paginator
    paginator = Paginator(campanhas, 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,  # enviamos o page_obj em vez da lista
        'sessoes': sessoes,
    }

    # Se a requisição veio do HTMX (alguém mexeu no filtro), devolve só as linhas da tabela
    if 'HX-Request' in request.headers:
        return render(request, 'dispatcher/partials/tabela_campanhas.html', context)

    # Se for o carregamento normal da página, devolve a tela inteira
    return render(request, 'dispatcher/campanhas.html', context)


def editar_campanha(request, campanha_id):
    """View para editar uma campanha existente."""
    campanha = get_object_or_404(Campaign, id=campanha_id)
    active_sessions = WhatsappSession.objects.filter(status='open')

    if request.method == 'POST':
        session_id = request.POST.get('session')
        group_raw = request.POST.get('group_jid')

        if '|' in group_raw:
            group_jid, group_name = group_raw.split('|', 1)
        else:
            group_jid, group_name = group_raw, campanha.group_name

        session_obj = WhatsappSession.objects.get(session_id=session_id)

        # Atualiza os dados da campanha
        campanha.session = session_obj
        campanha.group_jid = group_jid
        campanha.group_name = group_name
        campanha.dynamic_url = request.POST.get('dynamic_url')
        campanha.schedule_type = request.POST.get('schedule_type')

        single_time = request.POST.get('single_time')
        campanha.single_time = single_time if single_time else None

        campanha.weekday_times = request.POST.get('weekday_times')
        campanha.weekend_times = request.POST.get('weekend_times')

        # Se o usuário alterou a data base manualmente
        last_sent_raw = request.POST.get('last_sent')
        if last_sent_raw:
            campanha.last_sent = last_sent_raw

        campanha.save()

        messages.success(
            request, f"Regra atualizada com sucesso: {group_name}")
        return redirect('lista_campanhas')

    # SE FOR GET (Apenas carregar a tela de edição)
    grupos_sessao_atual = {}
    try:
        # Busca os grupos da sessão salva para preencher o select
        groups_dict = WhatsappClient.get_groups(campanha.session.session_id)
        if groups_dict:
            itens_ordenados = sorted(
                groups_dict.items(), key=lambda item: str(item[0]).lower())
            grupos_sessao_atual = {jid: nome for nome, jid in itens_ordenados}
    except Exception:
        pass

    return render(request, 'dispatcher/campaign_edit.html', {
        'campanha': campanha,
        'sessions': active_sessions,
        'grupos_sessao_atual': grupos_sessao_atual
    })


def toggle_campanha_status(request, campanha_id):
    """HTMX: Pausa ou Retoma os disparos de uma campanha."""
    campanha = get_object_or_404(Campaign, id=campanha_id)
    campanha.is_active = not campanha.is_active
    campanha.save()

    # Devolve a linha da tabela atualizada para o HTMX trocar na tela
    return render(request, 'dispatcher/partials/linha_campanha.html', {'campanha': campanha})


def apagar_campanha(request, campanha_id):
    """HTMX: Apaga a campanha do banco e remove da tela."""
    campanha = get_object_or_404(Campaign, id=campanha_id)
    campanha.delete()
    return HttpResponse("")  # O HTMX remove a linha ao receber vazio


def dashboard_home(request):
    """View da Tela Inicial (Dashboard) com o resumo do sistema."""
    # Contagens de Sessões
    total_sessoes = WhatsappSession.objects.count()
    sessoes_ativas = WhatsappSession.objects.filter(status='open').count()

    # Contagens de Campanhas
    total_campanhas = Campaign.objects.count()
    campanhas_ativas = Campaign.objects.filter(is_active=True).count()

    # Últimos 5 disparos realizados (ordenados pela data do last_sent)
    ultimos_disparos = Campaign.objects.filter(
        last_sent__isnull=False).order_by('-last_sent')[:5]

    context = {
        'total_sessoes': total_sessoes,
        'sessoes_ativas': sessoes_ativas,
        'total_campanhas': total_campanhas,
        'campanhas_ativas': campanhas_ativas,
        'ultimos_disparos': ultimos_disparos,
    }
    return render(request, 'core_project/dashboard.html', context)
