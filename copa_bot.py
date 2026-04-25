# ============================================================================
# 🏆 BOT COPA DO MUNDO 2026 - VERSÃO FINAL
# ============================================================================
#
# Funcionalidades:
#   ✅ Busca jogos do dia ao iniciar
#   ✅ Calcula horário previsto de término
#   ✅ Ajusta intervalo de checagem dinamicamente
#   ✅ Envia notificação assim que jogo termina
#   ✅ Salva estado (não duplica notificações)
#   ✅ Dashboard no console com status dos jogos
#
# Como instalar:
#   pip install playwright requests
#   playwright install chromium
#
# Como rodar:
#   python copa_bot.py            ← Modo real (monitora a Copa)
#   python copa_bot.py teste      ← Modo de teste
#   python copa_bot.py jogos      ← Lista jogos do dia
#   python copa_bot.py agenda     ← Mostra agenda completa
#
# ============================================================================

from __future__ import annotations
import os
import re
import sys
import time
import json
import base64
import mimetypes
import datetime
import requests
from pathlib import Path
from playwright.sync_api import (
    sync_playwright,
    Playwright,
    BrowserContext,
    Page,
    expect,
)


# ============================================================================
# 🔧 CONFIGURAÇÕES (EDITE AQUI!)
# ============================================================================

OUT = "Gabryel claro"   # Nome EXATO do contato/grupo no WhatsApp

# Intervalos de checagem dinâmicos (em segundos)
INTERVAL_LIVE_MATCH = 60          # Tem jogo rolando → verifica a cada 1 min
INTERVAL_NEAR_MATCH = 300         # Jogo próximo (< 1h) → verifica a cada 5 min
INTERVAL_NO_MATCH_TODAY = 1800    # Sem jogo hoje → verifica a cada 30 min
INTERVAL_AFTER_END = 600          # Após jogos do dia → verifica a cada 10 min

# Tempo médio de duração de um jogo de futebol (com prorrogação)
MATCH_DURATION_MINUTES = 120

# Pastas
USER_PROFILE_PATH = os.path.expanduser('~')
USER_DATA_DIR = os.path.join(USER_PROFILE_PATH, ".perfil_copa_bot")
SCREENSHOT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
NOTIFIED_FILE = os.path.join(DATA_DIR, "notified.json")

WHATSAPP_URL = "https://web.whatsapp.com/"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/120.0.0.0 Safari/537.36")


# ============================================================================
# 🌍 SELEÇÕES MONITORADAS
# ============================================================================

TEAMS = {
    # AMÉRICAS
    "brasil":     {"enabled": True,  "name_pt": "Brasil",         "name_en": "Brazil",        "flag": "🇧🇷", "contact": OUT},
    "argentina":  {"enabled": True,  "name_pt": "Argentina",      "name_en": "Argentina",     "flag": "🇦🇷", "contact": OUT},
    "uruguai":    {"enabled": False, "name_pt": "Uruguai",        "name_en": "Uruguay",       "flag": "🇺🇾", "contact": OUT},
    "colombia":   {"enabled": False, "name_pt": "Colômbia",       "name_en": "Colombia",      "flag": "🇨🇴", "contact": OUT},
    "eua":        {"enabled": False, "name_pt": "Estados Unidos", "name_en": "United States", "flag": "🇺🇸", "contact": OUT},
    "mexico":     {"enabled": False, "name_pt": "México",         "name_en": "Mexico",        "flag": "🇲🇽", "contact": OUT},
    "canada":     {"enabled": False, "name_pt": "Canadá",         "name_en": "Canada",        "flag": "🇨🇦", "contact": OUT},
    "equador":    {"enabled": False, "name_pt": "Equador",        "name_en": "Ecuador",       "flag": "🇪🇨", "contact": OUT},
    "paraguai":   {"enabled": False, "name_pt": "Paraguai",       "name_en": "Paraguay",      "flag": "🇵🇾", "contact": OUT},

    # EUROPA
    "franca":     {"enabled": True,  "name_pt": "França",         "name_en": "France",        "flag": "🇫🇷", "contact": OUT},
    "alemanha":   {"enabled": False, "name_pt": "Alemanha",       "name_en": "Germany",       "flag": "🇩🇪", "contact": OUT},
    "espanha":    {"enabled": False, "name_pt": "Espanha",        "name_en": "Spain",         "flag": "🇪🇸", "contact": OUT},
    "portugal":   {"enabled": False, "name_pt": "Portugal",       "name_en": "Portugal",      "flag": "🇵🇹", "contact": OUT},
    "inglaterra": {"enabled": False, "name_pt": "Inglaterra",     "name_en": "England",       "flag": "🏴󠁧󠁢󠁥󠁮󠁧󠁿", "contact": OUT},
    "italia":     {"enabled": False, "name_pt": "Itália",         "name_en": "Italy",         "flag": "🇮🇹", "contact": OUT},
    "holanda":    {"enabled": False, "name_pt": "Holanda",        "name_en": "Netherlands",   "flag": "🇳🇱", "contact": OUT},
    "belgica":    {"enabled": False, "name_pt": "Bélgica",        "name_en": "Belgium",       "flag": "🇧🇪", "contact": OUT},
    "croacia":    {"enabled": False, "name_pt": "Croácia",        "name_en": "Croatia",       "flag": "🇭🇷", "contact": OUT},
    "suica":      {"enabled": False, "name_pt": "Suíça",          "name_en": "Switzerland",   "flag": "🇨🇭", "contact": OUT},

    # ÁFRICA
    "marrocos":   {"enabled": False, "name_pt": "Marrocos",       "name_en": "Morocco",       "flag": "🇲🇦", "contact": OUT},
    "senegal":    {"enabled": False, "name_pt": "Senegal",        "name_en": "Senegal",       "flag": "🇸🇳", "contact": OUT},
    "argelia":    {"enabled": False, "name_pt": "Argélia",        "name_en": "Algeria",       "flag": "🇩🇿", "contact": OUT},
    "egito":      {"enabled": False, "name_pt": "Egito",          "name_en": "Egypt",         "flag": "🇪🇬", "contact": OUT},
    "tunisia":    {"enabled": False, "name_pt": "Tunísia",        "name_en": "Tunisia",       "flag": "🇹🇳", "contact": OUT},
    "gana":       {"enabled": False, "name_pt": "Gana",           "name_en": "Ghana",         "flag": "🇬🇭", "contact": OUT},

    # ÁSIA
    "japao":      {"enabled": False, "name_pt": "Japão",          "name_en": "Japan",         "flag": "🇯🇵", "contact": OUT},
    "coreia":     {"enabled": False, "name_pt": "Coreia do Sul",  "name_en": "South Korea",   "flag": "🇰🇷", "contact": OUT},
    "ira":        {"enabled": False, "name_pt": "Irã",            "name_en": "Iran",          "flag": "🇮🇷", "contact": OUT},
    "australia":  {"enabled": False, "name_pt": "Austrália",      "name_en": "Australia",     "flag": "🇦🇺", "contact": OUT},
    "arabia":     {"enabled": False, "name_pt": "Arábia Saudita", "name_en": "Saudi Arabia",  "flag": "🇸🇦", "contact": OUT},
}


# ============================================================================
# 🏆 ESTRUTURA DA COPA DO MUNDO 2026
# ============================================================================

WORLD_CUP_2026 = {
    "first_match_date": "2026-06-11",
    "final_date": "2026-07-19",
    "groups": {
        "A": ["Mexico", "TBD", "TBD", "TBD"],
        "B": ["Canada", "TBD", "TBD", "TBD"],
        "C": ["United States", "TBD", "TBD", "TBD"],
        "D": ["TBD", "TBD", "TBD", "TBD"],
        "E": ["TBD", "TBD", "TBD", "TBD"],
        "F": ["TBD", "TBD", "TBD", "TBD"],
        "G": ["TBD", "TBD", "TBD", "TBD"],
        "H": ["TBD", "TBD", "TBD", "TBD"],
        "I": ["TBD", "TBD", "TBD", "TBD"],
        "J": ["TBD", "TBD", "TBD", "TBD"],
        "K": ["TBD", "TBD", "TBD", "TBD"],
        "L": ["TBD", "TBD", "TBD", "TBD"],
    },
    "knockout_stages": [
        "Round of 32", "Round of 16", "Quarterfinals",
        "Semifinals", "Third place", "Final",
    ],
}


def get_team_group(name_en):
    for group, teams in WORLD_CUP_2026["groups"].items():
        if name_en in teams:
            return group
    return None


def find_team_by_name(name_en):
    for k, v in TEAMS.items():
        if v["name_en"].lower() == name_en.lower():
            return k, v
    return None, None


# ============================================================================
# 🛠️ UTILS
# ============================================================================

def log(msg, report=None):
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
    prefix = f"[{timestamp}]"
    if report:
        prefix += f" [{report}]"
    print(f"{prefix} {msg}")


def banner(text, char="="):
    line = char * 70
    print(f"\n{line}")
    print(f"  {text}")
    print(f"{line}\n")


# ============================================================================
# 💾 PERSISTÊNCIA (jogos já notificados)
# ============================================================================

def load_notified():
    """Carrega lista de jogos já notificados do arquivo."""
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(NOTIFIED_FILE):
        return set()
    try:
        with open(NOTIFIED_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return set(data.get("matches", []))
    except Exception as e:
        log(f"⚠️ Erro carregando notified: {e}")
        return set()


def save_notified(notified_set):
    """Salva lista de jogos notificados em arquivo."""
    os.makedirs(DATA_DIR, exist_ok=True)
    try:
        with open(NOTIFIED_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "matches": list(notified_set),
                "last_update": datetime.datetime.now().isoformat(),
            }, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log(f"⚠️ Erro salvando notified: {e}")


# ============================================================================
# 🌐 CONTEXT
# ============================================================================

def create_context(p: Playwright, target_url: str, headless: bool = True, viewport=None) -> Page:
    launch_args = {
        "user_data_dir": USER_DATA_DIR,
        "headless": headless,
        "args": [
            "--start-maximized",
            "--remote-debugging-port=3730",
            "--disable-blink-features=AutomationControlled",
        ],
        "user_agent": UA,
        "permissions": ["clipboard-read", "clipboard-write", "notifications"],
    }
    if viewport:
        launch_args["viewport"] = viewport
        launch_args["no_viewport"] = False
    else:
        launch_args["no_viewport"] = True

    context = p.chromium.launch_persistent_context(**launch_args)
    page = context.pages[0] if context.pages else context.new_page()
    page.wait_for_timeout(500)
    page.goto(target_url, wait_until="domcontentloaded")
    if viewport:
        page.set_viewport_size(viewport)
    return page


# ============================================================================
# 📱 AUTENTICAÇÃO WHATSAPP
# ============================================================================

def whatsapp_auth_check(p: Playwright, page: Page) -> Page:
    try:
        expect(page.locator("#side")).to_be_visible(timeout=15000)
        log("✅ WhatsApp já autenticado")
    except Exception:
        try:
            expect(page.locator("#app progress")).to_be_visible(timeout=5000)
            log("⏳ WhatsApp carregando sessão...")
            expect(page.locator("#side")).to_be_visible(timeout=120000)
            log("✅ WhatsApp carregado")
        except Exception:
            log("⚠️ Escaneie o QR Code...")
            page.context.close()
            page = create_context(p, WHATSAPP_URL, headless=False, viewport=None)
            expect(page.locator("#side")).to_be_visible(timeout=300000)
            log("✅ QR Code escaneado!")

    try:
        progress = page.locator("#app progress")
        if progress.is_visible(timeout=2000):
            expect(progress).not_to_be_attached(timeout=120000)
    except Exception:
        pass

    page.wait_for_timeout(8000)

    try:
        page.locator("[contenteditable], input[type='text']").first.wait_for(state="attached", timeout=15000)
    except Exception:
        pass

    page.wait_for_timeout(3000)
    return page


def prior_whatsapp_auth(p: Playwright):
    context: BrowserContext = None
    try:
        log("📱 Verificando WhatsApp...")
        page = create_context(p, WHATSAPP_URL, headless=False, viewport=None)
        context = page.context
        page = whatsapp_auth_check(p, page)
        context = page.context
        log("✅ WhatsApp OK")
    finally:
        if context:
            context.close()


# ============================================================================
# 📤 ENVIO WHATSAPP
# ============================================================================

def send_whatsapp(p: Playwright, contact_name: str, image_path, message_text: str) -> bool:
    if not contact_name:
        return False

    if image_path and not os.path.exists(image_path):
        log(f"⚠️ Imagem não existe", "wpp")
        image_path = None

    context: BrowserContext = None
    try:
        page = create_context(p, WHATSAPP_URL, headless=True, viewport=None)
        context = page.context
        page = whatsapp_auth_check(p, page)
        context = page.context

        expect(page.locator("#side")).to_be_visible(timeout=30000)
        try:
            expect(page.locator("#app progress")).not_to_be_attached(timeout=60000)
        except Exception:
            pass

        search = None
        for selector in [
            "#side input[type='text']",
            "div[contenteditable='true'][data-tab='3']",
            "div[contenteditable='true'][data-tab='2']",
            "div[contenteditable='true'][data-tab='1']",
            "#side div[contenteditable='true']",
            "[data-testid='chat-list-search'] div[contenteditable='true']",
            "div[role='textbox'][data-tab='3']",
            "div[role='textbox'][data-tab='2']",
            "#side div[role='textbox']",
            "#side [role='searchbox']",
            "[aria-label*='Search'], [aria-label*='Pesquis'], [aria-label*='Buscar']",
        ]:
            try:
                candidate = page.locator(selector).first
                if candidate.is_visible(timeout=2000):
                    search = candidate
                    break
            except Exception:
                continue

        if not search:
            log("❌ Barra de pesquisa não encontrada", "wpp")
            return False

        contact_list = page.locator("#pane-side > [data-tab='4'] [aria-rowcount]").first
        contact_list_aria_label = contact_list.get_attribute("aria-label")
        search.click()
        page.wait_for_timeout(500)
        search.fill(contact_name)
        expect(contact_list).not_to_have_attribute("aria-label", contact_list_aria_label)
        contact_results = contact_list.locator("[role='gridcell'][tabindex]")
        expect(contact_results).not_to_have_count(0)
        page.wait_for_timeout(2000)
        contact_results.first.click()

        try:
            expect(page.locator("#main header").first).to_be_visible(timeout=8000)
        except Exception:
            try:
                result = page.locator(f"span[title*='{contact_name}']").first
                if result.is_visible(timeout=5000):
                    result.click()
                    page.wait_for_timeout(2000)
                else:
                    return False
            except Exception:
                return False

        log(f"📱 Enviando para: {contact_name}", "wpp")

        if image_path:
            target = "div[data-tab='10'][contenteditable]:not([contenteditable='false'])"
            try:
                expect(page.locator(target)).to_be_enabled(timeout=15000)
            except Exception:
                target = "#main footer div[role='textbox'][contenteditable='true']"
                expect(page.locator(target)).to_be_enabled(timeout=15000)

            with open(image_path, "rb") as f:
                content = f.read()
            file_type = mimetypes.guess_type(image_path)[0] or "image/png"

            page.evaluate(
                """
                async (args) => {
                    const [selector, fileType, base64] = args;
                    const blob = await (await fetch('data:' + fileType + ';base64,' + base64)).blob();
                    const dt = new DataTransfer();
                    dt.items.add(new File([blob], "image.png", { type: fileType }));
                    const el = document.querySelector(selector);
                    el.dispatchEvent(new ClipboardEvent('paste', { bubbles: true, cancelable: true, clipboardData: dt }));
                }
                """,
                [target, file_type, base64.b64encode(content).decode("utf-8")]
            )

            log("📎 Imagem anexada", "wpp")
            page.wait_for_timeout(3000)

            caption = None
            for sel in [
                "div[contenteditable='true'][data-tab='undefined']",
                "div[role='textbox'][contenteditable='true'][data-tab='undefined']",
                "div[aria-label='Digite uma legenda']",
                "div[aria-label='Type a caption']",
            ]:
                try:
                    loc = page.locator(sel).first
                    if loc.is_visible(timeout=4000):
                        caption = loc
                        break
                except Exception:
                    continue

            if not caption:
                caption = page.locator("#main footer div[role='textbox'][contenteditable='true']").first

            expect(caption).to_be_visible(timeout=15000)
            caption.click()
            page.wait_for_timeout(200)
            caption.fill(message_text)
            page.wait_for_timeout(800)

            send_button = page.locator(
                "[data-testid='send'], [aria-label='Enviar'], [aria-label='Send'], span[data-icon='send'], button[data-testid='compose-btn-send']"
            ).first

            if send_button.is_visible(timeout=4000):
                send_button.click()
            else:
                caption.press("Enter")
        else:
            target_box = None
            for ts in [
                "div[data-tab='10'][contenteditable]:not([contenteditable='false'])",
                "#main footer div[role='textbox'][contenteditable='true']",
                "#main footer div[contenteditable='true']",
            ]:
                try:
                    loc = page.locator(ts).first
                    if loc.is_visible(timeout=3000):
                        target_box = loc
                        break
                except Exception:
                    continue

            if not target_box:
                return False

            target_box.click()
            page.wait_for_timeout(300)
            target_box.fill(message_text)
            page.wait_for_timeout(500)
            target_box.press("Enter")

        page.wait_for_timeout(5000)
        try:
            expect(page.locator("[data-icon='msg-time']")).to_have_count(0, timeout=180000)
        except Exception:
            pass

        log(f"✅ Enviado para '{contact_name}'!", "wpp")
        page.wait_for_timeout(1500)
        return True

    except Exception as e:
        log(f"❌ Erro envio: {e}", "wpp")
        return False
    finally:
        if context:
            context.close()


# ============================================================================
# ⚽ BUSCA DE JOGOS (ESPN API)
# ============================================================================

def get_world_cup_matches():
    """Busca jogos da Copa do Mundo via ESPN API."""
    matches = []
    try:
        url = "https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world/scoreboard"
        r = requests.get(url, headers={"User-Agent": UA}, timeout=15)
        r.raise_for_status()
        data = r.json()

        for event in data.get("events", []):
            for comp in event.get("competitions", []):
                cs = comp.get("competitors", [])
                if len(cs) < 2:
                    continue

                home, away = cs[0], cs[1]
                venue = comp.get("venue", {})
                vname = venue.get("fullName", "Não informado")
                vcity = venue.get("address", {}).get("city", "")
                venue_full = f"{vname}, {vcity}" if vcity else vname

                yellow, red = 0, 0
                for d in comp.get("details", []):
                    t = d.get("type", {}).get("text", "").lower()
                    if "yellow" in t:
                        yellow += 1
                    elif "red" in t:
                        red += 1

                stage = ""
                if comp.get("notes"):
                    stage = comp["notes"][0].get("headline", "")

                status_obj = comp.get("status", {}).get("type", {})
                state = status_obj.get("state", "")  # pre, in, post

                matches.append({
                    "id": event.get("id", ""),
                    "team1_en": home.get("team", {}).get("displayName", ""),
                    "team2_en": away.get("team", {}).get("displayName", ""),
                    "team1_score": int(home.get("score", 0)),
                    "team2_score": int(away.get("score", 0)),
                    "status": status_obj.get("description", ""),
                    "state": state,  # pre, in, post
                    "completed": status_obj.get("completed", False),
                    "venue": venue_full,
                    "yellow": yellow,
                    "red": red,
                    "date": event.get("date", ""),
                    "stage": stage,
                })

    except Exception as e:
        log(f"❌ Erro ESPN: {e}", "espn")
    return matches


def parse_match_datetime(date_str):
    """Converte string de data ISO da ESPN para datetime local."""
    if not date_str:
        return None
    try:
        dt = datetime.datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        # Converte para horário local
        return dt.astimezone()
    except Exception:
        return None


def get_match_info(match):
    """Retorna informações de timing de um jogo."""
    now = datetime.datetime.now().astimezone()
    match_dt = parse_match_datetime(match.get("date"))
    
    if not match_dt:
        return {
            "starts_in_minutes": None,
            "ends_in_minutes": None,
            "is_today": False,
            "is_live": match.get("state") == "in",
            "is_finished": match.get("completed", False),
            "is_upcoming": match.get("state") == "pre",
        }
    
    expected_end = match_dt + datetime.timedelta(minutes=MATCH_DURATION_MINUTES)
    
    starts_in = (match_dt - now).total_seconds() / 60
    ends_in = (expected_end - now).total_seconds() / 60
    
    return {
        "match_dt": match_dt,
        "expected_end": expected_end,
        "starts_in_minutes": starts_in,
        "ends_in_minutes": ends_in,
        "is_today": match_dt.date() == now.date(),
        "is_live": match.get("state") == "in",
        "is_finished": match.get("completed", False),
        "is_upcoming": match.get("state") == "pre",
    }


# ============================================================================
# 📊 DASHBOARD DE JOGOS
# ============================================================================

def show_matches_dashboard(matches):
    """Mostra um dashboard bonito dos jogos."""
    if not matches:
        log("📅 Nenhum jogo encontrado")
        return

    # Ordena por data
    sorted_m = sorted(matches, key=lambda m: m.get("date", ""))

    banner("📋 AGENDA DE JOGOS", char="═")

    # Agrupa por data
    by_date = {}
    for m in sorted_m:
        info = get_match_info(m)
        dt = info.get("match_dt")
        date_key = dt.date() if dt else "?"
        by_date.setdefault(date_key, []).append((m, info))

    today = datetime.date.today()

    for date_key in sorted(by_date.keys(), key=lambda d: (d == "?", d)):
        if date_key == today:
            print(f"📅 HOJE - {date_key.strftime('%d/%m/%Y') if date_key != '?' else '?'}")
        elif date_key == today + datetime.timedelta(days=1):
            print(f"📅 AMANHÃ - {date_key.strftime('%d/%m/%Y')}")
        elif date_key == "?":
            print(f"📅 DATA DESCONHECIDA")
        else:
            print(f"📅 {date_key.strftime('%A, %d/%m/%Y').upper()}")

        print("─" * 70)

        for match, info in by_date[date_key]:
            t1 = match["team1_en"]
            t2 = match["team2_en"]

            # Bandeiras
            _, c1 = find_team_by_name(t1)
            _, c2 = find_team_by_name(t2)
            f1 = c1["flag"] if c1 else "🏳️"
            f2 = c2["flag"] if c2 else "🏳️"
            n1 = c1["name_pt"] if c1 else t1
            n2 = c2["name_pt"] if c2 else t2

            # Marca se é jogo monitorado
            mon = "⭐" if (c1 and c1.get("enabled")) or (c2 and c2.get("enabled")) else "  "

            # Status
            if info["is_finished"]:
                status_emoji = "✅"
                status_text = f"{match['team1_score']} x {match['team2_score']} (Encerrado)"
            elif info["is_live"]:
                status_emoji = "🔴"
                status_text = f"{match['team1_score']} x {match['team2_score']} (AO VIVO)"
            elif info["is_upcoming"]:
                hh = info.get("match_dt").strftime("%H:%M") if info.get("match_dt") else "?"
                if info["starts_in_minutes"] is not None:
                    if info["starts_in_minutes"] < 60:
                        status_emoji = "⏰"
                        status_text = f"Em {int(info['starts_in_minutes'])} min ({hh})"
                    else:
                        status_emoji = "⏳"
                        status_text = f"Às {hh}"
                else:
                    status_emoji = "⏳"
                    status_text = match.get("status", "Agendado")
            else:
                status_emoji = "❓"
                status_text = match.get("status", "?")

            print(f"  {mon} {status_emoji} {f1} {n1:18} x {n2:18} {f2}")
            print(f"       {status_text}")
            if match.get("venue") and match["venue"] != "Não informado":
                print(f"       📍 {match['venue'][:55]}")

        print()

    # Legenda
    print("─" * 70)
    print("  ⭐ = Seleção monitorada  |  🔴 = Ao vivo  |  ✅ = Encerrado  |  ⏰ = Em breve")
    print("═" * 70)


# ============================================================================
# 📸 SCREENSHOT DO GOOGLE
# ============================================================================

def capture_match_screenshot(p: Playwright, team1_en, team2_en, team1_pt, team2_pt):
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    context: BrowserContext = None

    try:
        page = create_context(
            p, "https://www.google.com",
            headless=True,
            viewport={"width": 1920, "height": 1080}
        )
        context = page.context

        queries = [
            f"{team1_pt} x {team2_pt}",
            f"{team1_en} vs {team2_en}",
            f"{team1_pt} {team2_pt} resultado",
        ]

        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        out = os.path.join(SCREENSHOT_DIR, f"{team1_pt}_x_{team2_pt}_{ts}.png")

        selectors = [
            "#sports-app",
            ".g-blk:has(#sports-app)",
            "div[data-attrid='ss/soccer']",
            ".liveresults-sports-immersive",
            ".liveresults-sports-immersive__game-card",
            ".imspo_mt__t-sc",
            ".imso_mh__lr-ov",
            "g-card-section",
            ".kp-wholepage",
        ]

        for query in queries:
            try:
                url = f"https://www.google.com/search?q={query.replace(' ', '+')}&hl=pt-BR"
                log(f"🌐 {query}", "shot")
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_timeout(3500)

                try:
                    btn = page.get_by_role("button", name=re.compile("Aceitar|Accept", re.I)).first
                    if btn.is_visible(timeout=2000):
                        btn.click()
                        page.wait_for_timeout(1000)
                except Exception:
                    pass

                for sel in selectors:
                    try:
                        el = page.locator(sel).first
                        if el.is_visible(timeout=2000):
                            box = el.bounding_box()
                            if not box or box["width"] < 200 or box["height"] < 100:
                                continue

                            log(f"✅ Card achado: {sel}", "shot")
                            el.scroll_into_view_if_needed()
                            page.wait_for_timeout(800)

                            padding = 15
                            new_box = el.bounding_box()
                            page.screenshot(
                                path=out,
                                clip={
                                    "x": max(0, new_box["x"] - padding),
                                    "y": max(0, new_box["y"] - padding),
                                    "width": new_box["width"] + (padding * 2),
                                    "height": new_box["height"] + (padding * 2),
                                },
                                animations="disabled",
                                timeout=30000,
                            )
                            log(f"📸 {out}", "shot")
                            return out
                    except Exception:
                        continue
            except Exception as e:
                log(f"⚠️ {e}", "shot")
                continue

        log("⚠️ Nenhum card achado", "shot")
        return None

    except Exception as e:
        log(f"❌ Erro screenshot: {e}", "shot")
        return None
    finally:
        if context:
            context.close()


# ============================================================================
# 💬 FORMATAÇÃO DE MENSAGEM
# ============================================================================

def format_message(match, cfg1, cfg2):
    s1, s2 = match["team1_score"], match["team2_score"]
    f1 = cfg1["flag"] if cfg1 else "🏳️"
    f2 = cfg2["flag"] if cfg2 else "🏳️"
    n1 = cfg1["name_pt"] if cfg1 else match["team1_en"]
    n2 = cfg2["name_pt"] if cfg2 else match["team2_en"]

    if s1 > s2:
        result = f"🏅 Vencedor: {f1} {n1}"
    elif s2 > s1:
        result = f"🏅 Vencedor: {f2} {n2}"
    else:
        result = "🤝 Empate!"

    g1 = get_team_group(match["team1_en"]) or "?"
    g2 = get_team_group(match["team2_en"]) or "?"
    fase = match.get("stage", "")
    if not fase:
        fase = f"Grupo {g1}" if g1 == g2 and g1 != "?" else "Mata-mata"

    sep = "─" * 30
    return (
        f"*🏆 Resultado da Copa do Mundo 2026*\n"
        f"_{fase}_\n"
        f"{sep}\n"
        f"⚽ *{f1} {n1}  {s1} x {s2}  {n2} {f2}*\n"
        f"{sep}\n"
        f"{result}\n"
        f"⏱️ {match.get('status', 'Encerrado')}\n"
        f"📍 *Local:* {match.get('venue', 'N/A')}\n"
        f"🟨 *Amarelos:* {match.get('yellow', 0)}\n"
        f"🟥 *Vermelhos:* {match.get('red', 0)}\n"
        f"{sep}\n"
        f"🤖 _Mensagem automática_"
    )


# ============================================================================
# 🔄 LOOP PRINCIPAL INTELIGENTE
# ============================================================================

def get_match_key(match):
    """Gera chave única para o jogo (evita duplicatas)."""
    t1, t2 = match["team1_en"], match["team2_en"]
    keys = sorted([t1.lower(), t2.lower()])
    date = match.get("date", "")[:10]  # só a data, sem hora
    return f"{date}_{keys[0]}_vs_{keys[1]}"


def is_monitored(match):
    """Verifica se o jogo envolve alguma seleção monitorada."""
    _, c1 = find_team_by_name(match["team1_en"])
    _, c2 = find_team_by_name(match["team2_en"])
    return (c1 and c1.get("enabled")) or (c2 and c2.get("enabled"))


def process_finished_match(p, match, notified):
    """Processa um jogo encerrado: tira print e envia."""
    t1, t2 = match["team1_en"], match["team2_en"]
    log(f"🎯 Processando JOGO ENCERRADO: {t1} {match['team1_score']} x {match['team2_score']} {t2}")

    _, c1 = find_team_by_name(t1)
    _, c2 = find_team_by_name(t2)

    n1 = c1["name_pt"] if c1 else t1
    n2 = c2["name_pt"] if c2 else t2
    img = capture_match_screenshot(p, t1, t2, n1, n2)

    sent_to = set()
    success = False
    for cfg in [c1, c2]:
        if cfg and cfg.get("enabled"):
            contact = cfg["contact"]
            if contact in sent_to:
                continue
            sent_to.add(contact)

            msg = format_message(match, c1, c2)
            ok = send_whatsapp(p, contact, img, msg)
            success = success or ok
            time.sleep(2)

    if success:
        notified.add(get_match_key(match))
        save_notified(notified)
        log(f"✅ Notificação salva no histórico")


def calculate_next_check_interval(matches):
    """
    Decide o próximo intervalo de checagem baseado no estado dos jogos:
    - Tem jogo ao vivo → 1 min
    - Jogo monitorado começa em < 1h → 5 min
    - Sem jogo no dia → 30 min
    - Jogos do dia já terminaram → 10 min
    """
    if not matches:
        return INTERVAL_NO_MATCH_TODAY, "Sem jogos hoje"

    has_live = False
    has_near = False
    has_today_pending = False

    for m in matches:
        if not is_monitored(m):
            continue

        info = get_match_info(m)
        if info["is_live"]:
            has_live = True
        elif info["is_upcoming"] and info["is_today"]:
            has_today_pending = True
            if info["starts_in_minutes"] is not None and info["starts_in_minutes"] < 60:
                has_near = True

    if has_live:
        return INTERVAL_LIVE_MATCH, "🔴 Jogo monitorado ao vivo"
    elif has_near:
        return INTERVAL_NEAR_MATCH, "⏰ Jogo monitorado próximo"
    elif has_today_pending:
        return INTERVAL_NEAR_MATCH, "📅 Jogo monitorado hoje"
    else:
        return INTERVAL_AFTER_END, "💤 Aguardando próximos jogos"


def main_loop():
    """Loop principal com intervalos dinâmicos."""
    notified = load_notified()
    log(f"📚 Histórico carregado: {len(notified)} jogos já notificados")

    with sync_playwright() as p:
        prior_whatsapp_auth(p)

        banner("🏆 BOT COPA DO MUNDO 2026 - ATIVO", char="═")
        
        enabled_teams = [v for v in TEAMS.values() if v["enabled"]]
        log(f"⭐ Seleções monitoradas: {len(enabled_teams)}")
        for t in enabled_teams:
            log(f"   {t['flag']} {t['name_pt']}")
        
        # Primeira verificação: mostra o dashboard
        log("\n🔎 Buscando agenda de jogos...")
        matches = get_world_cup_matches()
        
        if matches:
            show_matches_dashboard(matches)
        else:
            log("📅 Nenhum jogo da Copa hoje. O bot vai monitorar...")
        
        log("\n🔄 Monitoramento iniciado")

        check_count = 0
        
        while True:
            try:
                check_count += 1
                
                if check_count > 1:
                    matches = get_world_cup_matches()

                # Processa jogos encerrados não notificados
                for match in matches:
                    if not is_monitored(match):
                        continue

                    if not match.get("completed"):
                        continue

                    mkey = get_match_key(match)
                    if mkey in notified:
                        continue

                    # Encontrou um jogo encerrado novo!
                    log(f"🎉 NOVO RESULTADO DETECTADO!")
                    process_finished_match(p, match, notified)

                # Calcula próximo intervalo
                interval, reason = calculate_next_check_interval(matches)
                interval_str = f"{interval}s" if interval < 60 else f"{interval//60}min"
                
                # Mostra status compacto
                live_count = sum(1 for m in matches if get_match_info(m)["is_live"])
                today_count = sum(1 for m in matches if get_match_info(m)["is_today"])
                
                log(f"📊 Verif #{check_count} | Hoje: {today_count} | Ao vivo: {live_count} | {reason}")
                log(f"💤 Próxima check em {interval_str}...")

                time.sleep(interval)

            except KeyboardInterrupt:
                log("\n⛔ Interrompido pelo usuário")
                break
            except Exception as e:
                log(f"❌ Erro no loop: {e}")
                import traceback
                traceback.print_exc()
                time.sleep(60)


# ============================================================================
# 🧪 MODOS DE TESTE
# ============================================================================

def teste_1_mensagem_simples():
    print("\n" + "=" * 60)
    print("🧪 TESTE 1: Mensagem simples")
    print("=" * 60)
    msg = (
        "🤖 *TESTE DO BOT*\n"
        "─────────────\n"
        f"📅 {datetime.datetime.now():%d/%m/%Y %H:%M:%S}\n"
        "─────────────\n"
        "Funcionando! ✅"
    )
    with sync_playwright() as p:
        prior_whatsapp_auth(p)
        ok = send_whatsapp(p, OUT, None, msg)
        print("✅ PASSOU!" if ok else "❌ FALHOU!")


def teste_2_dashboard():
    """Mostra dashboard de jogos no console."""
    print("\n" + "=" * 60)
    print("🧪 TESTE 2: Dashboard de jogos")
    print("=" * 60)
    matches = get_world_cup_matches()
    show_matches_dashboard(matches)


def teste_3_brasil_marrocos():
    print("\n" + "=" * 60)
    print("🧪 TESTE 3: Print Brasil x Marrocos + Envio")
    print("=" * 60)
    with sync_playwright() as p:
        prior_whatsapp_auth(p)
        path = capture_match_screenshot(p, "Brazil", "Morocco", "Brasil", "Marrocos")
        fake = {
            "team1_en": "Brazil", "team2_en": "Morocco",
            "team1_score": 2, "team2_score": 1,
            "status": "Encerrado (TESTE)",
            "venue": "MetLife Stadium, New Jersey",
            "yellow": 3, "red": 0, "completed": True,
            "stage": "Fase de Grupos",
        }
        c1 = {"name_pt": "Brasil", "flag": "🇧🇷"}
        c2 = {"name_pt": "Marrocos", "flag": "🇲🇦"}
        msg = format_message(fake, c1, c2)
        ok = send_whatsapp(p, OUT, path, msg)
        print("✅ PASSOU!" if ok else "❌ FALHOU!")


def teste_4_grupos():
    print("\n" + "=" * 60)
    print("🧪 TESTE 4: Grupos da Copa 2026")
    print("=" * 60)
    print(f"\n📅 Início: {WORLD_CUP_2026['first_match_date']}")
    print(f"🏆 Final: {WORLD_CUP_2026['final_date']}\n")
    print("🌍 GRUPOS:\n")
    for grupo, times in WORLD_CUP_2026["groups"].items():
        print(f"  Grupo {grupo}:")
        for t in times:
            _, cfg = find_team_by_name(t)
            flag = cfg["flag"] if cfg else "🏳️"
            name = cfg["name_pt"] if cfg else t
            print(f"    {flag} {name}")
        print()
    print("⚔️ FASES MATA-MATA:")
    for stage in WORLD_CUP_2026["knockout_stages"]:
        print(f"  • {stage}")


def teste_5_limpar_historico():
    print("\n" + "=" * 60)
    print("🧪 TESTE 5: Limpar histórico de notificações")
    print("=" * 60)
    if os.path.exists(NOTIFIED_FILE):
        with open(NOTIFIED_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            print(f"📚 Histórico atual: {len(data.get('matches', []))} jogos")
        
        op = input("\n⚠️ Confirmar limpeza? (sim/não): ").strip().lower()
        if op in ["sim", "s", "y", "yes"]:
            os.remove(NOTIFIED_FILE)
            print("✅ Histórico limpo!")
        else:
            print("❌ Cancelado")
    else:
        print("📚 Nenhum histórico encontrado")


def menu_teste():
    opcoes = {
        "1": ("Mensagem simples", teste_1_mensagem_simples),
        "2": ("Dashboard de jogos", teste_2_dashboard),
        "3": ("Print Brasil x Marrocos + Envio", teste_3_brasil_marrocos),
        "4": ("Grupos da Copa 2026", teste_4_grupos),
        "5": ("Limpar histórico de notificações", teste_5_limpar_historico),
    }
    while True:
        banner("🧪 MODO DE TESTE")
        for k, (desc, _) in opcoes.items():
            print(f"  [{k}] {desc}")
        print("  [0] Sair\n")
        op = input("👉 Escolha: ").strip()
        if op == "0":
            break
        if op in opcoes:
            try:
                opcoes[op][1]()
            except Exception as e:
                print(f"❌ {e}")
                import traceback
                traceback.print_exc()
            input("\n⏸️ ENTER...")
        else:
            print("❌ Opção inválida")


# ============================================================================
# 🚀 PONTO DE ENTRADA
# ============================================================================

if __name__ == "__main__":
    try:
        if len(sys.argv) > 1:
            arg = sys.argv[1].lower()
            if arg == "teste":
                menu_teste()
            elif arg in ("jogos", "agenda"):
                matches = get_world_cup_matches()
                show_matches_dashboard(matches)
            else:
                print(f"❌ Argumento desconhecido: {arg}")
                print("Uso: python copa_bot.py [teste|jogos|agenda]")
        else:
            main_loop()
    except KeyboardInterrupt:
        log("\n⛔ Encerrado pelo usuário")
        sys.exit(0)
