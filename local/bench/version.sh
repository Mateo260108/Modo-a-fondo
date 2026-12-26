#!/bin/bash
# Pasa las 10 tareas (encargo entero en inglés simple) a un modelo.  bash version.sh <archivo.gguf> <etiqueta|""> <semillas> [medium|high|on|off]
# on|off = modelos que solo razonan o no (Qwen 3.6): usan su propia plantilla y menos contexto, porque ocupan más memoria.
cd "$(dirname "$0")"; H=~/Herramientas; P="../.venv/Scripts/python.exe -X utf8"; E="${4:-medium}"; N="${2:-q4}-$E"
mkdir -p resultados/log; M=$(ls $H/modelos/*/$1) || exit 1; RAZ="\"reasoning_effort\":\"low\""; OPC="-c 128000 -np 4 --chat-template-file plantilla.jinja"
case $E in on|off) OPC="-c 64000 -np 3"; RAZ="\"chat_template_kwargs\":{\"enable_thinking\":$([ $E = on ] && echo true || echo false)}";; esac
$H/llama.cpp/b13368/llama-server.exe -m "$M" --host 127.0.0.1 --port 8080 -ngl 99 --jinja $OPC >resultados/log/servidor-$N.txt 2>&1 & SP=$!
trap 'kill $SP 2>/dev/null' EXIT
for i in $(seq 90); do curl -sf http://127.0.0.1:8080/health >/dev/null && break; sleep 1; done
echo "memoria: $(nvidia-smi --query-gpu=memory.used --format=csv,noheader)"
for k in 1 2 3; do curl -s http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' -d "{\"messages\":[{\"role\":\"user\",\"content\":\"Write a Python LRU cache class with tests.\"}],\"max_tokens\":900,\"seed\":$k,$RAZ}" | python -I -c "import json,sys;print(round(json.load(sys.stdin)['timings']['predicted_per_second'],1),'tok/s de una en una')"; done
B="$P banco.py simple --n $3 --effort $E --max-tokens $([ $E = high ] && echo 24000 || echo 14000) ${2:+--etiqueta $2} --tareas"; PIDS=""
i=0; for t in py1_cache,py3_ventas,sql2_top py2_planificador,py6_evaluador py4_sesiones,sql1_ingresos,sql4_fifo py5_zscore,sql3_rachas; do i=$((i+1)); $B $t > resultados/log/$N-$i.txt 2>&1 & PIDS="$PIDS $!"; done
wait $PIDS; cat resultados/log/$N-?.txt; date
