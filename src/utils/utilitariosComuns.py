# src/utils/utilitariosComuns.py
from datetime import datetime
from dateutil.relativedelta import relativedelta
import locale
from email_utils.email_config import EMAIL_TEMPLATES
from data.conexaoGraph import conexaoGraph
import logging

from utils.config import ambiente, email_to, email_to_rh

locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')


class utilitariosComuns:
    def __init__(self):
        self.conexaoGraph = conexaoGraph()

    def formatar_nome(self, nome):
        """Formata o nome com a primeira letra maiúscula de cada palavra."""
        return ' '.join(word.capitalize() for word in nome.split()) if nome else ""

    def _gerar_tabela_html(self, colunas, dados, emojis=None):
        """Gera a estrutura de uma tabela HTML a partir de colunas e dados."""
        tabela = "<table border='1' cellpadding='5' cellspacing='0' style='border-collapse: collapse; width: 100%;'>"
        tabela += "<tr style='background-color: #d3d3d3; color: black;'>"
        for coluna in colunas:
            tabela += f"<th>{coluna}</th>"
        tabela += "</tr>"
        for linha in dados:
            tabela += "<tr>"
            for i, valor in enumerate(linha):
                emoji = emojis[i] if emojis and i < len(emojis) else ""
                tabela += f"<td>{emoji} {valor}</td>"
            tabela += "</tr>"
        tabela += "</table>"
        return tabela

    def gerar_corpo_email_aniversariantes_duplicados(self, saudacao, mensagem, colunas, dados, emojis=None):
        """Gera apenas a tabela HTML do email de aniversariantes, sem assinatura final."""
        corpo = f"<strong>{saudacao}</strong><br>{mensagem}<br><br>"
        corpo += self._gerar_tabela_html(colunas, dados, emojis)
        return corpo

    def gerar_corpo_email_aniversariantes(self, saudacao, mensagem, colunas, dados, emojis=None):
        """Gera o corpo HTML do email de aniversariantes."""
        corpo = f"<strong>{saudacao}</strong><br>{mensagem}<br><br>"
        corpo += self._gerar_tabela_html(colunas, dados, emojis)
        corpo += "<br>Atenciosamente,<br>Equipe de Gestão de Pessoas"
        return corpo

    def gerar_email_com_imagem(self, imagem_src, texto_alt, link=None):
        """Gera um email com imagem centralizada, com ou sem link."""
        link_tag = f'<a href="{link}" style="display: flex; justify-content: center; align-items: center;">' if link else '<a style="display: flex; justify-content: center; align-items: center;">'
        return f"""<html><body style="display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0;">
                    {link_tag}
                        <img src="{imagem_src}" alt="{texto_alt}">
                    </a></body></html>"""

    def enviar_email_mensal_rh_sobre_gestores(self, list_gestores_sem_email, data_simulada=None):
        """
        Envia um e-mail mensal para o RH listando os gestores que não possuem um e-mail válido cadastrado.

        O envio em ambiente de produção (PRD) ocorre apenas no dia 27 de cada mês.
        Nenhum e-mail é enviado se a lista de gestores estiver vazia.
        """
        data_referencia = data_simulada or datetime.now()

        # 1. Adicionada a verificação para enviar o e-mail apenas no dia 27 em ambiente de produção.
        if ambiente == "PRD" and data_referencia.day != 27:
            logging.info("Hoje não é dia 27. O e-mail com a lista de gestores sem e-mail não será enviado.")
            return

        # 2. Adicionada a verificação para não enviar e-mail se a lista estiver vazia.
        if list_gestores_sem_email.empty:
            logging.info("Nenhum gestor sem e-mail encontrado. E-mail para o RH não será enviado.")
            return

        template = EMAIL_TEMPLATES["RH_LISTA_SUPERIORES_SEM_EMAIL"]
        assunto = template["assunto"]
        mes_seguinte = (data_referencia + relativedelta(months=1)).strftime('%B').capitalize()

        # Extrai os nomes dos gestores para a tabela do e-mail.
        dados_tabela = [[row['Nome']] for _, row in list_gestores_sem_email.iterrows()]

        # Gera o corpo do e-mail usando a função auxiliar.
        body = self.gerar_corpo_email_aniversariantes(
            template["saudacao"],
            template["mensagem"].format(mes_seguinte=mes_seguinte),
            template["colunas"],
            dados_tabela
        )

        # 3. Refatorado para usar a função 'enviar_email_formatado', que já trata os ambientes PRD e QAS.
        logging.info(f"Enviando e-mail para o RH com {len(dados_tabela)} gestores sem e-mail cadastrado.")
        self.enviar_email_formatado([email_to_rh], assunto, body)

    def enviar_email_formatado(self, destinatarios, assunto, body):
        """Função auxiliar para enviar e-mails, tratando ambiente de QAS/PRD."""
        if not destinatarios:
            logging.warning("Nenhum destinatário para o e-mail.")
            return

        email_para_envio = destinatarios
        if ambiente == "QAS":
            email_para_envio = email_to.split(',') if isinstance(email_to, str) else email_to
            self.conexaoGraph.enviar_email(email_para_envio, assunto, body)