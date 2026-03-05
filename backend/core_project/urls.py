from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('whatsapp/', include('core_whatsapp.urls')),
    path('dispatcher/', include('dispatcher.urls')),

    path('', lambda request: redirect('dashboard_home'), name='raiz'),
]
