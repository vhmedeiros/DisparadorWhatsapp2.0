import httpx
import logging

logger = logging.getLogger(__name__)

class WhatsappClient:
    """
    Classe Sênior de comunicação com o microserviço Node.js (Mensageria).
    Utilizamos o 'httpx' pois ele é moderno, mais veloz que o 'requests' e possui
    suporte nativo a chamadas assíncronas (async/await) para futura escalabilidade.
    """
    
    # O host é 'mensageria' porque é o nome exato do container no docker-compose.yml
    BASE_URL = "http://mensageria:3000"

    @classmethod
    def start_session(cls, session_id: str) -> dict:
        """
        Envia a ordem para o Node.js ligar os motores e inicializar a conexão Baileys.
        """
        url = f"{cls.BASE_URL}/session/start"
        payload = {"sessionId": session_id}
        
        try:
            # Timeout de 30s pois o Node.js pode demorar para baixar a versão recente do WhatsApp Web
            response = httpx.post(url, json=payload, timeout=30.0)
            response.raise_for_status()
            return response.json()
            
        except httpx.RequestError as exc:
            logger.error(f"Erro de conexão ao tentar iniciar sessão '{session_id}': {exc}")
            return {"state": "error", "message": str(exc)}

    @classmethod
    def get_state(cls, session_id: str) -> dict:
        """
        Pergunta ao Node.js qual é o status atual da sessão (qr_required, open, etc).
        """
        url = f"{cls.BASE_URL}/session/state"
        params = {"sessionId": session_id}
        
        try:
            # Timeout de 10s pois é apenas uma consulta rápida na memória (cache) do Node.js
            response = httpx.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            return response.json()
            
        except httpx.RequestError as exc:
            logger.error(f"Erro ao buscar status da sessão '{session_id}': {exc}")
            return {"state": "error", "message": str(exc)}

    @classmethod
    def get_groups(cls, session_id: str) -> dict:
        """
        Busca os grupos de uma sessão ESPECÍFICA no Node.js.
        Retorna um dicionário que será ordenado pela view do Django.
        """
        # Mantive a rota /group_jids que você usava antes, mas agora enviando o session_id
        url = f"{cls.BASE_URL}/group_jids"
        params = {"sessionId": session_id}
        
        try:
            # Usando httpx e passando os query params (?sessionId=...)
            response = httpx.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            
            # Retorna o dicionário JSON devolvido pelo Node.js
            return response.json()
            
        except httpx.RequestError as exc:
            logger.error(f"Erro ao buscar os grupos da sessão '{session_id}': {exc}")
            return {}