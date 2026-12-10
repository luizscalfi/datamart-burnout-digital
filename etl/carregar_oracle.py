"""ETL - Carga (Load) das tabelas do Data Mart no Oracle.

Conecta ao Oracle (no trabalho, o Oracle FreeSQL em nuvem via TCPS) e envia
os CSVs gerados por transformar.py. As tabelas precisam existir antes
(sql/01_ddl_esquema_estrela.sql).

Credenciais vêm de variáveis de ambiente, nunca do código:
  ORACLE_USER, ORACLE_PASSWORD, ORACLE_DSN
  (ORACLE_DSN no formato tcps://host:porta/servico ou uma string de conexão)

Execução: python etl/carregar_oracle.py
"""

import os
from pathlib import Path

import oracledb
import pandas as pd
from sqlalchemy import create_engine

saida = Path("saida")


# Função criadora de conexão para o SQLAlchemy usar o oracledb nativamente
def get_connection():
    return oracledb.connect(
        user=os.environ["ORACLE_USER"],
        password=os.environ["ORACLE_PASSWORD"],
        dsn=os.environ["ORACLE_DSN"],
    )


engine = create_engine("oracle+oracledb://", creator=get_connection)

# Dimensões antes da fato, por causa das chaves estrangeiras
tabelas = [
    ("dim_usuario", "dim_usuario.csv"),
    ("dim_ocupacao", "dim_ocupacao.csv"),
    ("dim_saude_mental", "dim_saude_mental.csv"),
    ("fato_metricas_digitais", "fato_metricas_digitais.csv"),
]

for tabela, arquivo in tabelas:
    df = pd.read_csv(saida / arquivo)
    # Carga em lote; if_exists="append" mantém o DDL com as chaves criadas antes
    df.to_sql(tabela, engine, if_exists="append", index=False, chunksize=1000)
    print(f"{tabela}: {len(df)} linhas carregadas")
