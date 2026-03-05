# from celery import shared_task
# from bs4 import BeautifulSoup
# from django.utils import timezone
# from urllib.parse import urlparse, parse_qs, urlunparse, urlencode
# import httpx
# import logging
# from datetime import timedelta, datetime
# import re
# from .models import Campaign

# logger = logging.getLogger(__name__)

# @shared_task
# def checar_agendamentos():
#     """
#     O Robô Vigia: Roda a cada 1 minuto, checa o banco de dados
#     e aciona o disparo se a hora bater.
#     """
#     agora = timezone.localtime()
#     hora_atual_str = agora.strftime('%H:%M')
#     hora_atual_obj = agora.time()  # Pega apenas HH:MM:SS para comparar com o banco
#     dia_da_semana = agora.weekday() # 0 a 4 = seg a sex | 5 e 6 = sab e dom

#     # Busca apenas campanhas ativas
#     campanhas = Campaign.objects.filter(is_active=True)

#     for camp in campanhas:
#         # --- 1. REGRA PARA DISPARO ÚNICO ('UNICO') ---
#         if camp.schedule_type == 'UNICO' and camp.single_time:
#             if camp.single_time <= hora_atual_obj:
#                 logger.info(f"⏰ Acionando Disparo ÚNICO para campanha {camp.id}...")
#                 processar_disparo.delay(camp.id)
#                 # Desativa para não disparar novamente
#                 camp.is_active = False
#                 camp.last_sent = agora
#                 camp.save()

#         # --- 2. REGRA PARA DISPARO RECORRENTE ('MULTIPLO') ---
#         elif camp.schedule_type == 'MULTIPLO':
#             horarios = []
#             if dia_da_semana < 5 and camp.weekday_times:
#                 horarios = [h.strip() for h in camp.weekday_times.split(',') if h.strip()]
#             elif dia_da_semana >= 5 and camp.weekend_times:
#                 horarios = [h.strip() for h in camp.weekend_times.split(',') if h.strip()]

#             if hora_atual_str in horarios:
#                 # Trava de segurança anti-duplicidade (garante apenas 1 disparo por minuto)
#                 if not camp.last_sent or camp.last_sent.strftime('%d/%m/%Y %H:%M') != agora.strftime('%d/%m/%Y %H:%M'):
#                     logger.info(f"⏰ Acionando Disparo RECORRENTE para campanha {camp.id} às {hora_atual_str}...")
#                     processar_disparo.delay(camp.id)
#                     camp.last_sent = agora
#                     camp.save()

# # --- FUNÇÃO AUXILIAR DE CÁLCULO DE INTERVALO ---
# def calcular_ultimo_horario_passado(lista_de_horarios, data_base_atual):
#     """
#     Dada uma lista de horários (ex: ['10:00', '16:00']), calcula qual foi
#     a última vez na linha do tempo que o robô deveria ter rodado.
#     """
#     if not lista_de_horarios:
#         return None
        
#     lista_de_horarios.sort()
    
#     # EXTRAI APENAS HH:MM para evitar o bug dos milissegundos
#     hora_atual_str = data_base_atual.strftime("%H:%M")
    
#     horario_que_passou_hoje = None
#     for h_str in lista_de_horarios:
#         # Comparação de strings puras (ex: "10:00" < "11:10")
#         if h_str < hora_atual_str:
#              horario_que_passou_hoje = h_str
             
#     if horario_que_passou_hoje:
#         # O envio anterior foi HOJE
#         h, m = map(int, horario_que_passou_hoje.split(':'))
#         ultimo_envio = data_base_atual.replace(hour=h, minute=m, second=0, microsecond=0)
#     else:
#         # É o primeiro envio de hoje, então o anterior foi o último de ONTEM
#         h, m = map(int, lista_de_horarios[-1].split(':'))
#         ultimo_envio = (data_base_atual - timedelta(days=1)).replace(hour=h, minute=m, second=0, microsecond=0)
        
#     return ultimo_envio

# @shared_task
# def processar_disparo(campaign_id):
#     """
#     O Atirador: formata a URL, faz o scraping, limpa o Markdown e manda para o WhatsApp.
#     """
#     try:
#         campaign = Campaign.objects.get(id=campaign_id)
#     except Campaign.DoesNotExist:
#         return "Campanha não encontrada."

#     agora = timezone.localtime()
#     dia_da_semana = agora.weekday()
#     modified_url = campaign.dynamic_url

#     # =========================================================================
#     # LÓGICA DE INJEÇÃO DE DATAS NA URL (SMR CLIPPING)
#     # =========================================================================
#     if campaign.schedule_type == 'MULTIPLO':
#         horarios_do_dia = []
#         if dia_da_semana < 5 and campaign.weekday_times:
#             horarios_do_dia = [h.strip() for h in campaign.weekday_times.split(',') if h.strip()]
#         elif dia_da_semana >= 5 and campaign.weekend_times:
#             horarios_do_dia = [h.strip() for h in campaign.weekend_times.split(',') if h.strip()]

#         # Se tem mais de 1 horário no dia, injeta intervalo
#         if len(horarios_do_dia) > 1:
#             data_fim_str = agora.strftime('%d/%m/%Y %H:%M')
            
#             data_inicio_calc = calcular_ultimo_horario_passado(horarios_do_dia, agora)

#             if data_inicio_calc:
#                 # Soma 1 minuto para não pegar repetido (ex: 10:01)
#                 data_inicio_obj = data_inicio_calc + timedelta(minutes=1)
#                 data_inicio_str = data_inicio_obj.strftime('%d/%m/%Y %H:%M')
#             else:
#                  data_inicio_str = (agora - timedelta(days=1)).strftime('%d/%m/%Y %H:%M')

#             preview_param_raw = f"{data_inicio_str} | {data_fim_str}"

#             # Reconstrói a URL injetando a regra
#             parsed_url = urlparse(campaign.dynamic_url)
#             query_params = parse_qs(parsed_url.query)

#             new_query_parts = {}
#             for key, values in query_params.items():
#                 if key.lower() != 'preview':
#                     new_query_parts[key] = values[0]

#             new_query_parts['preview'] = preview_param_raw
#             new_query = urlencode(new_query_parts)
#             modified_url = urlunparse(parsed_url._replace(query=new_query))
#             logger.info(f"URL Múltipla Montada: {modified_url}")
#         else:
#              logger.info(f"Apenas 1 horário programado hoje. Usando URL crua de 24h.")
#     # =========================================================================

#     # 1. Scraping
#     try:
#         headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
#         response = httpx.get(modified_url, headers=headers, timeout=15.0)
#         response.raise_for_status()
#         html_cru = response.text
#     except Exception as e:
#         logger.error(f"Erro ao baixar URL: {e}")
#         return "Falha no Scraping"

#     # 2. Conversão para Markdown
#     soup = BeautifulSoup(html_cru, 'html.parser')

#     for tag in soup.find_all(['b', 'strong']):
#         texto_interno = tag.get_text(strip=True)
#         if texto_interno:
#             tag.replace_with(f"*{texto_interno}*")

#     for br in soup.find_all('br'):
#         br.replace_with('\n')

#     for p in soup.find_all('p'):
#         p.append('\n\n')

#     texto_formatado = soup.get_text(separator='').strip()
#     texto_formatado = re.sub(r'\n{3,}', '\n\n', texto_formatado)
    
#     if not texto_formatado:
#         texto_formatado = "*(Sem notícias neste intervalo)*"

#     # 3. Disparo WhatsApp Node
#     payload = {
#         "sessionId": campaign.session.session_id,
#         "jid": campaign.group_jid,
#         "message": texto_formatado
#     }

#     try:
#         logger.info(f"Disparando mensagem para {campaign.group_name}...")
#         res = httpx.post("http://mensageria:3000/send_message", json=payload, timeout=10.0)
#         return res.json()
#     except Exception as e:
#         logger.error(f"Erro de conexão Node: {e}")
#         return "Falha interna"

from celery import shared_task
from celery.utils.log import get_task_logger
from django.utils import timezone
from datetime import datetime, timedelta
import httpx
from .models import Campaign

logger = get_task_logger(__name__)

# --- CONFIGURAÇÕES DE TOLERÂNCIA ---
JANELA_TOLERANCIA_MINUTOS = 60 # Tempo máximo de atraso aceitável se o servidor cair
MAX_TENTATIVAS_ENVIO = 5       # Quantas vezes o worker vai tentar se o WhatsApp estiver offline
INTERVALO_RETRY_SEGUNDOS = 300 # 5 minutos de espera entre tentativas falhas

@shared_task
def checar_agendamentos():
    """
    Cronjob (Celery Beat) que roda a cada 1 minuto.
    Ele não faz o disparo, apenas seleciona quem deve disparar e joga na Fila (Redis).
    """
    agora = timezone.localtime()
    campanhas_ativas = Campaign.objects.filter(is_active=True)
    
    limite_tolerancia = timedelta(minutes=JANELA_TOLERANCIA_MINUTOS)

    for camp in campanhas_ativas:
        
        # ---------------------------------------------------------
        # REGRA 1: DISPARO ÚNICO
        # ---------------------------------------------------------
        if camp.schedule_type == 'UNICO' and camp.single_time:
            # Transforma a hora agendada em um datetime completo de "hoje"
            agendado = timezone.make_aware(datetime.combine(agora.date(), camp.single_time))
            
            # Valida se estamos DENTRO DA JANELA e se ainda NÃO foi enviado hoje
            if agendado <= agora <= (agendado + limite_tolerancia):
                # Se não tem last_sent, ou se o last_sent é mais antigo que a hora agendada
                if not camp.last_sent or camp.last_sent < agendado:
                    logger.info(f"⏰ [Janela OK] Acionando Disparo ÚNICO para campanha {camp.id}...")
                    
                    # Atualiza a memória ANTES de enviar para a fila para evitar duplicação em caso de lentidão
                    camp.last_sent = agora
                    camp.is_active = False # ÚNICO desativa após disparar
                    camp.save()
                    
                    # Delega o trabalho pesado para o Worker
                    processar_disparo.delay(camp.id)

        # ---------------------------------------------------------
        # REGRA 2: DISPARO MÚLTIPLO (RECORRENTE)
        # ---------------------------------------------------------
        elif camp.schedule_type == 'MULTIPLO':
            # Descobre se hoje é fim de semana (5 = Sábado, 6 = Domingo)
            is_weekend = agora.weekday() >= 5
            
            horarios_str = camp.weekend_times if is_weekend else camp.weekday_times
            if not horarios_str:
                continue # Se estiver vazio para hoje, pula

            # Limpa os horários e transforma em lista: "08:00, 12:00" -> ["08:00", "12:00"]
            lista_horarios = [h.strip() for h in horarios_str.split(',') if h.strip()]

            for hora_str in lista_horarios:
                try:
                    hora_obj = datetime.strptime(hora_str, '%H:%M').time()
                    agendado = timezone.make_aware(datetime.combine(agora.date(), hora_obj))
                    
                    # Valida a janela de tolerância para este horário específico
                    if agendado <= agora <= (agendado + limite_tolerancia):
                        # Valida se ESTE horário específico já foi enviado hoje
                        if not camp.last_sent or camp.last_sent < agendado:
                            logger.info(f"⏰ [Janela OK] Acionando MÚLTIPLO ({hora_str}) para campanha {camp.id}...")
                            
                            camp.last_sent = agora
                            camp.save()
                            
                            processar_disparo.delay(camp.id)
                            break # Evita enviar dois horários no mesmo minuto se houver erro de configuração
                except ValueError:
                    logger.error(f"Erro ao ler formato de hora na campanha {camp.id}: {hora_str}")
                    continue


# -------------------------------------------------------------------------
# O WORKER QUE FAZ O TRABALHO PESADO (COM AUTO-RETRY)
# bind=True permite que a task gerencie a si mesma (self.retry)
# -------------------------------------------------------------------------
@shared_task(bind=True, max_retries=MAX_TENTATIVAS_ENVIO)
def processar_disparo(self, campaign_id):
    """
    Task do Worker. Pega a URL, extrai o HTML (Scraping) e envia para o Node.js.
    Se a internet cair ou o Node falhar, ela mesma se reagenda (Auto-Retry).
    """
    try:
        camp = Campaign.objects.get(id=campaign_id)
        session_id = camp.session.session_id

        # 1. Faz o Web Scraping da URL de Notícias (SMR)
        logger.info(f"[Task {self.request.id}] Baixando notícias da URL...")
        headers = {'User-Agent': 'Mozilla/5.0'}
        
        # Timeout curto. Se a internet do servidor estiver ruim, ele cai pro "except" e tenta depois
        response_url = httpx.get(camp.dynamic_url, headers=headers, timeout=15.0)
        response_url.raise_for_status() 
        conteudo_html = response_url.text

        # 2. Envia para a Mensageria Node.js
        logger.info(f"[Task {self.request.id}] Enviando para a fila do Node.js (Conta: {session_id})...")
        payload = {
            "sessionId": session_id,
            "jid": camp.group_jid,
            "message": conteudo_html # O envio do texto extraído
        }
        
        response_node = httpx.post("http://mensageria:3000/send_message", json=payload, timeout=15.0)
        
        # Se o Node.js devolver erro 503 (Sessão não aberta) ou similar, isso gera exceção
        response_node.raise_for_status()
        
        logger.info(f"✅ Disparo concluído com sucesso: Grupo {camp.group_name}")
        return {"status": "success"}

    except httpx.RequestError as exc:
        # Erro de rede (ex: Servidor do site de notícias fora do ar, ou Node.js desligado)
        logger.warning(f"⚠️ Erro de rede. Retentando em {INTERVALO_RETRY_SEGUNDOS}s... Falha: {exc}")
        raise self.retry(exc=exc, countdown=INTERVALO_RETRY_SEGUNDOS)
        
    except httpx.HTTPStatusError as exc:
        # Erro de Servidor (ex: Erro 503 - Celular do WhatsApp sem área)
        logger.warning(f"⚠️ Falha no Node.js/Site. Retentando em {INTERVALO_RETRY_SEGUNDOS}s... Status: {exc.response.status_code}")
        raise self.retry(exc=exc, countdown=INTERVALO_RETRY_SEGUNDOS)
        
    except Exception as exc:
        # Erros inesperados genéricos
        logger.error(f"❌ Erro fatal no disparo da campanha {campaign_id}: {exc}")
        # Apenas tenta de novo se não for a última tentativa
        raise self.retry(exc=exc, countdown=INTERVALO_RETRY_SEGUNDOS)