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

        # =========================================================
        # TRAVA DE SEGURANÇA: IGNORAR SE NÃO HOUVER NOTÍCIAS
        # =========================================================
        # Verifica se a frase padrão de link vazio está dentro do texto.
        # Usamos .lower() para não dar problema com letras maiúsculas/minúsculas.
        if "conteúdo sem notícias até o momento" in conteudo_html.lower():
            logger.info(f"🚫 Disparo cancelado: Sem notícias no momento. Grupo: {camp.group_name}")
            return {"status": "ignorado", "motivo": "sem noticias"}
        # =========================================================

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