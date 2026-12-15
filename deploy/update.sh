#!/usr/bin/env bash
# =============================================================================
# DAPE-MA Laravel — pull + migrate + cache (existing server)
#
# Usage (VPS):
#   sudo bash /var/www/dape-ma-laravel/deploy/update.sh
#
# Usage (shared / AlwaysData-style ~/www):
#   cd ~/www/dape-ma-laravel/deploy && bash update.sh
#   # or: APP_DIR=$HOME/www/dape-ma-laravel bash update.sh
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Prefer APP_DIR env; else the repo that contains this script; else classic VPS path.
if [[ -z "${APP_DIR:-}" ]]; then
  if [[ -f "${SCRIPT_DIR}/../artisan" ]]; then
    APP_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
  else
    APP_DIR="/var/www/dape-ma-laravel"
  fi
fi

GIT_BRANCH="${GIT_BRANCH:-main}"
WEB_USER="${WEB_USER:-www-data}"
SKIP_MIGRATE="${SKIP_MIGRATE:-0}"

if [[ ! -d "${APP_DIR}" ]] || [[ ! -f "${APP_DIR}/artisan" ]]; then
  echo "[error] Laravel app not found at APP_DIR=${APP_DIR}" >&2
  echo "Set APP_DIR to your app root, e.g.:" >&2
  echo "  APP_DIR=\$HOME/www/dape-ma-laravel bash update.sh" >&2
  exit 1
fi

cd "${APP_DIR}"
echo "[update] App: ${APP_DIR}"

echo "[update] Fetching ${GIT_BRANCH}..."
git fetch origin
git checkout "${GIT_BRANCH}"
git pull --ff-only origin "${GIT_BRANCH}"

echo "[update] Composer..."
composer install --no-dev --optimize-autoloader --no-interaction

if [[ "${SKIP_MIGRATE}" != "1" ]]; then
  echo "[update] Migrate..."
  php artisan migrate --force
  echo "[update] Blocked words..."
  php artisan db:seed --class=BlockedWordSeeder --force
  echo "[update] App options..."
  php artisan db:seed --class=AppOptionSeeder --force
  echo "[update] App translations..."
  php artisan db:seed --class=AppTranslationSeeder --force
  echo "[update] Relaxing music tracks..."
  php artisan db:seed --class=RelaxingMusicTrackSeeder --force
fi

php artisan storage:link || true
php artisan optimize:clear
php artisan config:cache
php artisan route:cache
php artisan view:cache

# Ownership / service reloads need root — skip cleanly on shared hosting.
if [[ "${EUID}" -eq 0 ]] || command -v sudo >/dev/null 2>&1 && sudo -n true 2>/dev/null; then
  SUDO=""
  [[ "${EUID}" -ne 0 ]] && SUDO="sudo"
  ${SUDO} chown -R "${WEB_USER}:${WEB_USER}" "${APP_DIR}" 2>/dev/null || true
  ${SUDO} find "${APP_DIR}/storage" "${APP_DIR}/bootstrap/cache" -type d -exec chmod 775 {} \; 2>/dev/null || true

  if ${SUDO} systemctl list-units --type=service --all 2>/dev/null | grep -q 'php8.3-fpm'; then
    ${SUDO} systemctl reload php8.3-fpm
  elif ${SUDO} systemctl list-units --type=service --all 2>/dev/null | grep -q 'php8.2-fpm'; then
    ${SUDO} systemctl reload php8.2-fpm
  fi

  ${SUDO} supervisorctl restart dape-ma-queue:* 2>/dev/null || true
else
  echo "[update] No root/sudo — skipped chown / php-fpm reload / supervisor (shared hosting OK)"
  chmod -R ug+rwx "${APP_DIR}/storage" "${APP_DIR}/bootstrap/cache" 2>/dev/null || true
fi

echo "[update] Done. App: ${APP_DIR}"
