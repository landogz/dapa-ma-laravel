# DAPE-MA — SSH setup (Mac ↔ production)

How to implement **SSH access** for DAPE-MA so a System Administrator can deploy, pull updates, and copy APKs without sharing passwords in chat.

| Item | Production (current) |
| --- | --- |
| Public site | `https://dapemade.ddb.gov.ph` |
| App host (example) | `116.50.254.37` |
| Linux user | `dapemade` (must have `sudo`) |
| App path | `/var/www/dape-ma-laravel` |
| Update script | `sudo bash /var/www/dape-ma-laravel/deploy/update.sh` |
| GitHub Laravel | `https://github.com/landogz/dapa-ma-laravel` |
| GitHub Flutter | `https://github.com/landogz/dape-ma-flutter` |

Related: [deploy/README.md](../../deploy/README.md), [INSTALL-FROM-SCRATCH.md](../../deploy/INSTALL-FROM-SCRATCH.md), [SERVER_REQUIREMENTS.md](../../SERVER_REQUIREMENTS.md) §5.

---

## 1. What you are setting up

Three separate SSH identities (do not mix them):

| Purpose | Key lives on | Used for |
| --- | --- | --- |
| **A. Admin → server** | Your Mac (`~/.ssh/`) | `ssh dapemade@HOST`, `scp`, deploy |
| **B. Server → GitHub (deploy key)** | App host (`/home/dapemade/.ssh/` or `/var/www/…`) | `git pull` inside `/var/www/dape-ma-laravel` |
| **C. Mac → GitHub** | Your Mac (HTTPS token or SSH) | `git push` from local repos |

This guide focuses on **A** and **B**.

---

## 2. Admin laptop → production host (key-based login)

### 2.1 Generate a key on the Mac (once)

```bash
ssh-keygen -t ed25519 -C "dape-ma-admin@$(whoami)" -f ~/.ssh/dape_ma_prod
```

Leave the passphrase empty only on a locked, work-managed Mac. Prefer a passphrase + `ssh-agent`.

### 2.2 Install the public key on the server

**Option A — if you still have password SSH once:**

```bash
ssh-copy-id -i ~/.ssh/dape_ma_prod.pub dapemade@116.50.254.37
```

**Option B — manual:**

```bash
# On Mac — show the public key
cat ~/.ssh/dape_ma_prod.pub
```

On the server (as `dapemade`):

```bash
mkdir -p ~/.ssh
chmod 700 ~/.ssh
echo 'PASTE_PUBLIC_KEY_LINE_HERE' >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

### 2.3 SSH config on the Mac (recommended)

Create/edit `~/.ssh/config`:

```sshconfig
Host dape-ma-prod
  HostName 116.50.254.37
  User dapemade
  IdentityFile ~/.ssh/dape_ma_prod
  IdentitiesOnly yes
  ServerAliveInterval 30
  ServerAliveCountMax 4
```

Then:

```bash
ssh dape-ma-prod
```

### 2.4 Harden server SSH (after keys work)

On the server (`sudo`):

```bash
sudo cp /etc/ssh/sshd_config /etc/ssh/sshd_config.bak.$(date +%Y%m%d)
```

Set (or confirm):

```text
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
ChallengeResponseAuthentication no
```

Reload:

```bash
sudo systemctl reload sshd || sudo systemctl reload ssh
```

Keep one active SSH session open until a **new** session logs in with the key.

### 2.5 Verify

```bash
ssh dape-ma-prod 'whoami && hostname && ls /var/www/dape-ma-laravel/artisan'
```

Expected: `dapemade`, hostname, and the `artisan` path.

---

## 3. Server → GitHub deploy key (for `git pull`)

Production often cannot use HTTPS to GitHub (DNS / firewall). Prefer a **read-only deploy key**.

### 3.1 Generate on the server

```bash
ssh dape-ma-prod
ssh-keygen -t ed25519 -C "dape-ma-deploy@$(hostname)" -f ~/.ssh/dape_ma_github_deploy -N ""
cat ~/.ssh/dape_ma_github_deploy.pub
```

### 3.2 Add to GitHub

1. Open https://github.com/landogz/dapa-ma-laravel/settings/keys  
2. **Add deploy key**  
3. Title: `dape-ma-prod`  
4. Paste the `.pub` line  
5. Leave **Allow write access** unchecked (pull-only)

### 3.3 SSH config on the server for GitHub

`~/.ssh/config` on the server:

```sshconfig
Host github.com
  HostName github.com
  User git
  IdentityFile ~/.ssh/dape_ma_github_deploy
  IdentitiesOnly yes
```

```bash
chmod 600 ~/.ssh/config ~/.ssh/dape_ma_github_deploy
ssh -T git@github.com
```

Expected: “Hi … You’ve successfully authenticated…” (exit may be 1 — that is normal).

### 3.4 Point the app repo at SSH

```bash
cd /var/www/dape-ma-laravel
sudo git remote -v
# If remote is https://…, switch:
sudo git remote set-url origin git@github.com:landogz/dapa-ma-laravel.git
sudo git fetch origin
```

### 3.5 Safe directory (if git complains about ownership)

```bash
sudo git config --global --add safe.directory /var/www/dape-ma-laravel
```

---

## 4. Day-to-day update (after SSH works)

From the Mac:

```bash
ssh dape-ma-prod
sudo bash /var/www/dape-ma-laravel/deploy/update.sh
```

Or one shot:

```bash
ssh -t dape-ma-prod 'sudo bash /var/www/dape-ma-laravel/deploy/update.sh'
```

`update.sh` pulls `main`, runs Composer, migrates, seeds catalogs, rebuilds caches, reloads PHP-FPM, restarts the queue worker.

---

## 5. Fallback when the server cannot reach GitHub

If `git fetch` / `git pull` fails with DNS or timeout (common on this host):

### 5.1 Bundle from your Mac

```bash
cd /Applications/XAMPP/xamppfiles/htdocs/DAPE-MA/dape-ma-laravel
git bundle create /tmp/dape-ma-laravel.bundle HEAD~20..HEAD
scp /tmp/dape-ma-laravel.bundle dape-ma-prod:/tmp/
scp public/download/dape-ma.apk public/download/dape-ma-version.json dape-ma-prod:/tmp/
```

### 5.2 Apply on the server

```bash
ssh -t dape-ma-prod 'sudo bash -lc "
set -e
cd /var/www/dape-ma-laravel
git fetch /tmp/dape-ma-laravel.bundle HEAD:refs/bundle/update
git reset --hard refs/bundle/update
cp -f /tmp/dape-ma.apk public/download/dape-ma.apk
cp -f /tmp/dape-ma-version.json public/download/dape-ma-version.json
chown www-data:www-data public/download/dape-ma.apk public/download/dape-ma-version.json
php artisan migrate --force
php artisan db:seed --class=AppTranslationSeeder --force
php artisan optimize:clear
php artisan config:cache
php artisan route:cache
systemctl reload php8.3-fpm
supervisorctl restart dape-ma-queue:* || true
"'
```

Prefer fixing DNS / outbound HTTPS to GitHub so normal `deploy/update.sh` works.

---

## 6. Copy files with SCP / rsync

```bash
# APK only
scp path/to/dape-ma.apk dape-ma-prod:/tmp/dape-ma.apk
ssh -t dape-ma-prod 'sudo cp /tmp/dape-ma.apk /var/www/dape-ma-laravel/public/download/dape-ma.apk && sudo chown www-data:www-data /var/www/dape-ma-laravel/public/download/dape-ma.apk'

# Logs (read)
ssh dape-ma-prod 'sudo tail -n 80 /var/www/dape-ma-laravel/storage/logs/laravel.log'
```

---

## 7. Security checklist

- [ ] Personal password SSH disabled after keys work  
- [ ] Root login disabled  
- [ ] Deploy key is **read-only** and used only on the app host  
- [ ] Private keys never committed to git or pasted into tickets  
- [ ] `sudo` limited to named admins  
- [ ] Production `.env` not world-readable (`chmod 640`, owner deploy/www-data as per host policy)  
- [ ] Firewall allows **22** only from trusted admin IPs when Network Admin permits  

---

## 8. Troubleshooting

| Symptom | Fix |
| --- | --- |
| `Permission denied (publickey)` | Wrong `IdentityFile`, key not in `authorized_keys`, or `IdentitiesOnly` missing |
| `Could not resolve host: github.com` on server | DNS / egress blocked — use §5 bundle fallback; ask Network Admin to allow GitHub |
| `fatal: detected dubious ownership` | `git config --global --add safe.directory /var/www/dape-ma-laravel` |
| `sudo` asks password every time | Normal; use `ssh -t` for TTY, or configure NOPASSWD only for `deploy/update.sh` if policy allows |
| Host key changed warning | Verify with Network Admin before accepting a new fingerprint |

---

## 9. Related UAT

Hands-on SSH / deploy cases: [../uat-sysadmin-test-scripts/](../uat-sysadmin-test-scripts/).
