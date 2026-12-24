#!/usr/bin/env bash
# به‌روزرسانی برنامه از گیت‌هاب بدون از دست رفتن داده‌ها (داده‌ها در /var/lib/forsatyab است).
set -euo pipefail
cd /opt/forsatyab
# اگر کسی با root دستور git زده باشد، فایل‌های .git مال root می‌شوند و pull با «insufficient permission» شکست می‌خورد
chown -R forsatyab:forsatyab /opt/forsatyab
# همیشه شاخهٔ پیش‌فرض گیت‌هاب نصب می‌شود (حتی اگر نامش عوض شده باشد) و تغییر دستی روی سرور مانع نمی‌شود
G="sudo -u forsatyab git"
# فقط شاخهٔ پیش‌فرض گرفته می‌شود (نه همهٔ شاخه‌ها) تا روی اینترنت کند هم زود تمام شود؛ در قطعی تا ۵ بار تکرار
BR=""
for i in 1 2 3 4 5; do
  BR=$($G ls-remote --symref origin HEAD | sed -n 's#^ref: refs/heads/\([^[:space:]]*\).*#\1#p') || BR=""
  if [ -n "$BR" ] && $G fetch -q --no-tags origin "+refs/heads/$BR:refs/remotes/origin/$BR"; then break; fi
  BR=""; echo "ارتباط با گیت‌هاب قطع شد؛ تلاش دوباره ($i از 5)…"; sleep 5
done
[ -n "$BR" ] || { echo "به گیت‌هاب وصل نشد؛ چیزی تغییر نکرد. کمی بعد دوباره اجرا کنید."; exit 1; }
$G checkout -q -B "$BR" "origin/$BR"
$G reset -q --hard "origin/$BR"
echo "شاخهٔ نصب‌شده: $BR"
# خود این فایل هم ممکن است همین الان عوض شده باشد: بقیهٔ کار با نسخهٔ تازه‌اش انجام می‌شود
if [ -z "${FM_REEXEC:-}" ]; then FM_REEXEC=1 exec bash /opt/forsatyab/deploy/update.sh; fi
# شبکه برای اینترنت پرخطا و VPN: BBR (سرعت پایدار با وجود گم‌شدن بسته) و کشف خودکار اندازهٔ بسته (MTU)
modprobe tcp_bbr 2>/dev/null || true
echo tcp_bbr > /etc/modules-load.d/forsatyab.conf
printf 'net.core.default_qdisc=fq\nnet.ipv4.tcp_congestion_control=bbr\nnet.ipv4.tcp_mtu_probing=1\nnet.ipv4.tcp_slow_start_after_idle=0\n' > /etc/sysctl.d/90-forsatyab.conf
sysctl -q -e -p /etc/sysctl.d/90-forsatyab.conf 2>/dev/null || true
echo "شبکه: $(sysctl -n net.ipv4.tcp_congestion_control 2>/dev/null || echo نامشخص)"
# یک‌بار: کتابخانهٔ Pillow برای تبدیل عکس آگهی‌ها به WebP (سبک‌تر)؛ اگر نصب نشد، سایت با همان عکس‌های اصلی کار می‌کند
if ! python3 -c "import PIL" >/dev/null 2>&1; then
  (DEBIAN_FRONTEND=noninteractive timeout 180 apt-get install -y -qq python3-pil >/dev/null 2>&1 && echo "Pillow نصب شد (تبدیل عکس به WebP فعال است).") || echo "Pillow نصب نشد؛ عکس‌ها بدون تبدیل نمایش داده می‌شوند."
fi
# پایداری: سقف فایل‌های باز بالاتر و راه‌اندازی دوبارهٔ سریع‌تر سرویس در صورت توقف
mkdir -p /etc/systemd/system/forsatyab.service.d
printf '[Service]\nLimitNOFILE=65536\nRestartSec=2\nTasksMax=4096\n' > /etc/systemd/system/forsatyab.service.d/stability.conf
systemctl daemon-reload
systemctl restart forsatyab
# پیکربندی تازهٔ Caddy (تغییر مسیر www، فشرده‌سازی، تحمل راه‌اندازی دوباره)؛ اگر نامعتبر بود، نسخهٔ قبلی برمی‌گردد
if [ -f /etc/caddy/Caddyfile ] && { grep -q ', www\.' /etc/caddy/Caddyfile || ! grep -q 'fm-caddy-v3' /etc/caddy/Caddyfile; }; then
  DOMAIN=$(grep -v '^#' /etc/caddy/Caddyfile | grep -m1 -oE '^(www\.)?[a-z0-9.-]+\.[a-z]{2,}' | sed 's/^www\.//' || true)
  if [ -n "$DOMAIN" ]; then
    cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.bak
    sed "s/__DOMAIN__/$DOMAIN/g" /opt/forsatyab/deploy/Caddyfile.template > /etc/caddy/Caddyfile
    if caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1; then
      systemctl reload caddy && echo "پیکربندی Caddy به‌روز شد (www ← $DOMAIN)."
    else
      cp /etc/caddy/Caddyfile.bak /etc/caddy/Caddyfile && echo "پیکربندی تازهٔ Caddy معتبر نبود؛ نسخهٔ قبلی ماند."
    fi
  fi
fi
systemctl --no-pager --lines=5 status forsatyab
echo
echo "نسخهٔ نصب‌شده (باید با پایین سایت یکی باشد):"
sudo -u forsatyab git log -1 --format='  v %h  —  %cd  —  %s' --date=format:'%Y-%m-%d %H:%M'
LIVE=""
for i in 1 2 3 4 5 6 7 8 9 10; do
  LIVE=$(curl -s -m 10 http://127.0.0.1:8000/api/config | python3 -c 'import json,sys; print(json.load(sys.stdin)["version"].split("|")[0])' 2>/dev/null) && [ -n "$LIVE" ] && break
  sleep 3
done
echo "نسخه‌ای که سایت همین الان می‌دهد: ${LIVE:-نامشخص}"
