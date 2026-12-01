#!/usr/bin/env bash
# Equivalente ao rodar_etapa6.bat para macOS/Linux: calibração, bateria do SA e tabela.
# Pode ser interrompido e rodado de novo: execuções já prontas são puladas.
set -euo pipefail
cd "$(dirname "$0")"
PYTHON=${PYTHON:-python3}
$PYTHON -m pip install --quiet -r requirements.txt
$PYTHON src/baixar_calibracao.py
if [ ! -f results/calibration/best_params.json ]; then
  $PYTHON src/calibrate_sa.py -j 3 --time-limit 45 --seeds 1-2
fi
$PYTHON src/run_sa.py -j 3 --params results/calibration/best_params.json
$PYTHON src/make_table_sa.py
echo "PRONTO. Resultados em results/tabela_comparacao.md e results/figs/"
