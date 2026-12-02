# Histórico das rodadas do método exato

O mesmo modelo (`ampl/cvrp.mod`, fluxo de commodity única) foi resolvido em três
rodadas. **Todas as conclusões do projeto usam a rodada final (3).** As anteriores
ficam registradas porque aparecem em entregas parciais.

| Rodada | Quando | Solver / interface | Limite | Onde está | Uso |
|---|---|---|---|---|---|
| 1. Comparação de formulações | antes da Etapa 4 | HiGHS | 120 s, conjunto E | `results/formulation_comparison.txt` | justificar fluxo de commodity única × MTZ |
| 2. Preliminar (entregue na Etapa 5) | 16/11/2026 | HiGHS 1.16 via API `highspy` (sem AMPL: a licença demo limita a 2000 variáveis) | 60 s, 1 thread | `PO5.pdf` (Classroom); parcialmente em `results/highs_partial/` (rodada com 3600 s, interrompida) | — (substituída) |
| 3. **Final** | 17/11/2026 | **AMPL + Gurobi 13.0.3** (licença AMPL for Academics) | **3600 s**, 1 thread, 4 instâncias em paralelo, Apple M2 8 GB | `results/exact/`, `results/exact_results.csv` | todas as tabelas e conclusões |

Por que os números da Etapa 5 diferem dos da Etapa 6: na rodada 2 (60 s, HiGHS),
cinco instâncias ficaram sem solução viável e a X-n1001-k43 não coube na memória. Na
rodada final, com 3600 s e o Gurobi, todas as 14 instâncias têm solução viável, e 5
têm ótimo provado. A nota da própria Etapa 5 já avisava que os resultados finais
viriam no relatório final.

`results/highs_partial/`: rodada de 3600 s com o HiGHS (via `highspy`) em
X-n200-k36, X-n303-k21, X-n502-k39 e X-n1001-k43, feita antes da licença do Gurobi;
nas duas maiores não houve solução viável. Serve só como comparação entre solvers.

Classificação do resultado final por instância:
- **ótimo provado** (gap 0): E-n13-k4, E-n22-k4, E-n23-k3, E-n30-k3, A-n32-k5;
- **viável sem prova de otimalidade** (parou em 3600 s, com LB): as outras 8 de A e X;
- **sem solução útil**: X-n1001-k43 (LB = 0, solução de 999 rotas);
- **não resolvida pelo exato**: Leuven1 (modelo com ~9 milhões de variáveis).

O tempo reportado é o tempo de relógio do solver (`_solve_elapsed_time`), não o
tempo de CPU, como dizia a proposta.
