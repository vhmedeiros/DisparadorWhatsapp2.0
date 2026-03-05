import os
from celery import Celery
from celery.schedules import crontab

# diz ao Celery onde estão as configurações do proj
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core_project.settings')

# cria o robo
app = Celery('core_project')
# puxa as config do settings.py que começam com 'CELERY_
app.config_from_object('django.conf:settings', namespace='CELERY')
# manda o robo procurar arquivos 'tasks.py' dentro de todas as nossas apps
app.autodiscover_tasks()

# ligando o relogio (celery beat)
app.conf.beat_schedule = {
    'verificar-campanhas-a-cada-1-min': {
        'task': 'dispatcher.tasks.checar_agendamentos',
        'schedule': crontab(minute='*') # '* = a todo min'
    },
}