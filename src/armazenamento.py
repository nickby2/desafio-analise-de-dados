import sqlite3

DATA_DIR = '../data'
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)
db_path = os.path.join(DATA_DIR, 'obrasgov.db')
nome_tabela = 'projetos_investimento'

try:
    db_connection = sqlite3.connect(db_path)
    df_tratado.to_sql(name=nome_tabela, con=db_connection, if_exists='replace', index=False)
    print(f"Dados carregados com sucesso na tabela '{nome_tabela}' em '{db_path}'.")
    
    df_from_db = pd.read_sql_query(f"SELECT * FROM {nome_tabela} LIMIT 5", db_connection)
    display(df_from_db)
finally:
    db_connection.close()