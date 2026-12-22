#!/bin/sh
input=$(cat)

model=$(echo "$input" | jq -r '.model.display_name // "Claude"')
used=$(echo "$input" | jq -r '.context_window.used_percentage // empty')
size=$(echo "$input" | jq -r '.context_window.context_window_size // empty')

if [ -n "$used" ] && [ -n "$size" ]; then
  pct=$(awk -v p="$used" 'BEGIN { printf "%.1f", p }')
  pct_int=$(awk -v p="$used" 'BEGIN { printf "%d", p }')
  tokens=$(awk -v p="$used" -v s="$size" 'BEGIN { printf "%d", (p * s / 100) }')

  # Token-count colour: amber at >100k tokens regardless of model size,
  # then escalate via % thresholds for very full contexts.
  if [ "$pct_int" -ge 90 ]; then
    color="91"   # bright red — critical
  elif [ "$pct_int" -ge 75 ]; then
    color="31"   # red
  elif [ "$tokens" -ge 100000 ]; then
    color="33"   # amber
  else
    color="32"   # green
  fi

  tok_label=$(awk -v t="$tokens" 'BEGIN { printf "%.1fk", t / 1000 }')

  printf "\033[1;%sm%s\033[0m \033[2m(%s%%)\033[0m  \033[2m%s\033[0m" "$color" "$tok_label" "$pct" "$model"
else
  printf "\033[2m%s\033[0m" "$model"
fi
