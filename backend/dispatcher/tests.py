from django.test import TestCase
from django.urls import reverse
from core_whatsapp.models import WhatsappSession
from .models import Campaign


class DispatcherViewsTest(TestCase):
    def setUp(self):
        """
        O setUp roda ANTES de cada teste;
        é aqui que preparamos o BD falso que o django cria só para testar
        """
        # vamos criar uma sessão fake para a page de Novo Disparo não ficar vazia
        self.session_teste = WhatsappSession.objects.create(
            session_id="conta_teste_01",
            status="open",
        )

    def test_dashboard_carrega_com_sucesso(self):
        """
        Testa se a page principal (Dashboard) responde com status 200 OK e usa o HTML certo.
        """
        # 'reverse' busca a URL pelo 'name' que esta no urls.py
        url = reverse('dashboard_home')
        response = self.client.get(url)

        # o teste passará se o status for 200
        self.assertEqual(response.status_code, 200)
        # o teste passará se ele renderizou o arquivo dashboard.html
        self.assertTemplateUsed(response, 'core_project/dashboard.html')

    def test_pagina_novo_disparo_carrega_corretamente(self):
        """
        testa se a tela de criar disparo carrega e mostra a conta conectada
        """
        url = reverse('campaign_create')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

        # verifica se o texto do botão/titulo está na tela (simulando visão do usuario)
        self.assertContains(response, "Novo Agendamento")

        # verifica se a sessão que criamos no setUp apareceu no '<select>' da tela
        self.assertContains(response, "conta_teste_01")
