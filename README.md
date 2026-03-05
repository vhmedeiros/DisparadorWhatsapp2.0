# 🚀 Mensageria (Automação de Clipping)

Um sistema *Enterprise* de mensageria assíncrona para automatizar o envio de links de clipping de notícias via WhatsApp. Construído com uma arquitetura de microsserviços para garantir alta disponibilidade, tolerância a falhas e isolamento de sessões.

## 🏗️ Arquitetura e Tecnologias

O projeto é dividido em dois motores principais que comunicam via API REST, orquestrados inteiramente via **Docker**:

### 1. Backend (O Cérebro)
Responsável pelas regras de negócio, interface de utilizador (UI), base de dados e agendamento de tarefas.
* **Framework:** Python / Django 5.x
* **Base de Dados:** PostgreSQL (Auditoria e persistência de Campanhas/Sessões)
* **Filas e Assincronismo:** Celery + Redis (Message Broker)
* **Frontend:** HTML5, Bootstrap 5, HTMX (Para reatividade em tempo real sem reload)
* **Web Scraping:** `httpx` (Para extração e preview de notícias)

### 2. Microsserviço Node.js (O Motor de Disparo)
Responsável pela comunicação direta com a API do WhatsApp.
* **Runtime:** Node.js + Express
* **Engine WPP:** Baileys (Whiskeysockets)
* **Feature:** Isolamento de instâncias (múltiplos números a rodar simultaneamente sem colisão de cache).

---

## ✨ Principais Funcionalidades

* **Gestão Multi-Sessão:** Conexão de dezenas de números de WhatsApp (telemóveis) em simultâneo. Geração dinâmica de QR Code no ecrã via HTMX.
* **Agendamentos Inteligentes:** * Disparos Únicos (Uma vez ao dia).
  * Disparos Múltiplos/Recorrentes (Seg-Sex e Fins de Semana separados).
* **Filtro de Grupos Dinâmico:** O sistema consulta o WhatsApp em tempo real e lista apenas os grupos pertencentes à sessão selecionada, em ordem alfabética.
* **Tolerância a Falhas (Fault Tolerance):**
  * **Janela de Tolerância:** Se o servidor for abaixo, o sistema retoma os disparos atrasados dentro de uma janela segura de 60 minutos.
  * **Auto-Retry:** Se o WhatsApp desconectar ou a rede falhar, o Celery tenta o disparo de novo automaticamente a cada 5 minutos (máximo de 5 vezes).
* **Painel Reativo (HTMX):** Paginação, filtros de pesquisa e atualização de status ocorrem em milissegundos, sem necessidade de recarregar a página.

---

## ⚙️ Como Instalar e Executar Localmente

### Pré-requisitos
* Docker e Docker Compose instalados na máquina.
* Git para clonar o repositório.

### Passo a Passo

1. **Clonar o repositório:**
   ```bash
   git clone [https://github.com/SEU_USUARIO/DisparadorWhatsapp2.0.git](https://github.com/SEU_USUARIO/DisparadorWhatsapp2.0.git)
   cd smr-mensageria-clipping

2 . **Iniciar os contentores com o Docker Compose:**

```bash
  docker-compose up -d --build
```
3 . **Gerar as tabelas da Base de Dados:**

```bash
docker-compose exec backend python manage.py makemigrations
docker-compose exec backend python manage.py migrate
```

4 . **Aceder ao Sistema:**
  
  Abrir o navegador e aceder a: http://localhost:8000/

---
## 🛡️ Estrutura de Pastas Principal
```Plaintext
/
├── core_project/           # Configurações globais do Django e Templates Base
├── core_whatsapp/          # App Django: Modelos de Sessão e Client API (httpx)
├── dispatcher/             # App Django: Regras de negócio, Campanhas e Tasks Celery
├── docker-compose.yml      # Orquestração da infraestrutura
└── mensageria/             # Código fonte do Microsserviço Node.js (Baileys)
```
---
## 👨‍💻 Autor
Desenvolvido para a MK Clipping.


```
Podes copiar este bloco inteiro e guardar como `README.md` na raiz da tua pasta. Depois disso, basta adicionares ao Git e fazeres o *push* para o GitHub para que o teu portefólio fique impecável. 

Avisa quando estiver tudo no repositório para avançarmos para a criação do teu primeiro teste
```