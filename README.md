# Data Mart de burnout digital: esquema estrela com ETL em Python e Oracle

Data Mart para analisar o impacto do tempo de tela e do uso de dispositivos na exaustão e no risco de burnout de profissionais. Modelagem dimensional (Kimball, esquema estrela), ETL em Python com pandas e carga no Oracle em nuvem.

Trabalho de Iniciação Científica **"Análise sobre saúde digital e produtividade no trabalho"**, apresentado no **26º CONIC-SEMESP** em 10/11/2026 (categoria Concluído, área de Tecnologia da Informação).

## Problema

Dados comportamentais em grande volume são difíceis de analisar em sistemas transacionais (OLTP). Um Data Mart dimensional permite responder perguntas de saúde ocupacional com consultas OLAP simples, como:

1. Quais faixas etárias estão mais vulneráveis ao burnout?
2. O perfil de uso do dispositivo (trabalho, entretenimento ou equilibrado) se relaciona com a exaustão emocional?

## Dados

[Digital Burnout and Productivity Analytics](https://www.kaggle.com/datasets/aiexplorer77/digital-burnout-and-productivity-analytics) (Kaggle), com cerca de 5 milhões de registros. No trabalho foram carregadas as 5.000 primeiras linhas, por causa da cota de espaço do Oracle FreeSQL (`--linhas 0` carrega tudo).

O CSV não está no repositório. Baixe-o para `data/`.

## Arquitetura

![Esquema estrela](docs/esquema_estrela.jpeg)

- **Fato_Metricas_Digitais**: uma linha por indivíduo, com horas de redes sociais, doomscrolling, estresse, qualidade do sono, exaustão emocional e risco de burnout.
- **Dim_Usuario**: faixa etária e perfil de uso do dispositivo.
- **Dim_Ocupacao**: ocupação, modalidade de trabalho e qualidade do ambiente.
- **Dim_Saude_Mental**: estado mental e categoria de produtividade.

As dimensões usam chaves substitutas (`sk_*`) geradas no ETL.

| Etapa | Arquivo | O que faz |
|---|---|---|
| Transform | [`etl/transformar.py`](etl/transformar.py) | Lê o CSV (`;`, UTF-8 com BOM), converte vírgula decimal, discretiza a idade em faixas, trata nulos e monta as dimensões e a fato |
| DDL | [`sql/01_ddl_esquema_estrela.sql`](sql/01_ddl_esquema_estrela.sql) | Cria as tabelas com chaves primárias e estrangeiras |
| Load | [`etl/carregar_oracle.py`](etl/carregar_oracle.py) | Carga em lote via `oracledb` e SQLAlchemy (TCPS), com credenciais em variáveis de ambiente |
| Consultas | [`sql/02_consultas_negocio.sql`](sql/02_consultas_negocio.sql) | As duas perguntas de negócio |
| Gráficos | [`etl/graficos.py`](etl/graficos.py) | Refaz as consultas em pandas e gera os gráficos, sem precisar do banco |

## Resultados

### Como apresentados no CONIC

![Risco de burnout por faixa etária](docs/resultado_burnout_faixa_etaria.png)

A faixa de 26 a 35 anos teve o maior risco médio de burnout (53,8%), embora não seja a que mais faz doomscrolling. O público de 50 anos ou mais liderou no doomscrolling (2,0 h/dia), com risco menor (51,1%).

![Exaustão por perfil de uso](docs/resultado_exaustao_perfil.png)

O perfil centrado em entretenimento teve a maior exaustão emocional média (5,8), ligeiramente acima do perfil focado em trabalho (5,7). O perfil equilibrado teve a menor (5,4).

### Reprodução e revisão

Ao reconstruir o projeto, os números do artigo só se reproduzem com as **241 primeiras linhas** da base: `python etl/transformar.py ... --linhas 241` retorna exatamente os 11 valores acima. Testando todos os prefixos possíveis, nenhum outro tamanho de 50 a 200 mil linhas reproduz os 11 valores. A tabela fato consultada no Oracle tinha, portanto, 241 registros, e não os 5.000 planejados. A hipótese mais provável é a carga ter sido interrompida pela cota de espaço do FreeSQL (ORA-01536).

Com as 5.000 linhas (`--linhas 5000`, o padrão), as diferenças entre grupos praticamente desaparecem:

| Faixa etária | Risco de burnout médio | Doomscrolling médio |
|---|---|---|
| 36-50 | 48,5% | 1,84 h |
| 26-35 | 48,3% | 1,84 h |
| 18-25 | 48,2% | 1,84 h |
| 50+ | 48,0% | 1,83 h |

| Perfil de uso | Usuários | Exaustão emocional média |
|---|---|---|
| Balanced | 1.797 | 5,52 |
| Work-Centric | 1.703 | 5,50 |
| Entertainment-Centric | 1.500 | 5,47 |

Ou seja, os padrões do artigo eram variação de uma amostra pequena (cerca de 60 pessoas por grupo), não um efeito que se sustente com mais dados. A contribuição que se mantém é a de engenharia: a modelagem dimensional e o pipeline de ETL.

## Limitações

- A amostra são as **primeiras** N linhas, não uma amostra aleatória.
- Nulos nas métricas viram zero (`fillna(0)`): 91 valores nas 5.000 primeiras linhas, 2 nas 241. Isso puxa as médias para baixo. Para análise estatística, o melhor seria manter `NULL`, que o `AVG` do SQL já ignora.
- As diferenças entre grupos são descritivas, sem teste de significância.
- O CSV do Kaggle usa vírgula como separador e a coluna `User_id`. O ETL detecta o separador e passa os nomes para minúsculas, então aceita tanto o arquivo original quanto a versão salva no Excel usada no trabalho.

## Como executar

```bash
pip install -r requirements.txt
python etl/transformar.py data/digital_burnout_productivity_dataset.csv
python etl/graficos.py

# Carga no Oracle (opcional): rode o DDL antes, depois
export ORACLE_USER=... ORACLE_PASSWORD=... ORACLE_DSN=...
python etl/carregar_oracle.py
```

## Autores

Luiz Carlos Scalfi Theodoro e Diego Rafael de Oliveira. Orientação: Profa. Dra. Patricia Bellin Ribeiro.

Faculdade de Tecnologia de Bauru (FATEC).
