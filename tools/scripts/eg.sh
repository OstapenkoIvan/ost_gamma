#!/bin/bash
# eg.sh <pattern> [glob]  — grep по всем ВКЛЮЧЁННЫМ модам (все файлы, не только победители), вывод: мод/путь:строка
pat="$1"; glob="${2:-*}"
while IFS= read -r m; do
  m="${m%$'\r'}"; d="/home/claude/user_gamma/gamma/mods/$m/gamedata"
  [ -d "$d" ] && grep -rn -i --include="$glob" -e "$pat" "$d" 2>/dev/null | sed "s#/home/claude/user_gamma/gamma/mods/##"
done < /tmp/enabled.txt
