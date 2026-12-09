# DAPE-MA System Administrator UAT Test Scripts

Excel UAT pack for **IT / System Administrators** (SSH, deploy, health, security, APK) — not the content-editor Admin Control Panel pack.

| File | Path |
|------|------|
| Workbook | `DAPE-MA-SYSADMIN-UAT-TEST-SCRIPTS.xlsx` |
| Rebuild | `python3 docs/uat-sysadmin-test-scripts/build_uat.py` (from `dape-ma-laravel`, needs `openpyxl`) |
| SSH how-to | [`../ssh-setup/README.md`](../ssh-setup/README.md) |

## Sheets

| Sheet | Focus |
|-------|--------|
| Instructions | Host, paths, safety |
| Summary | Pass / Fail / Blocked counts (formulas) |
| SSH Access | Key login, harden password auth, deploy key, SCP APK |
| Deploy Update | `deploy/update.sh`, git bundle fallback, assets |
| Health Ops | `/up`, `/api/v1/health`, queue, cron, Nginx/PHP-FPM, logs |
| Security | `APP_DEBUG`, installer locked, TLS, role gates |
| Mail Backup | OTP mail, backup existence |
| Mobile APK | `/download/dape-ma.apk`, version JSON, `/api/v1/app-update`, PSGC tree |
| Admin Smoke | Super Admin dashboard + Audit Trail |
| Sign-off | Tester / reviewer / go-live |

Status dropdown: **Pass / Fail / Blocked / Not Tested**. Failures need a **Severity**.

**Never** paste production passwords, tokens, OTP codes, or private keys into the workbook.

## Related

- Content Admin UAT: [`../uat-admin-test-scripts/`](../uat-admin-test-scripts/)
- Sysadmin training Word pack: [`../DAPE-MA-SYSADMIN-TRAINING.docx`](../DAPE-MA-SYSADMIN-TRAINING.docx)
- Deploy automation: [`../../deploy/README.md`](../../deploy/README.md)

Live host used in scripts: `https://dapemade.ddb.gov.ph/`.
