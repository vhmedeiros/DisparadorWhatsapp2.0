# import os
# from pathlib import Path
# from dotenv import load_dotenv

# # Build paths inside the project like this: BASE_DIR / 'subdir'.
# BASE_DIR = Path(__file__).resolve().parent.parent

# dotenv_path = BASE_DIR.parent / '.env'

# # carrega variaveis do arquivo .env
# load_dotenv(dotenv_path)

# # Print de segurança: isso vai aparecer no seu terminal e provar se ele achou o arquivo
# print(f"Lendo .env do caminho: {dotenv_path}")
# print(
#     f"SECRET_KEY carregada: {'SIM' if os.environ.get('SECRET_KEY') else 'NÃO'}")

# # SECURITY WARNING: keep the secret key used in production secret!
# SECRET_KEY = os.environ.get(
#     'SECRET_KEY', 'u(o79%&0p-mi@h0os2_8^8a*0v^&oz8(fh6^2*647j0=exe=i$')

# # SECURITY WARNING: don't run with debug turned on in production!
# # DEBUG = os.environ.get('DEBUG', False) == 'True'
# DEBUG = True

# env_hosts = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1,*')
# ALLOWED_HOSTS = [host.strip() for host in env_hosts.split(',')]


# # Application definition

# INSTALLED_APPS = [
#     'django.contrib.admin',
#     'django.contrib.auth',
#     'django.contrib.contenttypes',
#     'django.contrib.sessions',
#     'django.contrib.messages',

#     # whitenoise para css
#     'whitenoise.runserver_nostatic',
#     'django.contrib.staticfiles',

#     # apps
#     'core_whatsapp',
#     'dispatcher',
# ]

# MIDDLEWARE = [
#     'django.middleware.security.SecurityMiddleware',

#     # white noise: deve ficar nessa posição, logo abaixo do securitymiddleware
#     'whitenoise.middleware.WhiteNoiseMiddleware',

#     'django.contrib.sessions.middleware.SessionMiddleware',
#     'django.middleware.common.CommonMiddleware',
#     'django.middleware.csrf.CsrfViewMiddleware',
#     'django.contrib.auth.middleware.AuthenticationMiddleware',
#     'django.contrib.messages.middleware.MessageMiddleware',
#     'django.middleware.clickjacking.XFrameOptionsMiddleware',
# ]

# ROOT_URLCONF = 'core_project.urls'

# TEMPLATES = [
#     {
#         'BACKEND': 'django.template.backends.django.DjangoTemplates',
#         'DIRS': [BASE_DIR / 'core_project' / 'templates'],
#         'APP_DIRS': True,
#         'OPTIONS': {
#             'context_processors': [
#                 'django.template.context_processors.request',
#                 'django.contrib.auth.context_processors.auth',
#                 'django.contrib.messages.context_processors.messages',
#             ],
#         },
#     },
# ]

# WSGI_APPLICATION = 'core_project.wsgi.application'


# # Database
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',
#         'NAME': os.environ.get('DB_NAME', 'clipping_db'),
#         'USER': os.environ.get('DB_USER', 'admin'),
#         'PASSWORD': os.environ.get('DB_PASSWORD', 'adminpassword'),
#         # Este é o nome do serviço lá no docker-compose
#         'HOST': os.environ.get('DB_HOST', 'db'),
#         'PORT': os.environ.get('DB_PORT', '5432'),
#     }
# }

# AUTH_PASSWORD_VALIDATORS = [
#     {
#         'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
#     },
#     {
#         'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
#     },
#     {
#         'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
#     },
#     {
#         'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
#     },
# ]


# # Internationalization
# # https://docs.djangoproject.com/en/5.2/topics/i18n/
# LANGUAGE_CODE = 'pt-br'
# TIME_ZONE = 'America/Sao_Paulo'
# USE_I18N = True
# USE_TZ = True


# # Static files (CSS, JavaScript, Images)
# STATIC_URL = 'static/'

# # verifica se tem uma pasta 'static' com css/imagens proprios na raiz do projeto
# if os.path.exists(BASE_DIR / 'static'):
#     STATICFILES_DIRS = [BASE_DIR / 'static']

# # diretorio para django juntar todos os arquivos
# STATIC_ROOT = BASE_DIR / 'staticfiles'

# # ativa a compressão e o cache inteligente do whitenoise
# STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# # Default primary key field type
# # https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

# DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# # Configs do Celery e Redis
# CELERY_BROKER_URL = os.environ.get('REDIS_URL', 'redis://redis:6379/0')
# CELERY_RESULT_BACKEND = os.environ.get('REDIS_URL', 'redis://redis:6379/0')
# CELERY_ACCEPT_CONTENT = ['json']
# CELERY_TASK_SERIALIZER = 'json'
# CELERY_TIMEZONE = TIME_ZONE


import os
from pathlib import Path
from dotenv import load_dotenv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

dotenv_path = BASE_DIR.parent / '.env'

# carrega variaveis do arquivo .env
load_dotenv(dotenv_path)

# Print de segurança: isso vai aparecer no seu terminal e provar se ele achou o arquivo
print(f"Lendo .env do caminho: {dotenv_path}")
print(
    f"SECRET_KEY carregada: {'SIM' if os.environ.get('SECRET_KEY') else 'NÃO'}")

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get(
    'SECRET_KEY', 'u(o79%&0p-mi@h0os2_8^8a*0v^&oz8(fh6^2*647j0=exe=i$')

# SECURITY WARNING: don't run with debug turned on in production!
# DEBUG = os.environ.get('DEBUG', False) == 'True'
DEBUG = True

env_hosts = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1,*')
ALLOWED_HOSTS = [host.strip() for host in env_hosts.split(',')]

CSRF_TRUSTED_ORIGINS = [
    'http://disparadorwpp.vhmedeiros.dev.br:9091',
    'http://disparadorwpp.vhmedeiros.dev.br',
]
# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',

    # whitenoise para css
    'whitenoise.runserver_nostatic',
    'django.contrib.staticfiles',

    # apps
    'core_whatsapp',
    'dispatcher',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',

    # white noise: deve ficar nessa posição, logo abaixo do securitymiddleware
    'whitenoise.middleware.WhiteNoiseMiddleware',

    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'core_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'core_project' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'core_project.wsgi.application'


# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'clipping_db'),
        'USER': os.environ.get('DB_USER', 'admin'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'adminpassword'),
        # Este é o nome do serviço lá no docker-compose
        'HOST': os.environ.get('DB_HOST', 'db'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/
LANGUAGE_CODE = 'pt-br'
TIME_ZONE = 'America/Sao_Paulo'
USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'

# verifica se tem uma pasta 'static' com css/imagens proprios na raiz do projeto
if os.path.exists(BASE_DIR / 'static'):
    STATICFILES_DIRS = [BASE_DIR / 'static']

# diretorio para django juntar todos os arquivos
STATIC_ROOT = BASE_DIR / 'staticfiles'

# ativa a compressão e o cache inteligente do whitenoise
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Configs do Celery e Redis
CELERY_BROKER_URL = os.environ.get('REDIS_URL', 'redis://redis:6379/0')
CELERY_RESULT_BACKEND = os.environ.get('REDIS_URL', 'redis://redis:6379/0')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE
