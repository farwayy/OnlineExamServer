#!/usr/bin/env bash
set -euo pipefail
OUT="${1:-tcp-snapshot-$(date +%Y%m%d-%H%M%S)}.txt"
{
 echo "DATE: $(date -Is)"; uname -a; echo '--- ss -s'; ss -s; echo '--- sockstat'; cat /proc/net/sockstat; echo '--- nstat'; nstat -az 2>/dev/null | head -100 || true; echo '--- sysctls'; sysctl net.core.somaxconn net.ipv4.tcp_max_syn_backlog net.ipv4.tcp_syncookies net.ipv4.tcp_fin_timeout net.ipv4.tcp_keepalive_time 2>/dev/null || true
} | tee "$OUT"
echo "Saved $OUT"
