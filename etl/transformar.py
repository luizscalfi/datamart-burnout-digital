"""ETL - Extração e transformação para o Data Mart de burnout digital.

Lê o CSV bruto do Kaggle, aplica as regras de negócio e gera as três
dimensões e a tabela fato do esquema estrela em ./saida.

Execução: python etl/transformar.py caminho/do/arquivo.csv [--linhas 5000]
"""

import argparse
from pathlib import Path

import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("arquivo", nargs="?", default="data/digital_burnout_productivity_dataset.csv")
parser.add_argument(
    "--linhas",
    type=int,
    default=5000,
    help="Versão miniatura: só as N primeiras linhas (o Oracle FreeSQL tem cota "
    "de espaço, erro ORA-01536). Use 0 para carregar a base inteira.",
)
args = parser.parse_args()
saida = Path("saida")
saida.mkdir(exist_ok=True)

print("1. Carregando a base original...")
# O CSV do Kaggle usa vírgula; depois de salvo no Excel, vira ponto e vírgula
# e ganha BOM. O separador é detectado pela primeira linha.
with open(args.arquivo, encoding="utf-8-sig") as f:
    sep = ";" if ";" in f.readline() else ","
df = pd.read_csv(args.arquivo, sep=sep, encoding="utf-8-sig", nrows=args.linhas or None)

print("2. Aplicando regras de negócio e limpando dados...")
# Nomes sem espaços e em minúsculas (o Kaggle traz "User_id")
df.columns = df.columns.str.strip().str.lower()

# Convertendo a idade exata em faixa etária
# Obs.: o primeiro intervalo é (0, 25], então idades abaixo de 18 também
# entram em "18-25", como no trabalho apresentado.
bins = [0, 25, 35, 50, 100]
labels = ["18-25", "26-35", "36-50", "50+"]
df["faixa_etaria"] = pd.cut(df["age"], bins=bins, labels=labels, right=True)

# Métricas numéricas da fato. Se o Excel salvou casas decimais com vírgula,
# converte para ponto. Nulos viram zero para o banco não recusar a carga.
cols_num = [
    "social_media_hours", "doomscrolling_duration", "stress_level",
    "sleep_quality", "emotional_exhaustion", "burnout_risk",
]
for col in cols_num:
    if df[col].dtype == "object":
        df[col] = df[col].str.replace(",", ".").astype(float)
df[cols_num] = df[cols_num].fillna(0)

print("3. Criando as dimensões...")


def dimensao(colunas, chave):
    """Combinações distintas das colunas, com chave substituta a partir de 1."""
    dim = df[colunas].drop_duplicates().dropna().reset_index(drop=True)
    dim.index.name = chave
    dim = dim.reset_index()
    dim[chave] += 1
    return dim


dim_usuario = dimensao(["faixa_etaria", "device_usage_type"], "sk_usuario")
dim_ocupacao = dimensao(["occupation", "work_mode", "workspace_quality"], "sk_ocupacao")
dim_saude_mental = dimensao(["mental_state", "productivity_category"], "sk_saude_mental")

print("4. Criando a tabela fato...")
# Cruzando os dados para trazer as chaves substitutas
df_fato = df.merge(dim_usuario, on=["faixa_etaria", "device_usage_type"], how="left")
df_fato = df_fato.merge(dim_ocupacao, on=["occupation", "work_mode", "workspace_quality"], how="left")
df_fato = df_fato.merge(dim_saude_mental, on=["mental_state", "productivity_category"], how="left")

cols_fato = ["sk_usuario", "sk_ocupacao", "sk_saude_mental", "user_id"] + cols_num
fato_metricas = df_fato[cols_fato].copy()
fato_metricas.index.name = "id_fato"
fato_metricas = fato_metricas.reset_index()
fato_metricas["id_fato"] += 1

print("5. Exportando o Data Mart para a pasta saida...")
dim_usuario.to_csv(saida / "dim_usuario.csv", index=False)
dim_ocupacao.to_csv(saida / "dim_ocupacao.csv", index=False)
dim_saude_mental.to_csv(saida / "dim_saude_mental.csv", index=False)
fato_metricas.to_csv(saida / "fato_metricas_digitais.csv", index=False)
print(
    f"   dim_usuario={len(dim_usuario)}  dim_ocupacao={len(dim_ocupacao)}  "
    f"dim_saude_mental={len(dim_saude_mental)}  fato={len(fato_metricas)}"
)
