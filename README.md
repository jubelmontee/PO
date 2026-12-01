# CVRP: método exato × Simulated Annealing

**Uma análise comparativa entre método exato e Simulated Annealing para o Problema de
Roteamento de Veículos Capacitados.** Projeto final da disciplina Introdução à Pesquisa
Operacional — UNIFESP, Instituto de Ciência e Tecnologia (2026/2).

**Autores:** Julia Souza Belmonte Lopes e Luiz Felipe de Jesus Silva.
Pelo histórico do repositório: o Luiz desenvolveu o modelo exato, a leitura das
instâncias e a rodada do AMPL/Gurobi (a partir do repositório original
[Luiz-fjs/PO](https://github.com/Luiz-fjs/PO)); a Julia desenvolveu a metaheurística,
a calibração, os experimentos e a análise comparativa.

## O problema

Uma frota homogênea de veículos com capacidade Q parte de um depósito e atende clientes
com demandas conhecidas. Cada cliente é visitado exatamente uma vez, toda rota começa e
termina no depósito e nenhuma rota excede Q. Objetivo: minimizar a distância total.
Nos conjuntos E e A a frota é fixa (K veículos); nos conjuntos X e na Leuven1 ela é livre.

## Métodos

- **Exato** — `ampl/cvrp.mod`: fluxo de veículos com dois índices + fluxo de commodity
  única (Gavish & Graves, 1978), que elimina subciclos e impõe a capacidade. Comparado
  com a MTZ em `ampl/cvrp_mtz.mod` (`results/formulation_comparison.txt`). Resolvido
  com AMPL + Gurobi 13.0.3, 3600 s por instância.
- **Simulated Annealing** — `src/sa.py`, Python puro. Descrição completa e diferenças
  em relação à proposta em [`ETAPA6_SA.md`](ETAPA6_SA.md).

## Instâncias

15 instâncias do [CVRPLIB](https://galgos.inf.puc-rio.br/cvrplib/), de 12 a 3000
clientes (`data/raw/`, com as soluções `.sol`), mais 3 de calibração (A-n33-k5,
A-n54-k7, X-n125-k30). Distância euclidiana arredondada (TSPLIB `EUC_2D`); a E-n13-k4
tem matriz explícita. O custo de cada BKS foi recalculado e confere com o publicado.

## Estrutura

| Pasta/arquivo | Conteúdo |
|---|---|
| `ampl/` | modelos AMPL (`cvrp.mod` principal, `cvrp_mtz.mod`) e `cvrp.run` |
| `src/cvrp_io.py`, `instances.py` | leitura das instâncias, validação de rotas, lista de instâncias |
| `src/make_dat.py`, `run_exact.py`, `make_table.py` | método exato: gera `.dat`, resolve, tabela |
| `src/sa.py`, `run_sa.py`, `calibrate_sa.py`, `baixar_calibracao.py`, `make_table_sa.py` | SA, bateria, calibração, comparação |
| `data/raw/`, `data/dat/` | instâncias CVRPLIB e arquivos de dados do AMPL |
| `results/exact/`, `results/sa/`, `results/calibration/` | resultados brutos (um JSON por execução, com as rotas) |
| `results/tabela_exato.md`, `tabela_comparacao.md`, `comparacao.csv`, `figs/` | tabelas e figuras |
| `artigo/` | artigo final (template SBPO 2025): `artigo.tex`, `referencias.bib`, figuras e PDF |
| `entregas/` | PDF da Etapa 6 e fonte LaTeX |
| `docs/` | histórico do método exato e textos das etapas anteriores |

## Como reproduzir

```bash
python -m pip install -r requirements.txt
```

**Simulated Annealing** (Windows: `rodar_etapa6.bat`; macOS/Linux: `./rodar_etapa6.sh`),
ou passo a passo:

```bash
python src/baixar_calibracao.py
python src/calibrate_sa.py -j 3 --time-limit 45 --seeds 1-2   # ~1 h
python src/run_sa.py -j 3 --params results/calibration/best_params.json   # ~5 h
python src/make_table_sa.py
python src/make_figs_artigo.py                              # figura de convergência do artigo
python src/sa.py A-n32-k5 --seed 1 --time-limit 30            # teste rápido
```

**Método exato** (requer AMPL; o Gurobi requer a licença gratuita AMPL for Academics):

```bash
python -m amplpy.modules install gurobi highs
python -m amplpy.modules activate <UUID-da-licença>   # não coloque o UUID no repositório
python src/make_dat.py
BACKEND=ampl SOLVER=gurobi TL=3600 ./run_all_exact.sh    # macOS/Linux
python src/run_exact.py --time-limit 3600 A-n32-k5        # Windows, uma instância
python src/make_table.py
```

Sem licença, use `SOLVER=highs` ou `--backend highspy` (mesmo modelo, via API do HiGHS).

## Resultados (resumo)

| | Exato (Gurobi, 3600 s, Apple M2) | SA (10 execuções, ≤ max(60, n) s, Ryzen 3) |
|---|---|---|
| 12–31 clientes | ótimo provado (0,3 a 1.090 s) | ótimo em 49 de 50 execuções |
| 44–79 clientes | parou no limite; 1,2% a 4,3% acima do ótimo | média 0,4% a 1,1% acima do ótimo |
| 100–502 clientes | parou no limite; 1,5% a 9,1% acima do BKS | média 0,4% a 1,9% acima do BKS |
| X-n1001-k43 | sem solução útil (999 rotas, sem limitante) | média 3,9% acima do BKS |
| Leuven1 (3000) | não resolvida | média 3,5% acima do BKS |

Tabela completa: [`results/tabela_comparacao.md`](results/tabela_comparacao.md).
Wilcoxon pareado (desvio do exato × desvio médio do SA): n = 10 após 4 empates,
W = 1, p exato bilateral = 0,0039.

## Limitações conhecidas

- Os métodos rodaram em máquinas diferentes: a comparação de tempo é indicativa.
- O resfriamento do SA depende do relógio: a mesma semente não garante o mesmo resultado.
- O tempo até a melhor solução do SA acompanha o resfriamento (∝ t_max), não mede velocidade.
- Detalhes em [`ETAPA6_SA.md`](ETAPA6_SA.md) e [`docs/historico_metodo_exato.md`](docs/historico_metodo_exato.md).

Partes do código e da documentação foram desenvolvidas com apoio de assistente de IA (Claude).
