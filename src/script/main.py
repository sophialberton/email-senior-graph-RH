# src/script/main.py
import sys
import os
import logging
import socket
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv, find_dotenv

# --- INICIALIZAÇÃO E CONFIGURAÇÃO DE AMBIENTE ---
# Adiciona o caminho da pasta 'src' ao sys.path para permitir importações diretas
# de outros módulos do projeto (como 'data', 'gerenciadores', etc.).
src_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if src_path not in sys.path:
    sys.path.append(src_path)

from data.conexaoSenior import conexaoSenior
from gerenciadores.gerenciarColaboradores import classificar_usuarios
from gerenciadores.gerenciarAniversariantes import gerenciadorAniversariantes
from email_utils.aniversarioEmpresa import aniversarioEmpresa
from email_utils.aniversarioNascimento import aniversarioNascimento
from utils.config import dict_extract
from utils.utilitariosComuns import utilitariosComuns

# --- PONTO DE CONFIGURAÇÃO PARA SIMULAÇÃO ---
# Para testar o comportamento do script em uma data específica,
# descomente a linha abaixo e defina a data desejada.
# Se 'data_simulada' for None, o script usará a data atual.
# data_simulada = datetime.strptime("01/05/2025", "%d/%m/%Y")
data_simulada = None

def configurar_logs():
    """Configura o sistema de logging para registrar as operações em um arquivo e no console."""
    log_directory = os.path.join(os.getcwd(), "Logs")
    os.makedirs(log_directory, exist_ok=True)
    log_filename = os.path.join(log_directory, datetime.now().strftime("%Y-%m-%d") + "_log.log")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        encoding='utf-8',
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.FileHandler(log_filename), logging.StreamHandler(sys.stdout)],
        force=True
    )
    logging.info(f"Executando em: HOST={socket.gethostname()}, IP={socket.gethostbyname(socket.gethostname())}")

# --- CLASSE PRINCIPAL QUE ORQUESTRA A EXECUÇÃO ---
class Main:
    def __init__(self):
        """Inicializa a aplicação, carregando configurações e instanciando as classes necessárias."""
        load_dotenv(find_dotenv()) # Carrega as variáveis de ambiente do arquivo .env
        self.conexao_senior = conexaoSenior(**dict_extract["Senior"])
        self.gerenciador_aniversariantes = gerenciadorAniversariantes()
        self.email_empresa = aniversarioEmpresa()
        self.email_nascimento = aniversarioNascimento()
        self.data_referencia = data_simulada or datetime.now()
        self.utilitarios = utilitariosComuns()

    def processar_aniversariantes_empresa(self, cadastro_unico, voltou_menos_6_meses, voltou_mais_6_meses):
        """Método focado em todo o fluxo de aniversários de tempo de empresa."""
        logging.info(">>> Processando aniversariantes de tempo de empresa...")
        readmitidos = pd.concat([voltou_menos_6_meses, voltou_mais_6_meses], ignore_index=True)
        
        """ --- LÓGICA PARA COLABORADORES READMITIDOS (CASOS ESPECIAIS) --- """
        if not readmitidos.empty:
            aniversariantes_readmitidos = self.gerenciador_aniversariantes.identificar_aniversariantes_mes_seguinte(readmitidos, self.data_referencia)

            menos_6_meses_df = aniversariantes_readmitidos[
                aniversariantes_readmitidos['Nome'].isin(voltou_menos_6_meses['Nome'])
            ]
            mais_6_meses_df = aniversariantes_readmitidos[
                aniversariantes_readmitidos['Nome'].isin(voltou_mais_6_meses['Nome'])
            ]
            self.email_empresa.enviar_email_rh_aniversariante_empresa_duplicados(mais_6_meses_df, menos_6_meses_df, self.data_referencia)

        # Define manualmente a versão desejada: 1 para V1, 2 para V2
        versao = 1  # ou 2
        # ======================= VERSÃO 1 =======================
        if versao == 1:
            """--- Envio V1. MENSAL com apenas colaboradores que têm uma matrícula ---"""
            aniversariantes_mes_seguinte_df = self.gerenciador_aniversariantes.identificar_aniversariantes_mes_seguinte(cadastro_unico, self.data_referencia)
            """--- Envio V1. DIÁRIO com apenas colaboradores que têm uma matrícula ---"""
            aniversariantes_do_dia_df = self.gerenciador_aniversariantes.identificar_aniversariantes_do_dia(cadastro_unico, self.data_referencia)
            # logging.info("VERSAO 1 --> Validos separados\n" + cadastro_unico.to_string(max_cols=None))
            # logging.info("VERSAO 1 --> Menos 6 meses separados\n" + voltou_menos_6_meses.to_string(max_cols=None))

        # ======================= VERSÃO 2 =======================
        elif versao == 2:
            """ Junta os colaboradores que têm um cadastro com os que têm mais de um e ficaram fora menos de 6 meses """
            uniao_um_com_menos_6_meses = pd.concat([cadastro_unico, voltou_menos_6_meses], ignore_index=True)
            """--- Envio V2. MENSAL com colaboradores que têm um cadastro ou voltaram há menos de 6 meses ---"""
            aniversariantes_mes_seguinte_df = self.gerenciador_aniversariantes.identificar_aniversariantes_mes_seguinte(uniao_um_com_menos_6_meses, self.data_referencia)
            """--- Envio V2. DIÁRIO com colaboradores que têm um cadastro ou voltaram há menos de 6 meses ---"""
            aniversariantes_do_dia_df = self.gerenciador_aniversariantes.identificar_aniversariantes_do_dia(uniao_um_com_menos_6_meses, self.data_referencia)
            # logging.info("VERSAO 2\n" + uniao_um_com_menos_6_meses.to_string(max_cols=None))

        """--- LÓGICA MENSAL ---"""
        self.email_empresa.enviar_email_rh_aniversariante_empresa(aniversariantes_mes_seguinte_df, self.data_referencia) # E-mail para o RH
        self.email_empresa.enviar_emails_gestores_aniversariante_empresa(aniversariantes_mes_seguinte_df, self.data_referencia) # E-mails para Gestores

        """--- LÓGICA DIÁRIA (E-MAILS DE PARABÉNS) ---"""
        """Separa aniversariantes "Estrela" (5, 10, 15... anos) dos demais"""
        anos_star = [5, 10, 15, 20, 25, 30]
        aniversariantes_star_df = aniversariantes_do_dia_df[aniversariantes_do_dia_df['Anos_de_casa'].isin(anos_star)]
        aniversariantes_normais_df = aniversariantes_do_dia_df[~aniversariantes_do_dia_df['Anos_de_casa'].isin(anos_star)]

        """ Envia os e-mails individuais e a notificação diária para os gestores"""
        self.email_empresa.enviar_email_individual_aniversariante_empresa_star(aniversariantes_star_df, self.data_referencia)
        self.email_empresa.enviar_email_individual_aniversariante_empresa(aniversariantes_normais_df, self.data_referencia)
        self.email_empresa.enviar_email_diario_gestor_aniversariante_empresa(aniversariantes_do_dia_df, self.data_referencia)

    def processar_aniversariantes_nascimento(self, df_validos):
        """Método focado em todo o fluxo de aniversários de nascimento."""
        logging.info(">>> Processando aniversariantes de nascimento...")
        """ --- LÓGICA MENSAL ---"""
        aniversariantes_nasc_mes_seguinte_df = self.gerenciador_aniversariantes.identificar_aniversariantes_de_nascimento_mes_seguinte(df_validos, self.data_referencia)
        self.email_nascimento.enviar_email_rh_aniversariantes_nascimento(aniversariantes_nasc_mes_seguinte_df, self.data_referencia)
        self.email_nascimento.enviar_emails_gestores_aniversariantes_nascimento(aniversariantes_nasc_mes_seguinte_df, self.data_referencia)

        """ --- LÓGICA DIÁRIA ---"""
        aniversariantes_nasc_do_dia_df = self.gerenciador_aniversariantes.identificar_aniversariantes_de_nascimento_do_dia(df_validos, self.data_referencia)
        self.email_nascimento.enviar_email_individual_aniversariante_nascimento(aniversariantes_nasc_do_dia_df, self.data_referencia)
        self.email_nascimento.enviar_email_diario_gestor_aniversariante_nascimento(aniversariantes_nasc_do_dia_df, self.data_referencia)

    def executar(self):
        """Ponto de entrada principal que executa todo o processo."""
        logging.info(">>> Iniciando processo de envio de e-mails.")
        # Garante a conexão com o banco de dados antes de prosseguir
        if not self.conexao_senior.conexaoBancoSenior():
            logging.error("Falha ao conectar no banco de dados. Encerrando execução.")
            return

        try:
            # 1. Busca os dados brutos dos colaboradores
            colaboradores_df = self.conexao_senior.consultaDadosSenior()
            if colaboradores_df.empty:
                logging.warning("Nenhum colaborador encontrado. Encerrando execução.")
                return

            # 2. Classifica os colaboradores, separando-os em grupos
            resultados = classificar_usuarios(colaboradores_df, self.data_referencia)
            df_cadastro_unico = resultados['cadastro_unico']
            voltou_menos_6_meses = resultados['voltou_menos_6_meses']
            voltou_mais_6_meses = resultados['voltou_mais_6_meses']
            df_validos = resultados['validos']
            superiores_sem_email = resultados['superiores_sem_email']

            """Alertar para email_to_rh os superiores que não tem email válido""" 
            if not superiores_sem_email['Nome'].dropna().empty:
                self.utilitarios.enviar_email_mensal_rh_sobre_gestores(
                    list_gestores_sem_email=superiores_sem_email,
                    data_simulada=self.data_referencia
                )

            # 3. Executa os fluxos de processamento para cada tipo de aniversário
            self.processar_aniversariantes_empresa(df_cadastro_unico, voltou_menos_6_meses, voltou_mais_6_meses)
            self.processar_aniversariantes_nascimento(df_validos)

        finally:
            # Garante que a conexão com o banco de dados seja sempre fechada
            self.conexao_senior.desconectar()
            logging.info(">>> Processo finalizado.")

# --- PONTO DE EXECUÇÃO DO SCRIPT ---
# Garante que o código dentro deste bloco só será executado quando o arquivo for chamado diretamente
if __name__ == "__main__":
    configurar_logs()
    main_app = Main()
    main_app.executar()