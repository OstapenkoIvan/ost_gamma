#!/usr/bin/env bash
# Разворачивает рабочую среду Ost/GAMMA из этого репозитория.
# Запуск из корня репозитория:  bash bootstrap.sh
# Итог: пути /home/claude/... и /tmp/..., на которые ссылаются тесты и research/KNOWLEDGE.md,
# указывают в репозиторий (исходники, знания) или на распакованные справочные данные (data/).
# Если в конце нет строки «СРЕДА ГОТОВА» — дальше не работать, сообщить Ивану.
set -euo pipefail
R="$(cd "$(dirname "$0")" && pwd)"
H=/home/claude

# 1. справочные данные: сборка Ивана, ваниль Anomaly, репозиторий GAMMA, AlifePlus/Tactics, исходники движка
cd "$R/data"
want=$(awk '$2=="ref-data.tgz"{print $1}' ref-data.sha256)
cat ref-data.tgz.part* > /tmp/ref-data.tgz
got=$(sha256sum /tmp/ref-data.tgz | cut -d' ' -f1)
if [ "$want" != "$got" ]; then echo "ОШИБКА: ref-data.tgz контрольная сумма не сошлась"; exit 3; fi
tar xzf /tmp/ref-data.tgz -C /
rm -f /tmp/ref-data.tgz

# 2. ссылки на репозиторий: правки делаются прямо в репозитории
mkdir -p "$H/audit"
for x in "$R"/research/*; do ln -sfn "$x" "$H/audit/$(basename "$x")"; done
for d in core probe flash perf prof patch35 patch36 hud slowmo fb pmfix; do ln -sfn "$R/src/$d" "$H/$d"; done
for d in check mcmsim scripts; do ln -sfn "$R/tools/$d" "$H/$d"; done
ln -sfn "$R/ivan_in" "$H/ivan_in"
for f in "$R"/tools/tmp/*; do ln -sfn "$f" "/tmp/$(basename "$f")"; done

# 3. LuaJIT для тестов
python3 -c "import lupa" 2>/dev/null || pip install --break-system-packages -q lupa

# 4. проверка
bad=0
for p in "$H/audit/KNOWLEDGE.md" "$H/audit/mods_ai/MODS_AI.md" /tmp/enabled.txt "$H/user_gamma/gamma/mods" \
         "$H/anomaly_src/gamedata/configs" /tmp/xm/src/xrGame "$H/probe/test/run.py" "$H/check/ost_check.py"; do
  [ -e "$p" ] || { echo "НЕТ: $p"; bad=1; }
done
r=$(cd "$H/probe" && python3 -I test/run.py 2>&1 | tail -1)
echo "тесты зонда: $r"
case "$r" in *"failed: 0"*) ;; *) bad=1;; esac
[ $bad -eq 0 ] && echo "СРЕДА ГОТОВА" || { echo "СРЕДА НЕ ГОТОВА"; exit 1; }
