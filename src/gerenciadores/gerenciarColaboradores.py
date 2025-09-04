# Cria listas com colaboradores que: Não tem email pessoal acadastrado, nao tem email corporativo cadastrado, válidos, inválidos
""" 
Usuários válidos tem que ter:
- pelo menos uma matricula com situação diferente de 7
- pelo menos o email pessoal cadastrado
- superior cadastrado.
Caso contrario desses requisitos se torna um usuário inválido, que sera separado por listas de:
- Colaborador totalmente demitido (todas situalções das matriculas do cpf sao 7)
- Colaborador sem email pessoal
- Colaborador sem superior
"""
import logging
import pandas as pd

from utils.config import email_to_secretaria, email_to_rh

def classificar_usuarios(df, data_simulada):
    df = df.copy()

    df['Data_demissao'] = pd.to_datetime(df['Data_demissao'], errors='coerce')
    df.loc[df['Data_demissao'] == pd.Timestamp('1900-12-31'), 'Data_demissao'] = data_simulada
    df['Data_admissao'] = pd.to_datetime(df['Data_admissao'], errors='coerce')
    df['Tempo_empresa'] = pd.to_numeric(df['Tempo_empresa'], errors='coerce').fillna(0)

    validos = []
    demitidos = []
    cadastro_unico = []
    voltaram_mais_6_meses = []
    voltaram_menos_6_meses = []
    superior_sem_email = []

    for cpf, grupo in df.groupby('Cpf'):
        if grupo['Nome'].str.contains("Sobrenome do CEO", case=False).any() or \
           grupo['Superior'].str.contains("Nome Sobrenome de CEO", case=False, na=False).any():
            grupo['Email_superior'] = email_to_secretaria

        grupo = grupo.sort_values(['Data_admissao', 'Situacao'], ascending=[True, True])
        grupo = grupo.drop_duplicates(subset=['Data_admissao', 'Data_demissao'], keep='first').reset_index(drop=True)

        grupo_ativos = grupo[grupo['Situacao'] != 7]
        grupo_ativos_validos = grupo_ativos[grupo_ativos['Situacao_superior'] != 7]

        def tratar_superior(registro, grupo_ativos):
            registro = registro.copy()
            if pd.isna(registro['Superior']) or registro.get('Situacao_superior', 7) == 7:
                if grupo_ativos['Situacao_superior'].eq(7).all():
                    registro['Superior'] = "Posto de trabalho de superior não ocupado"
                    registro['Email_superior'] = email_to_rh
            email_gestor = registro.get('Email_superior', '')
            if not email_gestor or pd.isna(email_gestor) or email_gestor.strip() == "":
                nome_superior = registro.get('Superior', 'Nome não disponível')
                nomes_ja_incluidos = {d['Nome'] for d in superior_sem_email}
                if nome_superior not in nomes_ja_incluidos:
                    superior_sem_email.append({'Nome': nome_superior})
            return registro

        if len(grupo) == 1:
            registro = grupo.iloc[0]
            registro = tratar_superior(registro, grupo_ativos)
            if registro['Situacao'] != 7 and registro['Situacao_superior'] != 7:
                cadastro_unico.append(registro)
                validos.append(registro)
            else:
                demitidos.append(registro)
        else:
            if grupo_ativos.empty:
                demitidos.extend(grupo.to_dict('records'))
            else:
                intervalo_detectado = None
                for i in range(1, len(grupo)):
                    admissao_atual = grupo.iloc[i]['Data_admissao']
                    demissao_anterior = grupo.iloc[i - 1]['Data_demissao']
                    if pd.notnull(admissao_atual) and pd.notnull(demissao_anterior):
                        intervalo = (admissao_atual - demissao_anterior).days
                        intervalo_detectado = intervalo
                        break

                if not grupo_ativos_validos.empty:
                    cadastro_ativo = grupo_ativos_validos.iloc[-1].copy()
                else:
                    cadastro_ativo = grupo_ativos.iloc[-1].copy()

                cadastro_ativo['Data_admissao'] = grupo['Data_admissao'].min()
                cadastro_ativo['Tempo_empresa'] = round(grupo['Tempo_empresa'].sum())
                cadastro_ativo = tratar_superior(cadastro_ativo, grupo_ativos)
                validos.append(cadastro_ativo)

                if intervalo_detectado is not None:
                    if intervalo_detectado >= 180:
                        voltaram_mais_6_meses.append(cadastro_ativo)
                    else:
                        voltaram_menos_6_meses.append(cadastro_ativo)

    # Converte listas para DataFrames
    df_validos = pd.DataFrame([r.to_dict() if hasattr(r, 'to_dict') else r for r in validos])
    df_cadastro_unico = pd.DataFrame([r.to_dict() if hasattr(r, 'to_dict') else r for r in cadastro_unico])
    df_voltaram_mais_6_meses = pd.DataFrame([r.to_dict() if hasattr(r, 'to_dict') else r for r in voltaram_mais_6_meses])
    df_voltaram_menos_6_meses = pd.DataFrame([r.to_dict() if hasattr(r, 'to_dict') else r for r in voltaram_menos_6_meses])

    return {
        'validos': df_validos,
        'cadastro_unico': df_cadastro_unico,
        'voltou_mais_6_meses': df_voltaram_mais_6_meses,
        'voltou_menos_6_meses': df_voltaram_menos_6_meses,
        'superiores_sem_email': pd.DataFrame(superior_sem_email, columns=["Nome"])
    }
