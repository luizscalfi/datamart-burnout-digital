"""Gráficos das duas necessidades de negócio.

Reproduz as consultas de sql/02_consultas_negocio.sql em pandas, sobre os
CSVs gerados por transformar.py, para gerar os gráficos sem depender do
Oracle. Saída em ./figuras.

Execução: python etl/graficos.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

saida, figuras = Path("saida"), Path("figuras")
figuras.mkdir(exist_ok=True)

fato = pd.read_csv(saida / "fato_metricas_digitais.csv")
dim_usuario = pd.read_csv(saida / "dim_usuario.csv")
base = fato.merge(dim_usuario, on="sk_usuario")  # INNER JOIN Dim_Usuario

# Necessidade 1: risco de burnout (barras) e doomscrolling (linha) por faixa etária
n1 = (
    base.groupby("faixa_etaria")
    .agg(doom=("doomscrolling_duration", "mean"), burnout=("burnout_risk", "mean"))
    .round(2)
    .sort_values("burnout", ascending=False)
)
print(n1)
fig, ax1 = plt.subplots(figsize=(9, 5))
barras = ax1.bar(n1.index, n1.burnout, color="tab:blue", alpha=0.7)
ax1.bar_label(barras, fmt="%.1f%%", padding=3, fontweight="bold")
ax1.set(ylim=(0, 100), xlabel="Faixa Etária")
ax1.set_ylabel("Risco de Burnout Médio (%)", color="tab:blue", fontweight="bold")
ax2 = ax1.twinx()
ax2.plot(n1.index, n1.doom, color="tab:red", marker="o", linewidth=2)
for x, v in zip(n1.index, n1.doom):
    ax2.annotate(f"{v:.1f}h", (x, v), textcoords="offset points", xytext=(0, 10),
                 ha="center", color="tab:red", fontweight="bold")
ax2.set_ylim(0, max(3, n1.doom.max() * 1.5))
ax2.set_ylabel("Média Doomscrolling (Hrs)", color="tab:red", fontweight="bold")
ax1.set_title("Risco de Burnout e Doomscrolling por Faixa Etária", fontweight="bold")
fig.tight_layout()
fig.savefig(figuras / "burnout_por_faixa_etaria.png", dpi=150)
plt.close(fig)

# Necessidade 2: exaustão emocional por perfil de uso do dispositivo
n2 = (
    base.groupby("device_usage_type")
    .agg(usuarios=("id_fato", "count"), exaustao=("emotional_exhaustion", "mean"))
    .round(2)
    .sort_values("exaustao")
)
print(n2)
fig, ax = plt.subplots(figsize=(9, 4.5))
barras = ax.barh(n2.index, n2.exaustao, color="tab:orange", alpha=0.8)
ax.bar_label(barras, fmt="%.1f", padding=6, fontweight="bold")
ax.set(xlim=(0, 10))
ax.set_xlabel("Nível de Exaustão Emocional (0 - 10)", fontweight="bold")
ax.set_ylabel("Perfil de Uso", fontweight="bold")
ax.set_title("Exaustão Emocional por Perfil de Uso do Dispositivo", fontweight="bold")
fig.tight_layout()
fig.savefig(figuras / "exaustao_por_perfil.png", dpi=150)
plt.close(fig)
