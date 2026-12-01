# Simulated Annealing: o que foi implementado e por quê

Este documento descreve a metaheurística **exatamente como foi usada** para gerar
`results/sa/` e lista as diferenças em relação à proposta da Etapa 4
(`docs/entregas/Proposta.md`). O artigo deve seguir esta descrição.

Código: `src/sa.py` (algoritmo), `src/run_sa.py` (bateria), `src/calibrate_sa.py`
(calibração), `src/baixar_calibracao.py` (instâncias de calibração) e
`src/make_table_sa.py` (tabela comparativa, Wilcoxon e figuras).

## 1. Algoritmo final

1. **Solução inicial:** Clarke & Wright paralelo. Na frota fixa (conjuntos E e A),
   as rotas excedentes são dissolvidas e os clientes reinseridos (`fix_fleet`).
2. **Vizinhanças** (probabilidade igual): relocate, swap, 2-opt/2-opt* e or-opt
   (bloco de 2–3 clientes, com inversão opcional). Na frota livre, também "abrir
   rota nova" (prob. 0,02). O segundo cliente vem da lista granular (k = 20).
3. **Avaliação:** F(s) = distância + λ·excesso de carga. λ começa na distância média
   aos vizinhos granulares e é multiplicado/dividido por 1,05 a cada max(100, n)
   iterações, buscando 50% de soluções viáveis. A melhor solução guardada é sempre viável.
4. **Aceitação de Metropolis:** aceita se ΔF ≤ 0, senão com probabilidade e^(−ΔF/T).
5. **Temperatura:** T0 = −(piora média de distância em 1000 movimentos)/ln p0;
   resfriamento geométrico em função do tempo, T(τ) = T_s·(T_f/T_s)^τ, com T_f = tf·T0.
6. **Estrutura do tempo (configuração calibrada, n_cycles = 1):**
   - ciclo principal em 98% do tempo restante após a construção;
   - **polimento**: descida estrita com λ alto, que repara a capacidade (≤ 5% do ciclo);
   - **fase residual**: reinício a partir da melhor solução com T = 0,1·T0 até t_max.

   Por isso todos os resultados registram `cycles = 2`. A fase final (polimento +
   residual) melhorou a solução em 0 a 9 das 10 execuções por instância, com ganho
   médio de 0,02% a 0,84% (maior efeito em X-n200 e X-n1001).
7. **Parada:** t_max = min(3600, max(60, n)) s, contado a partir do início de `solve()`.

## 2. Proposta (Etapa 4) × implementação

| Item | Proposta | Implementado | Motivo |
|---|---|---|---|
| Solver do exato | AMPL + HiGHS (Doc da Etapa 4) | AMPL + Gurobi 13.0.3 | licença acadêmica do AMPL liberou o Gurobi; o HiGHS não achava solução viável em várias instâncias (ver `docs/historico_metodo_exato.md`) |
| Resfriamento | geométrico por patamares, α ∈ {0,95; 0,98; 0,99}, L = βn | geométrico em função do tempo | por patamares, T ia de T0 a ~0 em menos de 1 s e o SA virava descida gulosa |
| Reaquecimento | após R patamares sem melhora, T ← 0,5·T0 | ciclos de tempo; a calibração escolheu 1 ciclo + fase residual a 0,1·T0 | mesmo papel (sair de ótimos locais), controlado pelo tempo |
| T0 | piora média de F | piora média só da distância | a penalidade inflava T0 nas instâncias apertadas |
| Vizinhanças | relocate, swap, 2-opt, 2-opt* | + or-opt e rota nova (frota livre) | ganho claro nos testes em A e X |
| λ | ×/÷ 1,2 a cada 100 iterações | ×/÷ 1,05 a cada max(100, n) | o ajuste brusco agitava a busca mesmo com T baixo |
| Fim de ciclo | — | reparo + polimento | nas X grandes (carga média ≈ 98,6% de Q) o ciclo terminava inviável |
| Parada | t_max ou 10 reaquecimentos sem melhora | só t_max | — |
| Calibração | p0 ∈ {0,3; 0,5}, α, β, R; 3 execuções | p0 ∈ {0,02; 0,05; 0,2}, tf ∈ {0,01; 0,001}, ciclos ∈ {1, 5, 10}, ρ ∈ {0,1; 0,5}; 2 execuções de 45 s | parâmetros do novo resfriamento |
| Máquina | a mesma do exato | exato: Apple M2 (8 GB), 4 em paralelo; SA: AMD Ryzen 3 PRO 4450U, 3 em paralelo | o SA rodou no computador da Julia |

## 3. Calibração

36 configurações × 3 instâncias (A-n33-k5, A-n54-k7, X-n125-k30, fora do conjunto de
teste) × 2 sementes × 45 s = 216 execuções (`results/calibration/`). Escolhida a
menor média de desvio em relação ao BKS:

`p0 = 0,02; tf = 0,001; n_cycles = 1; reheat_factor = 0,1` (média 0,339%).

Limitações, para declarar no artigo:
- a segunda colocada é praticamente empatada (0,345%) e o ranking é decidido pela
  X-n125-k30, porque as duas instâncias A deram 0%;
- p0 = 0,02 e tf = 0,001 estão no limite inferior da grade;
- no efeito médio de cada fator, 10 ciclos (0,50%) superam 1 ciclo (0,57%).

## 4. Protocolo e resultados

15 instâncias × 10 sementes (1 a 10) = 150 execuções, 3 em paralelo, AMD Ryzen 3 PRO
4450U (Windows). Todas as soluções foram validadas (`check_routes`) e têm custo
recalculado. Tabela completa em `results/tabela_comparacao.md`; entrega da Etapa 6
em `entregas/`.

Wilcoxon pareado (desvio do exato × desvio médio do SA; 14 instâncias, 4 empates
descartados, n = 10): W = 1, p exato bilateral = 0,0039 (unilateral 0,0020).

## 5. Cuidados de interpretação

- **Tempo:** o tempo até a melhor solução do SA (t*) acompanha o resfriamento, que é
  proporcional a t_max ∝ n; não é uma medida de velocidade. Compare orçamentos
  (SA ≤ max(60, n) s × exato 3600 s) e a qualidade dentro de cada orçamento.
- **Hardware:** o M2 é mais rápido por núcleo e o exato teve mais tempo; as duas
  diferenças favorecem o exato, então a vantagem de qualidade do SA é conservadora.
- **Reprodutibilidade:** como o resfriamento depende do relógio, a mesma semente não
  garante o mesmo resultado (teste: A-n45-k6, semente 1, 20 s → 963 e 958).
- **X-n1001-k43:** o exato terminou sem limitante (LB = 0) e com uma solução de 999
  rotas; trate como "sem solução útil", não como um resultado comparável.
