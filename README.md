# Projeto de Automação de E-mails de Aniversário
Este projeto automatiza o envio de e-mails de felicitações para colaboradores em duas ocasiões: aniversário de tempo de empresa e aniversário de nascimento. O sistema busca os dados diretamente do banco de dados da Senior, classifica os usuários, identifica os aniversariantes e envia e-mails personalizados, adaptando seu comportamento para ambientes de teste (QAS) e produção (PRD).
- [x] E-mails para RH: mensal de *aniversariantes tempo de casa* (todo dia 27 do mês)
- [x] E-mails para gestores: mensal *aniversariantes tempo de casa* (todo dia 27 do mês)
- [x] E-mails para gestores: diário *aniversariantes de casa*
- [x] E-mails individuais para os *aniversariantes de casa* no dia do seu aniversário
- [x] E-mails para RH: mensal de *aniversariantes nascimento* (todo dia 27 do mês)
- [x] E-mails para gestores: mensal de *aniversariantes nascimento* (todo dia 27 do mês)
- [x] E-mails para gestores: diário *aniversariantes nascimento*
- [x] E-mails individuais para os *aniversariantes nascimento* no dia do seu aniversário
- [x] E-mails individuais para os *aniversariantes ESTRELAS de casa* no dia do seu aniversário

## 1. Funcionalidades Principais

### Aniversário de Tempo de Empresa:
- Envia e-mails individuais para os colaboradores no dia do seu aniversário de empresa, com artes diferentes para aniversariantes "comuns" e "estrela" (5, 10, 15+ anos).
- Envia um e-mail diário para cada gestor com a lista de aniversariantes da sua equipe.
- Envia um relatório mensal (todo dia 27) para o RH com todos os aniversariantes de tempo de empresa do próximo mês.
- [NOVO] Envia um e-mail mensal específico para o RH, listando separadamente os colaboradores readmitidos que fazem aniversário, diferenciando aqueles que retornaram em mais ou menos de 6 meses.

### Aniversário de Nascimento:
- Envia um e-mail com uma imagem personalizada para o colaborador no dia do seu aniversário.
- Envia um e-mail diário para o gestor com os aniversariantes de nascimento do dia na sua equipe.
- Envia um relatório mensal (todo dia 27) para o RH e para os gestores com os aniversariantes de nascimento do próximo mês.

### Gestão e Qualidade de Dados:
- [NOVO] Envia um e-mail mensal para o RH listando os gestores que não possuem um endereço de e-mail válido cadastrado no sistema, garantindo que a comunicação não seja perdida.
- O sistema classifica os colaboradores de forma inteligente, tratando casos de demissão, readmissão e múltiplos contratos para garantir que apenas os colaboradores "válidos" sejam processados.

## 2. Pré-requisitos
- Python 3.9 ou superior
- Acesso a um banco de dados Oracle (Senior)
- Credenciais da API do Microsoft Graph com permissão para enviar e-mails (sendMail)

## 3. Instalação

### Passo 1: Clonar o repositório
```
git clone <https://github.com/sophialberton/emailRH.git>
cd emailRH
```
### Passo 2: Criar e ativar um ambiente virtual
```
python -m venv venv
# No Windows:
venv\Scripts\activate
# No Linux/macOS:
source venv/bin/activate
```
### Passo 3: Instalar as dependências
O projeto já contém um arquivo requirements.txt. Para instalar as bibliotecas necessárias, execute:
```
pip install -r requirements.txt
```
## 4. Configuração do Ambiente
O comportamento do script é controlado por variáveis de ambiente definidas em um arquivo .env.

### Passo 1: Criar o arquivo de configuração
- Renomeie o arquivo .env.example para .env.

### Passo 2: Preencher as variáveis
- Abra o arquivo .env e preencha as seguintes informações:
    - Banco de Dados (Senior): host_senior, port_senior, service_name_senior, user_senior, password_senior.
    - API Microsoft Graph: TENANT_ID, CLIENT_ID, CLIENT_SECRET.
    - Imagens e Links: PICTUREBIRTH e LINKREDIRECT para os e-mails de aniversário.
    - Ambiente de Execução: AMBIENTE (defina como QAS ou PRD).

#### Diferenças entre Ambientes (QAS vs. PRD)

- A variável AMBIENTE no arquivo .env é fundamental, pois altera os destinatários dos e-mails para evitar envios incorretos durante os testes:
    - AMBIENTE=QAS (Ambiente de Teste):
        - Todos os e-mails (RH, gestores, colaboradores, etc.) serão enviados para os endereços definidos na variável EMAIL_TO_TESTE.
        - O e-mail remetente será o definido em EMAIL_FROM_TESTE.

    - AMBIENTE=PRD (Ambiente de Produção):
        - Os e-mails são enviados para os destinatários reais:
        - RH: E-mails definidos em EMAIL_TO_RH.
        - Colaboradores e Gestores: E-mails obtidos do banco de dados (Email_pessoal, Email_corporativo, Email_superior).
        - Listas de exceção: Endereços definidos em EMAIL_TO.
        - O e-mail remetente será o definido em EMAIL_FROM.

## 5. Como Executar

Para executar o script, utilize o seguinte comando a partir da raiz do projeto:
```
python src/script/main.py
```
- Para automação, recomenda-se agendar a execução deste comando para rodar diariamente através de uma ferramenta como o Agendador de Tarefas do Windows ou o Cron do Linux.

## 6. Arquitetura e Fluxo de Execução

- Abaixo estão os diagramas que representam o fluxo de atividades e a arquitetura do projeto.

### Diagrama de Atividades
```mermaid
graph TD
    A[Início da Execução] --> B{Configura Logs};
    B --> C{Conectar ao Banco de Dados Senior};
    C --> D[Busca e Classifica Colaboradores Válidos];

    subgraph Processo de Aniversário de Empresa
        D --> E[Aniversário de Empresa];
        E --> F{Identifica Aniversariantes do Próximo Mês};
        F --> G[Envia Relatório Mensal para RH e Gestores];
        E --> H{Identifica Aniversariantes do Dia};
        H --> H_Sub{Separa por tipo};
        H_Sub --> I_Star[Envia E-mail Individual para Aniversariantes Estrela];
        H_Sub --> I_Normal[Envia E-mail Individual para Aniversariantes Comuns];
        I_Star --> I_Gestor;
        I_Normal --> I_Gestor[Envia Notificação Diária para Gestor];
    end

    subgraph Processo de Aniversário de Nascimento
        D --> J[Aniversário de Nascimento];
        J --> K{Identifica Aniversariantes do Próximo Mês};
        K --> L[Envia Relatório Mensal para RH e Gestores];
        J --> M{Identifica Aniversariantes do Dia};
        M --> N[Envia E-mail Individual e Notificação para Gestor];
    end

    subgraph Finalização
        G --> Z{Desconectar do BD};
        I_Gestor --> Z;
        L --> Z;
        N --> Z;
    end

    Z --> FIM[Fim da Execução];
```
--- 
### Arquitetura do Projeto

```mermaid
graph TD;
    subgraph "Sistema de Automação"
        A["script/main.py (Orquestrador)"]
    end

    subgraph "Lógica de Negócio"
        B["gerenciadores/ (Regras de negócio)"]
        C["email_utils/ (Criação e envio de e-mails)"]
    end

    subgraph "Acesso a Dados e Utilitários"
        D["data/ (Conexões com BD e API)"]
        E["utils/ (Configurações e Funções Comuns)"]
    end

    A --> B;
    A --> C;
    C --> D;
    B --> E;
    C --> E;
```
---
