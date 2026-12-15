#!/usr/bin/env python3
"""Build DAPE-MA System Administrator UAT test scripts (Excel).

Covers SSH access, deploy/update, health, queue, mail, backups, APK,
security gates, and production go-live checks — for IT / sysadmin staff
(not content editors).
"""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

NAVY = "123A60"
BLUE = "055498"
GOLD = "FBD116"
WHITE = "FFFFFF"
GRAY = "BFBFBF"
ZEBRA = "F3F6FA"

HERE = Path(__file__).resolve().parent
OUT = HERE / "DAPE-MA-SYSADMIN-UAT-TEST-SCRIPTS.xlsx"

LIVE_BASE = "https://dapemade.ddb.gov.ph"
APP_HOST = "116.50.254.37"
APP_PATH = "/var/www/dape-ma-laravel"
SSH_DOCS = "docs/ssh-setup/README.md"


def live(path: str = "/") -> str:
    clean = "/" + str(path).lstrip("/")
    return f"{LIVE_BASE.rstrip('/')}{clean}"


HEADERS = [
    "Script ID",
    "Module",
    "Ref",
    "Scenario",
    "Preconditions",
    "Test Steps",
    "Test Data",
    "Expected Result",
    "Actual Result",
    "Status",
    "Severity (if Fail)",
    "Tester",
    "Date",
    "Remarks",
]
COL_WIDTHS = [12, 22, 14, 36, 32, 52, 28, 46, 30, 12, 16, 14, 12, 26]

title_font = Font(name="Arial", size=14, bold=True, color=NAVY)
label_font = Font(name="Arial", size=11, bold=True, color=NAVY)
body_font = Font(name="Arial", size=11, color="0A0A0A")
header_font = Font(name="Arial", size=10, bold=True, color=WHITE)
navy_fill = PatternFill("solid", fgColor=NAVY)
gold_fill = PatternFill("solid", fgColor=GOLD)
blue_fill = PatternFill("solid", fgColor=BLUE)
zebra_fill = PatternFill("solid", fgColor=ZEBRA)
thin = Border(
    left=Side(style="thin", color=GRAY),
    right=Side(style="thin", color=GRAY),
    top=Side(style="thin", color=GRAY),
    bottom=Side(style="thin", color=GRAY),
)
wrap_top = Alignment(wrap_text=True, vertical="top")


def r(id_, module, ref, scenario, pre, steps, data, expected):
    return (id_, module, ref, scenario, pre, steps, data, expected)


def style_info_sheet(ws):
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 110
    ws.row_dimensions[1].height = 22


def write_kv(ws, row, key, value):
    c1 = ws.cell(row, 1, key)
    c1.font = label_font
    c1.alignment = wrap_top
    c2 = ws.cell(row, 2, value)
    c2.font = body_font
    c2.alignment = wrap_top
    ws.row_dimensions[row].height = 48 if "\n" in str(value) else 20


def add_script_sheet(wb, title, scripts, tab_color=NAVY):
    ws = wb.create_sheet(title)
    ws.sheet_properties.tabColor = tab_color
    ws.freeze_panes = "E2"
    ws.sheet_view.zoomScale = 100

    for i, h in enumerate(HEADERS, 1):
        cell = ws.cell(1, i, h)
        cell.font = header_font
        cell.fill = navy_fill
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = thin
        ws.column_dimensions[get_column_letter(i)].width = COL_WIDTHS[i - 1]
    ws.row_dimensions[1].height = 30

    for idx, script in enumerate(scripts, 2):
        for col, value in enumerate(script, 1):
            cell = ws.cell(idx, col, value)
            cell.font = body_font
            cell.alignment = wrap_top
            cell.border = thin
            if idx % 2 == 0:
                cell.fill = zebra_fill
        ws.row_dimensions[idx].height = 96

    last = max(len(scripts) + 1, 2)
    ws.auto_filter.ref = f"A1:N{last}"

    status_dv = DataValidation(
        type="list",
        formula1='"Pass,Fail,Blocked,Not Tested"',
        allow_blank=True,
        showDropDown=False,
        showErrorMessage=True,
        errorTitle="Status",
        error="Choose Pass, Fail, Blocked, or Not Tested.",
    )
    status_dv.add(f"J2:J{last}")
    sev_dv = DataValidation(
        type="list",
        formula1='"Critical,High,Medium,Low,N/A"',
        allow_blank=True,
        showDropDown=False,
        showErrorMessage=True,
        errorTitle="Severity",
        error="Choose Critical, High, Medium, Low, or N/A.",
    )
    sev_dv.add(f"K2:K{last}")
    ws.add_data_validation(status_dv)
    ws.add_data_validation(sev_dv)

    green = PatternFill("solid", fgColor="C6EFCE")
    red = PatternFill("solid", fgColor="FFC7CE")
    yellow = PatternFill("solid", fgColor="FFEB9C")
    gray = PatternFill("solid", fgColor="D9D9D9")
    ws.conditional_formatting.add(f"J2:J{last}", FormulaRule(formula=['J2="Pass"'], fill=green))
    ws.conditional_formatting.add(f"J2:J{last}", FormulaRule(formula=['J2="Fail"'], fill=red))
    ws.conditional_formatting.add(f"J2:J{last}", FormulaRule(formula=['J2="Blocked"'], fill=yellow))
    ws.conditional_formatting.add(f"J2:J{last}", FormulaRule(formula=['J2="Not Tested"'], fill=gray))
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.oddHeader.left.text = "DAPE-MA System Admin UAT"
    ws.oddFooter.center.text = "&P / &N"
    return last


# ---------------------------------------------------------------------------
# Scripts
# ---------------------------------------------------------------------------

SSH = [
    r("SYS-SSH-001", "SSH", "OPS-SSH", "Key-based login from admin Mac",
      f"Ed25519 key prepared per {SSH_DOCS}; account dapemade on {APP_HOST}",
      "1. From Mac: ssh -i ~/.ssh/dape_ma_prod dapemade@" + APP_HOST + "\n"
      "2. Or: ssh dape-ma-prod (if ~/.ssh/config Host alias exists)\n"
      "3. Run: whoami; hostname; ls " + APP_PATH + "/artisan",
      "Private key on Mac only",
      "Login succeeds without password prompt (or only key passphrase). whoami=dapemade. artisan file exists."),
    r("SYS-SSH-002", "SSH", "OPS-SSH", "SSH config Host alias works",
      "~/.ssh/config has Host dape-ma-prod with IdentityFile",
      "1. ssh dape-ma-prod\n2. Confirm shell opens\n3. exit",
      "N/A",
      "Alias connects using the correct key. No password prompt for server password."),
    r("SYS-SSH-003", "SSH", "OPS-SSH", "Password authentication disabled (after keys work)",
      "Key login already verified; second terminal available",
      "1. Keep one key session open\n2. Attempt password-only login from another client without the key\n"
      "3. Confirm rejection\n4. Confirm key session still works",
      "PasswordAuthentication no",
      "Password-only login fails. Key login still works. Root login remains disabled."),
    r("SYS-SSH-004", "SSH", "OPS-SSH", "Server GitHub deploy key authenticates",
      f"Read-only deploy key added on landogz/dape-ma-laravel; see {SSH_DOCS} §3",
      "1. SSH to server\n2. ssh -T git@github.com\n3. cd " + APP_PATH + " && sudo git remote -v",
      "Deploy key title dape-ma-prod",
      "GitHub auth greeting appears. origin uses git@github.com:landogz/dape-ma-laravel.git (or documented HTTPS if DNS allows)."),
    r("SYS-SSH-005", "SSH", "OPS-SSH", "SCP APK to server and install into /download",
      "Release APK on Mac; key SSH works",
      "1. scp dape-ma.apk dapemade@" + APP_HOST + ":/tmp/dape-ma.apk\n"
      "2. ssh -t … 'sudo cp /tmp/dape-ma.apk " + APP_PATH + "/public/download/dape-ma.apk'\n"
      "3. sudo chown www-data:www-data …/dape-ma.apk\n"
      "4. curl -I " + live("/download/dape-ma.apk"),
      "Current release APK",
      "HTTP 200 for APK. File owned by www-data. Size matches local build."),
]

DEPLOY = [
    r("SYS-DEP-001", "Deploy", "OPS-UPD", "Run deploy/update.sh successfully",
      "SSH + sudo; GitHub fetch works OR bundle fallback approved",
      "1. ssh to host\n2. sudo bash " + APP_PATH + "/deploy/update.sh\n"
      "3. Watch for Composer, migrate, seed, cache, PHP-FPM reload",
      "Branch main",
      "Script exits 0. Prints Done. No migrate/seed fatal errors. App still serves " + live("/admin") + "."),
    r("SYS-DEP-002", "Deploy", "OPS-UPD", "Bundle fallback when GitHub DNS fails",
      "Server cannot resolve github.com; change ticket approved",
      "1. On Mac: git bundle create … HEAD~N..HEAD\n"
      "2. scp bundle (+ APK/version.json if needed)\n"
      "3. On server: git fetch bundle; git reset --hard; artisan migrate/cache\n"
      "4. Confirm git log -1 matches Mac HEAD",
      "See " + SSH_DOCS + " §5",
      "Server HEAD matches intended commit. Site loads. APK/manifest updated if copied."),
    r("SYS-DEP-003", "Deploy", "OPS-UPD", "safe.directory set for www ownership",
      "git status may warn about dubious ownership",
      "1. sudo git config --global --add safe.directory " + APP_PATH + "\n"
      "2. cd " + APP_PATH + " && sudo git status",
      "N/A",
      "git status runs without dubious ownership fatal."),
    r("SYS-DEP-004", "Deploy", "OPS-UPD", "Frontend assets present after pull",
      "Repo ships public/build/",
      "1. ls " + APP_PATH + "/public/build/manifest.json\n"
      "2. ls " + APP_PATH + "/public/build/assets/ | head\n"
      "3. Open " + live("/admin") + " and confirm CSS loads",
      "N/A",
      "manifest.json exists. Admin UI styles load (no unstyled page)."),
]

HEALTH = [
    r("SYS-HLTH-001", "Health", "OPS-HLTH", "API health endpoints",
      "Public HTTPS works",
      "1. curl -sS " + live("/up") + "\n"
      "2. curl -sS " + live("/api/v1/health") + "\n"
      "3. Confirm no APP_KEY / env secrets in body",
      "N/A",
      "/up OK. /api/v1/health returns JSON status without secrets."),
    r("SYS-HLTH-002", "Health", "OPS-HLTH", "Queue worker running",
      "Supervisor installed by deploy script",
      "1. sudo supervisorctl status\n"
      "2. Confirm dape-ma-queue (or documented worker) is RUNNING\n"
      "3. If stopped: sudo supervisorctl restart dape-ma-queue:*",
      "N/A",
      "Worker RUNNING. Failed jobs do not grow uncontrolled after a test notification."),
    r("SYS-HLTH-003", "Health", "OPS-HLTH", "Scheduler cron present",
      "www-data or deploy user crontab",
      "1. sudo crontab -u www-data -l | grep schedule:run\n"
      "2. Confirm * * * * * php … artisan schedule:run",
      "N/A",
      "schedule:run cron line exists. Optional: php artisan schedule:list shows psgc:refresh / publish jobs."),
    r("SYS-HLTH-004", "Health", "OPS-HLTH", "PHP-FPM and Nginx healthy",
      "sudo access",
      "1. systemctl is-active nginx\n"
      "2. systemctl is-active php8.3-fpm (or php8.2-fpm)\n"
      "3. sudo nginx -t",
      "N/A",
      "Both services active. nginx -t reports syntax ok."),
    r("SYS-HLTH-005", "Health", "OPS-HLTH", "Laravel log readable; no spam of 500s",
      "Recent traffic",
      "1. sudo tail -n 100 " + APP_PATH + "/storage/logs/laravel.log\n"
      "2. Note any ERROR/CRITICAL in last hour\n"
      "3. File ticket for unexplained fatals",
      "N/A",
      "Log readable. No unexplained repeating 500s after a clean deploy."),
]

SECURITY = [
    r("SYS-SEC-001", "Security", "OPS-SEC", "Production env flags",
      "Read-only view of .env (do not paste secrets into Excel)",
      "1. Confirm APP_ENV=production\n2. APP_DEBUG=false\n3. DAPE_SHOW_DEMO_LOGIN=false or unset\n"
      "4. APP_URL uses https://dapemade.ddb.gov.ph",
      "Mark Pass/Fail only — never paste passwords",
      "Flags match production policy. Debug false. Demo login off."),
    r("SYS-SEC-002", "Security", "OPS-SEC", "Web installer blocked or removed",
      "Production host",
      "1. Open " + live("/install/") + "\n"
      "2. Confirm 404 / redirect / blocked — not a live installer",
      "N/A",
      "Installer UI is not usable on production."),
    r("SYS-SEC-003", "Security", "OPS-SEC", "TLS on 443",
      "Browser or openssl",
      "1. Open " + LIVE_BASE + "\n"
      "2. Confirm padlock / valid cert for *.ddb.gov.ph or host CN\n"
      "3. Optional: openssl s_client -connect dapemade.ddb.gov.ph:443 </dev/null 2>/dev/null | head",
      "N/A",
      "HTTPS works. No certificate warnings for staff browsers."),
    r("SYS-SEC-004", "Security", "OPS-SEC", "Admin role gates still enforced",
      "Accounts: Editor + Super Admin",
      "1. Sign in as Editor — Users / Audit Trail hidden or blocked\n"
      "2. Sign in as Super Admin — Users and Audit Trail open\n"
      "3. Deep-link Editor to " + live("/admin/users") + " → redirected/toast",
      "Test Editor account",
      "Role sections match AdminRoleSections. Unauthorized deep links do not show data."),
]

MAIL_BACKUP = [
    r("SYS-MAIL-001", "Mail", "OPS-MAIL", "Login OTP email delivers",
      "Super Admin with real mailbox; production mail configured",
      "1. Sign out\n2. Sign in with Super Admin email\n3. Request / enter OTP\n4. Confirm branded DAPE-MA email arrives",
      "Staff test mailbox",
      "OTP arrives within a few minutes. From name is DAPE-MA. No Laravel default footer."),
    r("SYS-BKP-001", "Backup", "OPS-BKP", "Database backup job exists",
      "Documented backup path from Network/DBA",
      "1. Locate nightly backup script/cron or managed MySQL dump\n"
      "2. Confirm last successful backup timestamp\n"
      "3. Confirm APP_KEY backup procedure is documented for restore",
      "Do not store dumps in the Excel file",
      "Backup exists and is recent. Restore procedure known (sign-off in Remarks)."),
]

MOBILE = [
    r("SYS-MOB-001", "Mobile APK", "OPS-APK", "Public APK + version manifest match",
      "Latest Flutter ship completed",
      "1. curl -sS " + live("/download/dape-ma-version.json") + "\n"
      "2. curl -sSI " + live("/download/dape-ma.apk") + " | head\n"
      "3. Compare version/build to Flutter pubspec / GitHub Release tag",
      "Expected version from latest release notes",
      "JSON version/build match shipped app. APK HTTP 200. Tag like vX.Y.Z-bN exists on landogz/dape-ma-flutter."),
    r("SYS-MOB-002", "Mobile APK", "OPS-APK", "App-update API returns current build",
      "APK present",
      "1. curl -sS " + live("/api/v1/app-update") + "\n"
      "2. Confirm data.version / data.build / data.apk_url\n"
      "3. apk_url points at production /download/dape-ma.apk",
      "N/A",
      "status true. available true. version/build match manifest. apk_url is the gov download URL."),
    r("SYS-MOB-003", "Locations", "OPS-PSGC", "PSGC location tree responds quickly",
      "Authenticated mobile/API token; snapshot deployed",
      "1. GET /api/v1/locations/tree with Bearer token\n"
      "2. Time response (expect well under 2s after snapshot-first fix)\n"
      "3. Confirm 18 regions in data.tree",
      "Sanctum token",
      "HTTP 200. Tree has regions. Cold call does not hang ~20s on PSA DNS."),
]

ADMIN_SMOKE = [
    r("SYS-ADM-001", "Admin SPA", "OPS-ADM", "Super Admin dashboard loads",
      "Super Admin credentials (OTP if required)",
      "1. Open " + live("/admin") + "\n"
      "2. Complete login / OTP\n"
      "3. Confirm Dashboard / nav without console 401 loops",
      "Named Super Admin account",
      "Dashboard loads. Toasts work. No full-page crash."),
    r("SYS-ADM-002", "Admin SPA", "OPS-ADM", "Audit Trail records a sensitive write",
      "Super Admin",
      "1. Perform a harmless admin write (e.g. edit a Draft lookup label)\n"
      "2. Open Audit Trail\n"
      "3. Confirm the event appears without passwords/tokens in meta",
      "UAT draft record",
      "Audit entry present. No secrets in meta."),
]


def build():
    wb = Workbook()

    # Instructions
    ws = wb.active
    ws.title = "Instructions"
    ws.sheet_properties.tabColor = GOLD
    style_info_sheet(ws)
    ws.cell(1, 1, "DAPE-MA System Administrator UAT").font = title_font
    write_kv(ws, 3, "Audience", "IT / System Administrators (deploy, SSH, health, APK) — not content editors.")
    write_kv(ws, 4, "Live host", LIVE_BASE)
    write_kv(ws, 5, "App host / path", f"{APP_HOST}  →  {APP_PATH}")
    write_kv(ws, 6, "SSH guide", SSH_DOCS + " (in dape-ma-laravel repo)")
    write_kv(ws, 7, "Update command", f"sudo bash {APP_PATH}/deploy/update.sh")
    write_kv(
        ws,
        8,
        "Status values",
        "Pass / Fail / Blocked / Not Tested. Failures require Severity.",
    )
    write_kv(
        ws,
        9,
        "Safety",
        "Never paste production passwords, tokens, OTP codes, or private keys into this workbook.",
    )
    write_kv(
        ws,
        10,
        "Related packs",
        "Admin Control Panel UAT: docs/uat-admin-test-scripts/. Sysadmin training Word: docs/DAPE-MA-SYSADMIN-TRAINING.docx",
    )
    write_kv(ws, 11, "Rebuild", "python3 docs/uat-sysadmin-test-scripts/build_uat.py  (from dape-ma-laravel; needs openpyxl)")

    # Summary
    summary = wb.create_sheet("Summary", 1)
    summary.sheet_properties.tabColor = BLUE
    style_info_sheet(summary)
    summary.cell(1, 1, "Progress summary").font = title_font
    summary.cell(3, 1, "Sheet").font = header_font
    summary.cell(3, 1).fill = navy_fill
    summary.cell(3, 2, "Pass").font = header_font
    summary.cell(3, 2).fill = navy_fill
    summary.cell(3, 3, "Fail").font = header_font
    summary.cell(3, 3).fill = navy_fill
    summary.cell(3, 4, "Blocked").font = header_font
    summary.cell(3, 4).fill = navy_fill
    summary.cell(3, 5, "Not Tested / blank").font = header_font
    summary.cell(3, 5).fill = navy_fill
    for col in range(1, 6):
        summary.cell(3, col).border = thin
    sheets = [
        ("SSH Access", "SSH Access"),
        ("Deploy Update", "Deploy Update"),
        ("Health Ops", "Health Ops"),
        ("Security", "Security"),
        ("Mail Backup", "Mail Backup"),
        ("Mobile APK", "Mobile APK"),
        ("Admin Smoke", "Admin Smoke"),
    ]
    for i, (label, sheet_name) in enumerate(sheets, 4):
        summary.cell(i, 1, label).font = body_font
        summary.cell(i, 1).border = thin
        # COUNTIF against each sheet's Status column J
        for col, status in enumerate(["Pass", "Fail", "Blocked"], 2):
            cell = summary.cell(i, col, f"=COUNTIF('{sheet_name}'!J:J,\"{status}\")")
            cell.border = thin
            cell.font = body_font
        cell = summary.cell(
            i,
            5,
            f"=COUNTA('{sheet_name}'!A:A)-1-B{i}-C{i}-D{i}",
        )
        cell.border = thin
        cell.font = body_font
    summary.column_dimensions["A"].width = 22
    for col in "BCDE":
        summary.column_dimensions[col].width = 16

    add_script_sheet(wb, "SSH Access", SSH, NAVY)
    add_script_sheet(wb, "Deploy Update", DEPLOY, BLUE)
    add_script_sheet(wb, "Health Ops", HEALTH, "0F766E")
    add_script_sheet(wb, "Security", SECURITY, "CE2028")
    add_script_sheet(wb, "Mail Backup", MAIL_BACKUP, GOLD)
    add_script_sheet(wb, "Mobile APK", MOBILE, "7C3AED")
    add_script_sheet(wb, "Admin Smoke", ADMIN_SMOKE, "044080")

    # Sign-off
    so = wb.create_sheet("Sign-off")
    so.sheet_properties.tabColor = GRAY
    style_info_sheet(so)
    so.cell(1, 1, "Sign-off").font = title_font
    write_kv(so, 3, "UAT round / date", "")
    write_kv(so, 4, "Environment", f"Production / staging: {LIVE_BASE}")
    write_kv(so, 5, "Tester (System Administrator)", "")
    write_kv(so, 6, "Reviewer (Records / IT supervisor)", "")
    write_kv(so, 7, "Open Failures", "List Script IDs still Fail/Blocked:")
    write_kv(so, 8, "Go-live decision", "Approved / Conditional / Rejected —")
    write_kv(so, 9, "Notes", "")

    wb.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
