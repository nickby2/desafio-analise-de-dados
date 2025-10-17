
import requests
import pandas as pd
from tqdm import tqdm
import os

base_url = "https://api.obrasgov.gestao.gov.br/obrasgov/api/projeto-investimento"
todos_os_projetos = []
pagina_atual = 0
tamanho_pagina = 50

print("Iniciando a extração de dados da API ObrasGov.br...")

while True:
    params = {'page': pagina_atual, 'size': tamanho_pagina}
    try:
        response = requests.get(base_url, params=params)
        if response.status_code == 200:
            data = response.json()
            projetos_da_pagina = data.get('content', [])
            if projetos_da_pagina:
                todos_os_projetos.extend(projetos_da_pagina)
                print(f"Página {pagina_atual + 1} extraída. Total de projetos: {len(todos_os_projetos)}")
            if data.get('last', True):
                print("Última página alcançada.")
                break
            pagina_atual += 1
        else:
            print(f"Erro ao aceder à página {pagina_atual + 1}. Status Code: {response.status_code}")
            break
    except requests.exceptions.RequestException as e:
        print(f"Ocorreu um erro de conexão: {e}")
        break

df_projetos = pd.DataFrame(todos_os_projetos)
if not df_projetos.empty:
    print(f"\nExtração finalizada! Foram carregados {len(df_projetos)} projetos.")
    display(df_projetos.head())
else:
    print("\nNenhum dado foi extraído.")

print(f"Linhas: {df_projetos.shape[0]}, Colunas: {df_projetos.shape[1]}")

df_projetos.info()

porcentagem_nulos = (df_projetos.isnull().sum() / len(df_projetos) * 100).sort_values(ascending=False)
print(porcentagem_nulos[porcentagem_nulos > 0])

display(df_projetos.describe())

print("\nSituação do Projeto:")
print(df_projetos['situacao'].value_counts())

df_tratado = df_projetos.copy()

df_tratado.columns = [col.lower().replace(' ', '_') for col in df_tratado.columns]

colunas_data = ['data_assinatura_convenio', 'data_inicio_previsto', 'data_fim_previsto']
for col in colunas_data:
    df_tratado[col] = pd.to_datetime(df_tratado[col], errors='coerce')

colunas_numericas = ['valor_investimento_total', 'valor_repasse_uniao']
for col in colunas_numericas:
    df_tratado[col] = pd.to_numeric(df_tratado[col], errors='coerce')

duplicatas = df_tratado.duplicated().sum()
if duplicatas > 0:
    df_tratado.drop_duplicates(inplace=True)
    print(f"Foram removidas {duplicatas} linhas duplicadas.")
else:
    print("Não foram encontradas linhas duplicadas.")

df_tratado['valor_investimento_total'].fillna(0, inplace=True)
df_tratado['valor_repasse_uniao'].fillna(0, inplace=True)

print("\nVerificação final do tratamento:")
df_tratado.info()
display(df_tratado.head())