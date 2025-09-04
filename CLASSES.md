# Resumo da estrutura do código com classes
```
├───data
│    ├── conexaoGraph.py             # Gerencia a autenticação e o envio de e-mails via API Microsoft Graph.
│    ├── conexaoSenior.py            # Responsável pela conexão e extração de dados do banco de dados Oracle (Senior).
│    └── __init__.py                 # Transforma o diretório 'data' em um pacote Python.
│
├───email_utils
│    ├── aniversarioEmpresa.py       # Contém toda a lógica para criar e enviar e-mails de aniversário de empresa.
│    ├── aniversarioNascimento.py    # Contém toda a lógica para criar e enviar e-mails de aniversário de nascimento.
│    ├── email_config.py             # Centraliza os textos (assunto, corpo) de todos os templates de e-mail.
│    └── __init__.py                 # Transforma o diretório 'email_utils' em um pacote Python.
│
├───gerenciadores
│    ├── gerenciarAniversariantes.py # Filtra os dados para identificar quem são os aniversariantes do dia ou do mês.
│    ├── gerenciarColaboradores.py   # Classifica os funcionários, tratando casos de demissão, readmissão, etc.
│    ├── novaLogica.md               # Documentação com o planejamento de regras de negócio a serem implementadas.
│    └── __init__.py                 # Transforma o diretório 'gerenciadores' em um pacote Python.
│
├───script
│    ├── main.py                     # Arquivo principal que orquestra e executa todo o fluxo da aplicação.
│    └── __init__.py                 # Transforma o diretório 'script' em um pacote Python.
│
└───utils
     ├── config.py                   # Carrega e gerencia as variáveis de ambiente (credenciais, senhas, chaves).
     ├── utilitariosComuns.py        # Funções auxiliares usadas em todo o projeto (formatar nome, gerar HTML, etc.).
     └── __init__.py                 # Transforma o diretório 'utils' em um pacote Python.
```
---

```mermaid
classDiagram
    class Main {
        +conexao_senior: conexaoSenior
        +gerenciador_aniversariantes: gerenciadorAniversariantes
        +email_empresa: aniversarioEmpresa
        +email_nascimento: aniversarioNascimento
        +data_referencia: datetime
        +utilitaiosCommuns: utilitariosComuns
        +__init__()
        +processar_aniversariantes_empresa(df_validos, voltou_menos_6_meses, voltou_mais_6_meses)
        +processar_aniversariantes_nascimento(df_validos)
        +executar()
    }
```

---

```mermaid
classDiagram
    class conexaoSenior {
        +connection: Connection
        +cursor: Cursor
        +user_senior: str
        +password_senior: str
        +host_senior: str
        +port_senior: str
        +service_name_senior: str
        +__init__(**kwargs)
        +conexaoBancoSenior(tentativas, atraso)
        +desconectar()
        +consultaDadosSenior() : DataFrame
    }
```

---

```mermaid
classDiagram
    class conexaoGraph {
        +acessoTokenGraph()
        +enviaEmailGraph(email_to, subject, body)
        +enviar_email(lista_emails, assunto, corpo)
    }
```

---

```mermaid
classDiagram
    class gerenciadorAniversariantes {
        +__init__()
        +identificar_aniversariantes_mes_seguinte_duplicados(df_duplicados, data_simulada) : DataFrame
        +identificar_aniversariantes_mes_seguinte(df_validos, data_simulada) : DataFrame
        +identificar_aniversariantes_do_dia(df_validos, data_simulada) : DataFrame
        +identificar_aniversariantes_de_nascimento_do_dia(df_validos, data_simulada) : DataFrame
        +identificar_aniversariantes_de_nascimento_mes_seguinte(df_validos, data_simulada) : DataFrame
    }
```

---

```mermaid
classDiagram
    class aniversarioEmpresa {
        +utilitariosComuns: utilitariosComuns
        +conexaoGraph: conexaoGraph
        +__init__()
        +deve_enviar_email_mensal(data_referencia) : bool
        +enviar_email_rh_aniversariante_empresa_duplicados(df_mais_6_meses, df_menos_6_meses, data_simulada)
        +enviar_email_rh_aniversariante_empresa(aniversariantes_df, data_simulada)
        +enviar_emails_gestores_aniversariante_empresa(aniversariantes_df, data_simulada)
        +enviar_email_individual(row, template, hoje_str, e_star)
        +enviar_email_individual_aniversariante_empresa(aniversariantes_df, data_simulada)
        +enviar_email_individual_aniversariante_empresa_star(aniversariantes_df, data_simulada)
        +enviar_email_diario_gestor_aniversariante_empresa(aniversariantes_df, data_simulada)
    }
```

---

```mermaid
classDiagram
    class aniversarioNascimento {
        +utilitariosComuns: utilitariosComuns
        +conexaoGraph: conexaoGraph
        +__init__()
        +enviar_email_rh_aniversariantes_nascimento(aniversariantes_df, data_simulada)
        +enviar_emails_gestores_aniversariantes_nascimento(aniversariantes_df, data_simulada)
        +enviar_email_individual_aniversariante_nascimento(aniversariantes_df, data_simulada)
        +enviar_email_diario_gestor_aniversariante_nascimento(aniversariantes_df, data_simulada)
    }
```

---

```mermaid
classDiagram
    class utilitariosComuns {
        +conexaoGraph: conexaoGraph
        +__init__()
        +formatar_nome(nome) : str
        +_gerar_tabela_html(colunas, dados, emojis) : str
        +gerar_corpo_email_aniversariantes_duplicados(saudacao, mensagem, colunas, dados, emojis) : str
        +gerar_corpo_email_aniversariantes(saudacao, mensagem, colunas, dados, emojis) : str
        +gerar_email_com_imagem(imagem_src, texto_alt, link) : str
        +enviar_email_mensal_rh_sobre_gestores(list_gestores_sem_email, data_simulada)
        +enviar_email_formatado(destinatarios, assunto, body)
    }
```
---
