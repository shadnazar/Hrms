from dotenv import load_dotenv
from pathlib import Path
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

from fastapi import FastAPI, APIRouter, HTTPException, Depends, UploadFile, File, Request, Response, BackgroundTasks
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os, logging, uuid, json, bcrypt, jwt, requests, smtplib, asyncio
from datetime import datetime, timezone, timedelta, date
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

JWT_SECRET = os.environ.get('JWT_SECRET', 'default_jwt_secret')
JWT_ALGORITHM = "HS256"
SMTP_EMAIL = os.environ.get('SMTP_EMAIL', '')
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')

# ===== Company Information (for letterheads & email templates) =====
COMPANY = {
    "name": "Celesta Glow Private Limited",
    "tagline": "Premium Beauty • Wellness • Skincare",
    "address_line1": "Veegal Enterprises LLP, Cherutti Road",
    "address_line2": "Calicut, Kerala 673032, India",
    "phone": "+91 94461 25745",
    "email": "manager@celestaglow.com",
    "website": "www.celestaglow.com",
    "work_hours": "9:30 AM – 6:00 PM (Monday to Saturday)",
    "lunch_break": "30 minutes (1:30 PM – 2:00 PM)",
    "weekly_off": "Sunday & 2nd / 4th Saturday",
    "notice_period": "30 days (as per company policy & Indian labour law)",
    "probation": "3 months from date of joining",
    "leave_policy": "12 Casual Leaves + 12 Sick Leaves + 12 Earned Leaves per annum (pro-rata)",
    "primary_color": "#3B5249",
    "accent_color": "#A66E4E",
    "warning_color": "#D4A373",
    "danger_color": "#B75D69",
}

def _letterhead(title: str, accent: str = None) -> str:
    """Standard letterhead header with logo block, company details, and section title."""
    accent = accent or COMPANY["primary_color"]
    return f"""<div style='font-family:Georgia,"Times New Roman",serif;max-width:720px;margin:0 auto;padding:0;background:#ffffff;border:1px solid #E5E3DB;'>
<div style='background:linear-gradient(135deg,{COMPANY['primary_color']} 0%,#2C3531 100%);color:#ffffff;padding:24px 32px;'>
<table style='width:100%;border:none;border-collapse:collapse'><tr>
<td style='border:none;vertical-align:middle'>
<h1 style='margin:0;font-size:26px;letter-spacing:1.5px;font-weight:600'>CELESTA <span style='color:{COMPANY['warning_color']}'>GLOW</span></h1>
<p style='margin:4px 0 0;font-size:11px;letter-spacing:2px;text-transform:uppercase;opacity:0.85'>{COMPANY['tagline']}</p>
</td>
<td style='border:none;text-align:right;vertical-align:middle;font-size:10.5px;line-height:1.6'>
<div>{COMPANY['address_line1']}</div>
<div>{COMPANY['address_line2']}</div>
<div style='margin-top:4px'>📞 {COMPANY['phone']}</div>
<div>✉ {COMPANY['email']}</div>
</td>
</tr></table>
</div>
<div style='padding:32px 40px 24px;'>
<h2 style='color:{accent};text-align:center;letter-spacing:3px;font-size:18px;margin:0 0 6px;text-transform:uppercase;border-bottom:2px solid {accent};padding-bottom:8px;display:inline-block;width:100%'>{title}</h2>
<table style='width:100%;border:none;margin:14px 0 22px;font-family:Arial,sans-serif;font-size:11px;color:#59615D'><tr>
<td style='border:none;text-align:left'><b>Ref:</b> CG/HR/{datetime.now(timezone.utc).strftime('%Y/%m')}/{uuid.uuid4().hex[:5].upper()}</td>
<td style='border:none;text-align:right'><b>Date:</b> {datetime.now(timezone.utc).strftime('%d %B %Y')}</td>
</tr></table>"""

def _letterhead_footer(signatory: str = "HR Department", show_terms: bool = False) -> str:
    """Standard letterhead footer with signature block and company contact strip."""
    terms_block = ""
    if show_terms:
        terms_block = f"""<div style='background:#F9F8F6;border-left:3px solid {COMPANY['primary_color']};padding:14px 18px;margin:22px 0 18px;font-family:Arial,sans-serif;font-size:11px;color:#2C3531;line-height:1.7'>
<p style='margin:0 0 6px;font-weight:600;color:{COMPANY['primary_color']};letter-spacing:0.5px;text-transform:uppercase;font-size:10px'>Standard Employment Terms</p>
<p style='margin:0'>• <b>Work Hours:</b> {COMPANY['work_hours']} | Lunch: {COMPANY['lunch_break']}</p>
<p style='margin:0'>• <b>Weekly Off:</b> {COMPANY['weekly_off']}</p>
<p style='margin:0'>• <b>Probation:</b> {COMPANY['probation']}</p>
<p style='margin:0'>• <b>Notice Period:</b> {COMPANY['notice_period']}</p>
<p style='margin:0'>• <b>Leave Policy:</b> {COMPANY['leave_policy']}</p>
</div>"""
    return f"""{terms_block}
<p style='font-family:Georgia,serif;margin:28px 0 6px;font-size:13px'>With warm regards,</p>
<div style='margin-top:36px;font-family:Arial,sans-serif'>
<div style='border-top:1px solid #2C3531;padding-top:6px;display:inline-block;min-width:220px'>
<p style='margin:0;font-size:13px;font-weight:600;color:{COMPANY['primary_color']}'>{signatory}</p>
<p style='margin:0;font-size:11px;color:#59615D'>For {COMPANY['name']}</p>
<p style='margin:0;font-size:10px;color:#A66E4E;font-style:italic'>(Authorized Signatory)</p>
</div>
</div>
</div>
<div style='background:{COMPANY['primary_color']};color:#ffffff;padding:14px 32px;font-family:Arial,sans-serif;font-size:10px;text-align:center;letter-spacing:0.4px'>
<p style='margin:0;opacity:0.95'><b>{COMPANY['name']}</b> &nbsp;|&nbsp; {COMPANY['address_line1']}, {COMPANY['address_line2']}</p>
<p style='margin:4px 0 0;opacity:0.78'>📞 {COMPANY['phone']} &nbsp;•&nbsp; ✉ {COMPANY['email']} &nbsp;•&nbsp; 🌐 {COMPANY['website']}</p>
<p style='margin:6px 0 0;opacity:0.6;font-size:9px;font-style:italic'>This is a confidential communication. Unauthorized use, disclosure, or distribution is strictly prohibited.</p>
</div>
</div>"""

def _details_table(rows: list) -> str:
    """Render a clean key-value table for letter details."""
    body = "".join([
        f"<tr><td style='padding:10px 14px;border:1px solid #E5E3DB;background:#F9F8F6;font-weight:600;color:#2C3531;width:36%'>{k}</td><td style='padding:10px 14px;border:1px solid #E5E3DB;color:#2C3531'>{v}</td></tr>"
        for k, v in rows
    ])
    return f"<table style='width:100%;border-collapse:collapse;margin:10px 0 18px;font-family:Arial,sans-serif;font-size:12px'>{body}</table>"

EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY', '')
STORAGE_URL = "https://integrations.emergentagent.com/objstore/api/v1/storage"
APP_NAME = "celesta-glow"
storage_key = None

app = FastAPI(title="Celesta Glow CRM", version="3.0")
api_router = APIRouter(prefix="/api")

# ==================== OBJECT STORAGE ====================
def init_storage():
    global storage_key
    if storage_key: return storage_key
    if not EMERGENT_LLM_KEY: return None
    try:
        resp = requests.post(f"{STORAGE_URL}/init", json={"emergent_key": EMERGENT_LLM_KEY}, timeout=30)
        resp.raise_for_status()
        storage_key = resp.json()["storage_key"]
        return storage_key
    except Exception as e:
        logger.error(f"Storage init failed: {e}")
        return None

def put_object(path, data, content_type):
    key = init_storage()
    if not key: raise Exception("Storage not initialized")
    resp = requests.put(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": key, "Content-Type": content_type}, data=data, timeout=120)
    resp.raise_for_status()
    return resp.json()

def get_object(path):
    key = init_storage()
    if not key: raise Exception("Storage not initialized")
    resp = requests.get(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": key}, timeout=60)
    resp.raise_for_status()
    return resp.content, resp.headers.get("Content-Type", "application/octet-stream")

# ==================== EMAIL ====================
async def send_email_async(to_email, subject, html_body):
    if not SMTP_EMAIL or not SMTP_PASSWORD: return False
    def _send():
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"Celesta Glow <{SMTP_EMAIL}>"
            msg['To'] = to_email
            msg.attach(MIMEText(html_body, 'html'))
            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.starttls()
                server.login(SMTP_EMAIL, SMTP_PASSWORD)
                server.sendmail(SMTP_EMAIL, to_email, msg.as_string())
            return True
        except Exception as e:
            logger.error(f"Email error: {e}")
            return False
    return await asyncio.to_thread(_send)

# ==================== AUTH ====================
def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain, hashed):
    try: return bcrypt.checkpw(plain.encode('utf-8'), hashed.encode('utf-8'))
    except: return False

def create_token(user_id, email, role):
    return jwt.encode({"sub": user_id, "email": email, "role": role, "exp": datetime.now(timezone.utc) + timedelta(days=7)}, JWT_SECRET, algorithm=JWT_ALGORITHM)

ROLE_COLLECTIONS = {
    "admin": "admins", "sales_manager": "sales_managers", "district_manager": "managers",
    "assistant_sales_manager": "assistant_sales_managers", "assistant_district_manager": "assistant_district_managers",
    "telecaller": "telecallers", "agent": "agents", "finance_manager": "finance_managers",
    "hr_manager": "hr_managers", "social_media_manager": "social_media_managers",
    "inhouse_telecaller": "inhouse_telecallers", "content_strategist": "content_strategists",
    "content_developer": "content_developers", "inventory_manager": "inventory_managers",
    "digital_marketing_manager": "digital_marketing_managers"
}
AUTH_COLLECTIONS = {v: k for k, v in ROLE_COLLECTIONS.items()}

async def get_current_user(request: Request):
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "): raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(auth[7:], JWT_SECRET, algorithms=[JWT_ALGORITHM])
        role = payload.get("role")
        coll = ROLE_COLLECTIONS.get(role)
        if not coll: raise HTTPException(status_code=401, detail="Invalid role")
        user = await db[coll].find_one({"id": payload["sub"]}, {"_id": 0})
        if not user: raise HTTPException(status_code=401, detail="User not found")
        user['role'] = role
        user.pop('password_hash', None)
        return user
    except jwt.ExpiredSignatureError: raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError: raise HTTPException(status_code=401, detail="Invalid token")

# ==================== SEED DATA ====================
COMMISSION_RATES = {"telecaller": 8, "agent": 10, "district_manager": 5, "sales_manager": 5}

SEED_PRODUCTS = [
    {"id": "prod-001", "name": "Celesta Glow SPF 50 Sunscreen", "category": "sunscreen", "price": 599, "description": "Premium SPF 50 with natural ingredients", "stock": 100},
    {"id": "prod-002", "name": "Celesta Glow SPF 30 Sunscreen Lite", "category": "sunscreen", "price": 399, "description": "Lightweight SPF 30 daily protection", "stock": 150},
    {"id": "prod-003", "name": "Celesta Glow Vitamin C Face Wash", "category": "facewash", "price": 299, "description": "Brightening Vitamin C face wash", "stock": 200},
    {"id": "prod-004", "name": "Celesta Glow Neem Face Wash", "category": "facewash", "price": 249, "description": "Neem face wash for clear skin", "stock": 180},
    {"id": "prod-005", "name": "Celesta Glow Coconut Body Lotion", "category": "bodylotion", "price": 449, "description": "Deep moisturizing coconut lotion", "stock": 120},
    {"id": "prod-006", "name": "Celesta Glow Aloe Vera Body Lotion", "category": "bodylotion", "price": 349, "description": "Soothing aloe vera body lotion", "stock": 130},
]
SEED_REGIONS = [
    {"id": "reg-001", "name": "Ernakulam", "district": "Ernakulam", "state": "Kerala", "pincode": "682001", "areas": ["Kakkanad", "Edappally", "Vyttila", "Aluva"], "localities": []},
    {"id": "reg-002", "name": "Thiruvananthapuram", "district": "Thiruvananthapuram", "state": "Kerala", "pincode": "695001", "areas": ["Pattom", "Kowdiar", "Thampanoor", "Kazhakkoottam"], "localities": []},
]
SEED_USERS = {
    "admins": [{"id": "admin-001", "email": "admin@celestaglow.com", "name": "Admin User", "password": "admin123", "salary": 0, "incentive": 0}],
    "sales_managers": [{"id": "sm-001", "email": "salesmanager@celestaglow.com", "name": "Hubby Brahman", "password": "sm123", "commission_earned": 0, "salary": 25000, "incentive": 5000}],
    "managers": [{"id": "mgr-001", "email": "manager1@celestaglow.com", "name": "Karim PK", "password": "mgr123", "region_id": "reg-001", "commission_earned": 0, "salary": 22000, "incentive": 3000}],
    "telecallers": [
        {"id": "tc-001", "email": "telecaller1@celestaglow.com", "name": "Priya Nair", "password": "tc123", "phone": "9847012345", "status": "active", "commission_earned": 0, "total_calls": 0, "conversions": 0, "salary": 15000, "incentive": 2000},
        {"id": "tc-002", "email": "telecaller2@celestaglow.com", "name": "Anjali Menon", "password": "tc123", "phone": "9847023456", "status": "active", "commission_earned": 0, "total_calls": 0, "conversions": 0, "salary": 15000, "incentive": 2000},
        {"id": "tc-003", "email": "telecaller3@celestaglow.com", "name": "Sneha Thomas", "password": "tc123", "phone": "9847034567", "status": "active", "commission_earned": 0, "total_calls": 0, "conversions": 0, "salary": 15000, "incentive": 2000}
    ],
    "agents": [
        {"id": "agent-001", "email": "agent1@celestaglow.com", "name": "Suresh Pillai", "password": "agent123", "phone": "9961012345", "district": "Ernakulam", "area": "Kakkanad", "region_id": "reg-001", "status": "active", "inventory": {}, "commission_earned": 0, "total_sales": 0, "salary": 12000, "incentive": 1500},
        {"id": "agent-002", "email": "agent2@celestaglow.com", "name": "Deepa Krishnan", "password": "agent123", "phone": "9961023456", "district": "Thiruvananthapuram", "area": "Pattom", "region_id": "reg-002", "status": "active", "inventory": {}, "commission_earned": 0, "total_sales": 0, "salary": 12000, "incentive": 1500},
        {"id": "agent-003", "email": "agent3@celestaglow.com", "name": "Rahul Vijay", "password": "agent123", "phone": "9961034567", "district": "Ernakulam", "area": "Edappally", "region_id": "reg-001", "status": "active", "inventory": {}, "commission_earned": 0, "total_sales": 0, "salary": 12000, "incentive": 1500}
    ],
    "finance_managers": [{"id": "fin-001", "email": "finance@celestaglow.com", "name": "Lakshmi Devi", "password": "fin123", "salary": 20000, "incentive": 3000}],
    "hr_managers": [{"id": "hr-001", "email": "hrmanager@celestaglow.com", "name": "Meera Nair", "password": "hr123", "salary": 20000, "incentive": 2500}],
    "social_media_managers": [{"id": "smm-001", "email": "socialmedia@celestaglow.com", "name": "Vikram Menon", "password": "social123", "salary": 18000, "incentive": 2000}],
    "inhouse_telecallers": [
        {"id": "iht-001", "email": "inhouse1@celestaglow.com", "name": "Divya Kumar", "password": "ih123", "total_contacted": 0, "total_followups": 0, "salary": 14000, "incentive": 1500},
        {"id": "iht-002", "email": "inhouse2@celestaglow.com", "name": "Sneha Raj", "password": "ih123", "total_contacted": 0, "total_followups": 0, "salary": 14000, "incentive": 1500}
    ],
    "content_strategists": [{"id": "cs-001", "email": "contentstrat@celestaglow.com", "name": "Arjun Pillai", "password": "cs123", "salary": 18000, "incentive": 2000}],
    "content_developers": [{"id": "cd-001", "email": "contentdev@celestaglow.com", "name": "Arun Mohan", "password": "cd123", "salary": 18000, "incentive": 2000}],
    "assistant_sales_managers": [{"id": "asm-001", "email": "asstsa@celestaglow.com", "name": "Ravi Kumar", "password": "asm123", "commission_earned": 0, "salary": 18000, "incentive": 3000, "managed_by": "sm-001"}],
    "assistant_district_managers": [{"id": "adm-001", "email": "asstdm@celestaglow.com", "name": "Pradeep Nair", "password": "adm123", "commission_earned": 0, "salary": 18000, "incentive": 3000, "managed_by": "mgr-001", "district": "Ernakulam"}],
    "inventory_managers": [{"id": "inv-001", "email": "inventory@celestaglow.com", "name": "Sajan Thomas", "password": "inv123", "salary": 18000, "incentive": 2000}],
    "digital_marketing_managers": [{"id": "dmm-001", "email": "digitalmarketing@celestaglow.com", "name": "Anil Raj", "password": "dm123", "salary": 20000, "incentive": 3000}]
}

async def seed_database():
    logger.info("Seeding database...")
    for p in SEED_PRODUCTS:
        if not await db.products.find_one({"id": p["id"]}):
            await db.products.insert_one({**p, "created_at": datetime.now(timezone.utc).isoformat()})
    for r in SEED_REGIONS:
        if not await db.regions.find_one({"id": r["id"]}):
            await db.regions.insert_one({**r, "created_at": datetime.now(timezone.utc).isoformat()})
    # Clean up legacy collections that are no longer used
    for legacy_coll in ["videographers", "editors", "graphic_designers"]:
        try: await db[legacy_coll].drop()
        except Exception: pass
    for coll_name, users in SEED_USERS.items():
        for ud in users:
            u = {**ud}
            email = u["email"]
            # Skip re-seeding any user that was explicitly deleted
            tomb = await db.deleted_seed_emails.find_one({"email": email})
            if tomb:
                continue
            existing = await db[coll_name].find_one({"email": email})
            if not existing:
                pw = u.pop("password")
                u["password_hash"] = hash_password(pw)
                u["created_at"] = datetime.now(timezone.utc).isoformat()
                await db[coll_name].insert_one(u)
                logger.info(f"Seeded {coll_name}: {email}")
            else:
                # IMPORTANT: never overwrite password — the user / admin may have changed it.
                # Only fill in missing optional fields like phone / salary / incentive.
                u.pop("password", None)
                if u.get("phone"):
                    await db[coll_name].update_one({"email": email, "phone": {"$in": [None, ""]}}, {"$set": {"phone": u["phone"]}}, upsert=False)
                    await db[coll_name].update_one({"email": email, "phone": {"$exists": False}}, {"$set": {"phone": u["phone"]}}, upsert=False)
                for fld in ["salary", "incentive"]:
                    if u.get(fld) is not None:
                        await db[coll_name].update_one({"email": email, fld: {"$exists": False}}, {"$set": {fld: u[fld]}}, upsert=False)
    for idx in [("leads","assigned_to"),("leads","status"),("leads","phone_number"),("orders","created_by"),("orders","status"),("commissions","user_id"),("fund_requests","requested_by"),("expenses","status"),("payroll","user_id"),("tasks","assigned_to"),("audit_logs","timestamp"),("influencers","assigned_to"),("content_briefs","assigned_to"),("leaves","user_id"),("complaints","user_id")]:
        await db[idx[0]].create_index(idx[1])
    logger.info("Database seeded")

async def write_test_credentials():
    os.makedirs("/app/memory", exist_ok=True)
    with open("/app/memory/test_credentials.md", "w") as f:
        f.write("# Test Credentials\n\n")
        f.write("## Admin\n- Email: admin@celestaglow.com\n- Password: admin123\n- Role: admin\n- Route: /dashboard\n\n")
        f.write("## Sales Manager\n- Email: salesmanager@celestaglow.com\n- Password: sm123\n- Role: sales_manager\n- Route: /sales-manager\n\n")
        f.write("## District Manager\n- Email: manager1@celestaglow.com\n- Password: mgr123\n- Role: district_manager\n- Route: /manager\n\n")
        f.write("## Telecaller 1\n- Email: telecaller1@celestaglow.com\n- Password: tc123\n- Role: telecaller\n- Route: /telecaller\n\n")
        f.write("## Telecaller 2\n- Email: telecaller2@celestaglow.com\n- Password: tc123\n\n")
        f.write("## Agent 1\n- Email: agent1@celestaglow.com\n- Password: agent123\n- Role: agent\n- Route: /agent\n\n")
        f.write("## Agent 2\n- Email: agent2@celestaglow.com\n- Password: agent123\n\n")
        f.write("## Finance Manager\n- Email: finance@celestaglow.com\n- Password: fin123\n- Role: finance_manager\n- Route: /finance\n\n")
        f.write("## HR Manager\n- Email: hrmanager@celestaglow.com\n- Password: hr123\n- Role: hr_manager\n- Route: /hr-manager\n\n")
        f.write("## Social Media Manager\n- Email: socialmedia@celestaglow.com\n- Password: social123\n- Role: social_media_manager\n- Route: /social-media\n\n")
        f.write("## In-House Telecaller 1\n- Email: inhouse1@celestaglow.com\n- Password: ih123\n- Role: inhouse_telecaller\n- Route: /influencer-outreach\n\n")
        f.write("## In-House Telecaller 2\n- Email: inhouse2@celestaglow.com\n- Password: ih123\n\n")
        f.write("## Content Strategist\n- Email: contentstrat@celestaglow.com\n- Password: cs123\n- Role: content_strategist\n- Route: /content-strategist\n\n")

# ==================== AUTH ROUTES ====================
@api_router.post("/auth/login")
async def login(data: dict):
    email = data.get("email", "").lower().strip()
    password = data.get("password", "")
    if not email or not password: raise HTTPException(status_code=400, detail="Email and password required")
    for coll_name, role in AUTH_COLLECTIONS.items():
        user = await db[coll_name].find_one({"email": email}, {"_id": 0})
        if user and verify_password(password, user.get("password_hash", "")):
            token = create_token(user["id"], email, role)
            ud = {k: v for k, v in user.items() if k != "password_hash"}
            ud["role"] = role
            # Auto check-in disabled — only HR can mark attendance
            return {"token": token, "user": ud}
    raise HTTPException(status_code=401, detail="Invalid email or password")

@api_router.post("/auth/reset-password")
async def reset_password(data: dict):
    email = data.get("email", "").lower().strip()
    new_password = data.get("new_password", "")
    if not email or not new_password: raise HTTPException(status_code=400, detail="Email and new password required")
    for coll in ROLE_COLLECTIONS.values():
        user = await db[coll].find_one({"email": email})
        if user:
            await db[coll].update_one({"email": email}, {"$set": {"password_hash": hash_password(new_password)}})
            return {"message": "Password reset successful"}
    raise HTTPException(status_code=404, detail="User not found")

@api_router.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return {"user": current_user}

@api_router.post("/admin/proxy-login/{user_id}")
async def proxy_login(user_id: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403, detail="Admin only")
    for coll_name, role in AUTH_COLLECTIONS.items():
        user = await db[coll_name].find_one({"id": user_id}, {"_id": 0})
        if user:
            token = create_token(user["id"], user["email"], role)
            ud = {k: v for k, v in user.items() if k != "password_hash"}
            ud["role"] = role
            route = {
                "admin":"/dashboard","sales_manager":"/sales-manager","district_manager":"/manager",
                "telecaller":"/telecaller","agent":"/agent","finance_manager":"/finance",
                "hr_manager":"/hr-manager","social_media_manager":"/social-media",
                "inhouse_telecaller":"/influencer-outreach","content_strategist":"/content-strategist",
                "content_developer":"/content-developer","inventory_manager":"/inventory",
                "digital_marketing_manager":"/digital-marketing",
                "assistant_sales_manager":"/assistant-sm","assistant_district_manager":"/assistant-dm"
            }.get(role, "/login")
            return {"token": token, "user": ud, "route": route}
    raise HTTPException(status_code=404, detail="User not found")

# ==================== PROFILE ====================
@api_router.get("/profile")
async def get_profile(current_user: dict = Depends(get_current_user)):
    coll = ROLE_COLLECTIONS.get(current_user['role'])
    user = await db[coll].find_one({"id": current_user['id']}, {"_id": 0, "password_hash": 0})
    orders = await db.orders.find({"created_by": current_user['id'], "status": "confirmed"}, {"_id": 0, "total_amount": 1, "created_at": 1}).to_list(1000)
    today = date.today()
    daily = sum(o['total_amount'] for o in orders if o.get('created_at','')[:10] == today.isoformat())
    month_start = today.replace(day=1).isoformat()
    monthly = sum(o['total_amount'] for o in orders if o.get('created_at','')[:10] >= month_start)
    comms = await db.commissions.find({"user_id": current_user['id']}, {"_id": 0}).to_list(500)
    daily_comm = sum(c['commission_amount'] for c in comms if c.get('created_at','')[:10] == today.isoformat())
    monthly_comm = sum(c['commission_amount'] for c in comms if c.get('created_at','')[:10] >= month_start)
    return {"profile": user, "earnings": {"daily_sales": round(daily,2), "monthly_sales": round(monthly,2), "daily_commission": round(daily_comm,2), "monthly_commission": round(monthly_comm,2), "total_commission": round(sum(c['commission_amount'] for c in comms),2)}}

@api_router.put("/profile/password")
async def change_password(data: dict, current_user: dict = Depends(get_current_user)):
    coll = ROLE_COLLECTIONS.get(current_user['role'])
    full = await db[coll].find_one({"id": current_user['id']})
    if not verify_password(data.get("old_password",""), full.get("password_hash","")):
        raise HTTPException(status_code=400, detail="Current password incorrect")
    await db[coll].update_one({"id": current_user['id']}, {"$set": {"password_hash": hash_password(data["new_password"])}})
    return {"message": "Password changed"}

# ==================== LEAD ROUTES ====================
@api_router.get("/leads")
async def get_leads(status: Optional[str] = None, assigned_to: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    query = {}
    if current_user['role'] == 'telecaller': query['assigned_to'] = current_user['id']
    elif assigned_to: query['assigned_to'] = assigned_to
    if status: query['status'] = status
    return {"leads": await db.leads.find(query, {"_id": 0}).sort("created_at", -1).to_list(500)}

@api_router.get("/leads/today-calls")
async def get_todays_calls(current_user: dict = Depends(get_current_user)):
    today = date.today().isoformat()
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    query = {"assigned_to": current_user['id'], "$or": [
        {"status": "new"}, {"next_follow_up_date": {"$lte": today, "$ne": ""}},
        {"next_relationship_date": {"$lte": today, "$ne": ""}},
        {"next_repeat_order_date": {"$lte": today, "$ne": ""}},
        {"status": "not_interested", "next_follow_up_date": {"$lte": today, "$ne": ""}},
    ]}
    leads = await db.leads.find(query, {"_id": 0}).sort("created_at", -1).to_list(200)
    motivations = [
        "Every 'no' is one step closer to a 'yes'! Keep pushing!",
        "The best salespeople hear 'no' 7 times before getting a 'yes'.",
        "Today's rejection is tomorrow's conversion. Follow up with confidence!",
        "Offer something new — a sample, a discount, a success story. Change the angle!",
        "Persistence is the key. This customer just needs the right moment.",
        "Remember: they said no to the offer, not to you. Try again differently!",
    ]
    import random
    for l in leads:
        l['call_type'] = 'new'
        if l.get('next_repeat_order_date') and l['next_repeat_order_date'] <= today and l.get('last_order_date'):
            l['call_type'] = 'repeat_order'
            l['call_label'] = 'REPEAT CUSTOMER'
        elif l.get('next_relationship_date') and l['next_relationship_date'] <= today:
            l['call_type'] = 'relationship'
            l['call_label'] = 'RELATIONSHIP CALL'
        elif l.get('next_follow_up_date') and l['next_follow_up_date'] <= today:
            l['call_type'] = 'follow_up'
            l['call_label'] = 'FOLLOW UP'
        if l.get('status') == 'not_interested':
            l['call_type'] = 'not_interested_followup'
            l['call_label'] = 'RE-ENGAGE'
            l['motivation'] = random.choice(motivations)
    return {"leads": leads}

@api_router.get("/leads/follow-ups")
async def get_follow_up_leads(current_user: dict = Depends(get_current_user)):
    """Get repeat order + relationship leads for agents (self or managed agents/telecallers)"""
    today = date.today().isoformat()
    role = current_user['role']
    if role == 'agent':
        user_ids = [current_user['id']]
    elif role == 'district_manager':
        # Get all agents under this DM
        agents = await db.agents.find({}, {"_id": 0, "id": 1}).to_list(200)
        user_ids = [a['id'] for a in agents]
    elif role == 'sales_manager':
        # Get all telecallers
        tcs = await db.telecallers.find({}, {"_id": 0, "id": 1}).to_list(200)
        user_ids = [t['id'] for t in tcs]
    elif role in ['admin']:
        user_ids = None  # All
    else:
        raise HTTPException(status_code=403)
    query = {"$or": [
        {"next_repeat_order_date": {"$ne": "", "$exists": True}},
        {"next_relationship_date": {"$ne": "", "$exists": True}}
    ]}
    if user_ids is not None:
        query["assigned_to"] = {"$in": user_ids}
    leads = await db.leads.find(query, {"_id": 0}).sort("next_repeat_order_date", 1).to_list(500)
    repeat_leads = [l for l in leads if l.get('next_repeat_order_date') and l['next_repeat_order_date'] <= today]
    upcoming_repeat = [l for l in leads if l.get('next_repeat_order_date') and l['next_repeat_order_date'] > today]
    relationship_leads = [l for l in leads if l.get('next_relationship_date') and l['next_relationship_date'] <= today]
    upcoming_relationship = [l for l in leads if l.get('next_relationship_date') and l['next_relationship_date'] > today]
    return {
        "repeat_due": repeat_leads, "repeat_upcoming": upcoming_repeat[:20],
        "relationship_due": relationship_leads, "relationship_upcoming": upcoming_relationship[:20],
        "total_repeat": len(repeat_leads), "total_relationship": len(relationship_leads)
    }


@api_router.post("/leads")
async def create_lead(data: dict, background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
    phone = data.get("phone_number", "")
    if await db.leads.find_one({"phone_number": phone}):
        raise HTTPException(status_code=400, detail="Lead with this phone already exists")
    lead = {
        "id": f"lead-{uuid.uuid4().hex[:8]}", "phone_number": phone,
        "name": data.get("name", "Customer"), "source": data.get("source", "manual"),
        "status": "new", "assigned_to": data.get("assigned_to", current_user['id']),
        "product_interest": data.get("product_interest", "general"),
        "remarks": data.get("remarks", ""), "customer_remarks": "",
        "urgency": data.get("urgency", "medium"),
        "next_follow_up_date": data.get("next_follow_up_date", ""),
        "next_follow_up_time": data.get("next_follow_up_time", ""),
        "next_relationship_date": "", "next_repeat_order_date": "",
        "last_order_date": "", "call_logs": [],
        "created_by": current_user['id'],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    await db.leads.insert_one(lead)
    lead.pop("_id", None)
    return {"lead": lead, "message": "Lead created successfully"}

@api_router.get("/leads/{lead_id}")
async def get_lead(lead_id: str, current_user: dict = Depends(get_current_user)):
    lead = await db.leads.find_one({"id": lead_id}, {"_id": 0})
    if not lead: raise HTTPException(status_code=404, detail="Lead not found")
    orders = await db.orders.find({"lead_id": lead_id}, {"_id": 0}).sort("created_at", -1).to_list(50)
    return {"lead": lead, "orders": orders}

@api_router.put("/leads/{lead_id}")
async def update_lead(lead_id: str, data: dict, current_user: dict = Depends(get_current_user)):
    update_data = {k: v for k, v in data.items() if k not in ["id", "_id", "call_log"]}
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    # 15-minute mandatory callback rule for first contact
    if "call_log" in data and data.get("status") not in ["not_interested", "ordered", "delivered"]:
        callback_time = (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat()
        update_data["callback_by"] = callback_time
        update_data["callback_done"] = False
    if data.get("status") in ["ordered", "delivered", "not_interested"]:
        update_data["callback_by"] = ""
        update_data["callback_done"] = True
    if "call_log" in data:
        cl = data["call_log"]
        cl["logged_at"] = datetime.now(timezone.utc).isoformat()
        cl["logged_by"] = current_user['id']
        await db.leads.update_one({"id": lead_id}, {"$push": {"call_logs": cl}, "$set": update_data})
    else:
        await db.leads.update_one({"id": lead_id}, {"$set": update_data})
    if current_user['role'] == 'telecaller':
        await db.telecallers.update_one({"id": current_user['id']}, {"$inc": {"total_calls": 1}})
        if data.get("status") == "interested":
            await db.telecallers.update_one({"id": current_user['id']}, {"$inc": {"conversions": 1}})
    # Send follow-up email notification if time is set
    if data.get("next_follow_up_date") and data.get("next_follow_up_time") and SMTP_EMAIL and SMTP_PASSWORD:
        try:
            user_email = current_user.get('email','')
            lead = await db.leads.find_one({"id": lead_id}, {"_id": 0})
            msg = MIMEMultipart()
            msg['Subject'] = f"Follow-up Reminder: {lead.get('name','')}"
            msg['From'] = SMTP_EMAIL; msg['To'] = user_email
            body = f"Reminder: Follow up with {lead.get('name','')} ({lead.get('phone_number','')}) on {data['next_follow_up_date']} at {data['next_follow_up_time']}.\n\nNotes: {data.get('remarks','')}"
            msg.attach(MIMEText(body, 'plain'))
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as s:
                s.login(SMTP_EMAIL, SMTP_PASSWORD); s.send_message(msg)
        except Exception as e: logger.error(f"Follow-up email failed: {e}")
    lead = await db.leads.find_one({"id": lead_id}, {"_id": 0})
    return {"lead": lead, "message": "Lead updated"}

# ==================== ORDER ROUTES ====================
@api_router.get("/orders")
async def get_orders(status: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    query = {}
    if current_user['role'] in ['telecaller', 'agent']: query['created_by'] = current_user['id']
    if status: query['status'] = status
    return {"orders": await db.orders.find(query, {"_id": 0}).sort("created_at", -1).to_list(500)}

@api_router.get("/orders/pending")
async def get_pending_orders(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager', 'admin', 'sales_manager']:
        raise HTTPException(status_code=403, detail="Access denied")
    return {"orders": await db.orders.find({"status": "pending"}, {"_id": 0}).sort("created_at", -1).to_list(100)}

@api_router.post("/orders")
async def create_order(data: dict, background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
    order_id = f"ORD-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    order = {
        "id": order_id, "customer_name": data.get("customer_name", ""),
        "customer_phone": data.get("customer_phone", ""), "customer_address": data.get("customer_address", ""),
        "items": data.get("items", []), "total_amount": data.get("total_amount", 0),
        "payment_type": data.get("payment_type", "cod"),
        "payment_proof_url": data.get("payment_proof_url", ""), "payment_proof_path": data.get("payment_proof_path", ""),
        "status": "pending", "lead_id": data.get("lead_id", ""),
        "created_by": current_user['id'], "created_by_role": current_user['role'],
        "created_by_name": current_user.get('name', ''),
        "approved_by": None, "approved_at": None, "shipped_at": None, "delivered_at": None,
        "created_at": datetime.now(timezone.utc).isoformat(), "updated_at": datetime.now(timezone.utc).isoformat()
    }
    await db.orders.insert_one(order)
    order.pop("_id", None)
    if order['lead_id']:
        await db.leads.update_one({"id": order['lead_id']}, {"$set": {"status": "order_created", "updated_at": datetime.now(timezone.utc).isoformat()}})
    return {"order": order, "message": "Order created successfully"}

@api_router.put("/orders/{order_id}/approve")
async def approve_order(order_id: str, background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager', 'admin', 'sales_manager']:
        raise HTTPException(status_code=403, detail="Only managers can approve")
    order = await db.orders.find_one({"id": order_id}, {"_id": 0})
    if not order: raise HTTPException(status_code=404, detail="Order not found")
    if order['status'] != 'pending': raise HTTPException(status_code=400, detail="Not pending")
    now = datetime.now(timezone.utc).isoformat()
    await db.orders.update_one({"id": order_id}, {"$set": {"status": "confirmed", "approved_by": current_user['id'], "approved_at": now, "updated_at": now}})
    await log_audit("approve_order", "order", order_id, current_user['id'], current_user.get('name',''), f"Approved order Rs.{order['total_amount']}")
    if order.get('lead_id'):
        today = date.today()
        await db.leads.update_one({"id": order['lead_id']}, {"$set": {
            "status": "converted", "last_order_date": today.isoformat(),
            "next_relationship_date": (today + timedelta(days=15)).isoformat(),
            "next_repeat_order_date": (today + timedelta(days=35)).isoformat(),
            "updated_at": now
        }})
    return {"message": "Order approved - ready to ship"}

@api_router.put("/orders/{order_id}/ship")
async def ship_order(order_id: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager', 'admin', 'sales_manager', 'hr_manager']:
        raise HTTPException(status_code=403)
    order = await db.orders.find_one({"id": order_id}, {"_id": 0})
    if not order: raise HTTPException(status_code=404)
    if order['status'] != 'confirmed': raise HTTPException(status_code=400, detail="Order must be confirmed first")
    now = datetime.now(timezone.utc).isoformat()
    await db.orders.update_one({"id": order_id}, {"$set": {"status": "shipped", "shipped_at": now, "updated_at": now}})
    await log_audit("ship_order", "order", order_id, current_user['id'], current_user.get('name',''), f"Shipped order Rs.{order['total_amount']}")
    return {"message": "Order marked as shipped"}

@api_router.put("/orders/{order_id}/deliver")
async def deliver_order(order_id: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Only admin can mark delivered")
    order = await db.orders.find_one({"id": order_id}, {"_id": 0})
    if not order: raise HTTPException(status_code=404)
    if order['status'] != 'shipped': raise HTTPException(status_code=400, detail="Order must be shipped first")
    now = datetime.now(timezone.utc).isoformat()
    await db.orders.update_one({"id": order_id}, {"$set": {"status": "delivered", "delivered_at": now, "updated_at": now}})
    await log_audit("deliver_order", "order", order_id, current_user['id'], current_user.get('name',''), f"Delivered order Rs.{order['total_amount']}")
    # Credit commission on delivery
    cr = order['created_by_role']
    rates = COMMISSION_RATES.copy()
    cfg = await db.app_config.find_one({"key": "commission_rates"}, {"_id": 0})
    if cfg and cfg.get("rates"): rates.update(cfg["rates"])
    pct = rates.get(cr, 0)
    amt = round(order['total_amount'] * pct / 100, 2)
    if amt > 0:
        comm = {"id": f"comm-{uuid.uuid4().hex[:8]}", "user_id": order['created_by'], "user_role": cr,
                "user_name": order.get('created_by_name',''), "order_id": order_id,
                "order_amount": order['total_amount'], "commission_percentage": pct,
                "commission_amount": amt, "status": "pending", "created_at": now, "paid_at": None, "paid_via": None, "notes": ""}
        await db.commissions.insert_one(comm)
        coll_map = {"telecaller": "telecallers", "agent": "agents", "district_manager": "managers", "sales_manager": "sales_managers"}
        if cr in coll_map: await db[coll_map[cr]].update_one({"id": order['created_by']}, {"$inc": {"commission_earned": amt}})
    # Record revenue in finance ledger
    pay_method = "cash" if order.get('payment_type') == "cod" else "bank"
    await record_transaction("credit", "order_revenue", order['total_amount'], f"Order {order_id} delivered - {order['customer_name']}", reference_id=order_id, method=pay_method, created_by=current_user['id'])
    return {"message": "Order delivered - commission credited"}

@api_router.put("/orders/{order_id}/reject")
async def reject_order(order_id: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager', 'admin', 'sales_manager']:
        raise HTTPException(status_code=403, detail="Access denied")
    await db.orders.update_one({"id": order_id}, {"$set": {"status": "rejected", "rejected_reason": data.get("reason",""), "updated_at": datetime.now(timezone.utc).isoformat()}})
    return {"message": "Order rejected"}

# ==================== PRODUCT / REGION / COMMISSION ====================
@api_router.get("/products")
async def get_products(current_user: dict = Depends(get_current_user)):
    return {"products": await db.products.find({}, {"_id": 0}).to_list(100)}

@api_router.post("/products")
async def create_product(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager','admin','sales_manager']: raise HTTPException(status_code=403)
    p = {"id": f"prod-{uuid.uuid4().hex[:6]}", "name": data.get("name",""), "category": data.get("category","general"),
         "price": data.get("price",0), "description": data.get("description",""), "stock": data.get("stock",0),
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.products.insert_one(p); p.pop("_id",None)
    return {"product": p, "message": "Product created"}

@api_router.put("/products/{pid}")
async def update_product(pid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager','admin','sales_manager']: raise HTTPException(status_code=403)
    u = {k:v for k,v in data.items() if k not in ["id","_id"]}
    await db.products.update_one({"id": pid}, {"$set": u})
    return {"product": await db.products.find_one({"id": pid}, {"_id": 0}), "message": "Updated"}

@api_router.delete("/products/{pid}")
async def delete_product(pid: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager','admin','sales_manager']: raise HTTPException(status_code=403)
    await db.products.delete_one({"id": pid}); return {"message": "Deleted"}

@api_router.get("/regions")
async def get_regions(current_user: dict = Depends(get_current_user)):
    return {"regions": await db.regions.find({}, {"_id": 0}).to_list(100)}

@api_router.get("/dm/my-districts")
async def get_my_districts(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager','admin']: raise HTTPException(status_code=403)
    mgr = await db.managers.find_one({"id": current_user['id']}, {"_id": 0})
    assigned = mgr.get("assigned_districts", []) if mgr else []
    # Get regions for these districts
    regions = []
    for d in assigned:
        district_regions = await db.regions.find({"district": d}, {"_id": 0}).to_list(50)
        regions.extend(district_regions)
    return {"districts": assigned, "regions": regions}

@api_router.post("/regions")
async def create_region(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager','admin']: raise HTTPException(status_code=403)
    r = {"id": f"reg-{uuid.uuid4().hex[:6]}", "name": data.get("name",""), "district": data.get("district",""),
         "state": data.get("state","Kerala"), "pincode": data.get("pincode",""),
         "areas": data.get("areas",[]), "localities": data.get("localities",[]),
         "manager_id": data.get("manager_id",""), "created_at": datetime.now(timezone.utc).isoformat()}
    await db.regions.insert_one(r); r.pop("_id",None)
    return {"region": r, "message": "Region created"}

@api_router.put("/regions/{rid}")
async def update_region(rid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager','admin']: raise HTTPException(status_code=403)
    u = {k:v for k,v in data.items() if k not in ["id","_id"]}
    await db.regions.update_one({"id": rid}, {"$set": u})
    return {"region": await db.regions.find_one({"id": rid}, {"_id": 0})}

@api_router.get("/commissions/my")
async def get_my_commissions(current_user: dict = Depends(get_current_user)):
    comms = await db.commissions.find({"user_id": current_user['id']}, {"_id": 0}).sort("created_at", -1).to_list(100)
    p = sum(c['commission_amount'] for c in comms if c['status']=='pending')
    a = sum(c['commission_amount'] for c in comms if c['status']=='approved')
    pd = sum(c['commission_amount'] for c in comms if c['status']=='paid')
    return {"commissions": comms, "summary": {"total_pending": round(p,2), "total_approved": round(a,2), "total_paid": round(pd,2), "total_earned": round(p+a+pd,2)}}

@api_router.get("/commissions/all")
async def get_all_commissions(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager','admin','sales_manager','finance_manager']: raise HTTPException(status_code=403)
    return {"commissions": await db.commissions.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)}

@api_router.put("/commissions/{cid}/pay")
async def mark_paid(cid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager','admin','sales_manager']: raise HTTPException(status_code=403)
    await db.commissions.update_one({"id": cid}, {"$set": {"status": "paid", "paid_at": datetime.now(timezone.utc).isoformat(), "paid_via": data.get("paid_via","bank_transfer"), "notes": data.get("notes","")}})
    await log_audit("pay_commission", "commission", cid, current_user['id'], current_user.get('name',''), "Commission paid")
    comm = await db.commissions.find_one({"id": cid}, {"_id": 0})
    if comm:
        pay_method = "cash" if data.get("paid_via") == "cash" else "bank"
        await record_transaction("debit", "commission_payout", comm['commission_amount'], f"Commission paid to {comm.get('user_name','')} for {comm.get('order_id','')}", reference_id=cid, method=pay_method, created_by=current_user['id'])
    return {"message": "Paid"}

# ==================== USER MANAGEMENT ====================
@api_router.get("/telecallers")
async def get_telecallers(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager','admin','sales_manager']: raise HTTPException(status_code=403)
    return {"telecallers": await db.telecallers.find({}, {"_id": 0, "password_hash": 0}).to_list(100)}

@api_router.get("/managers")
async def get_managers(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    return {"managers": await db.managers.find({}, {"_id": 0, "password_hash": 0}).to_list(100)}

@api_router.get("/sales-managers")
async def get_sales_managers(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    return {"sales_managers": await db.sales_managers.find({}, {"_id": 0, "password_hash": 0}).to_list(100)}

@api_router.get("/agents")
async def get_agents(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager','admin','sales_manager']: raise HTTPException(status_code=403)
    agents = await db.agents.find({}, {"_id": 0, "password_hash": 0}).to_list(100)
    today = date.today().isoformat()
    week_ago = (date.today() - timedelta(days=7)).isoformat()
    for a in agents:
        orders = await db.orders.find({"created_by": a['id']}, {"_id": 0}).to_list(500)
        a['total_orders'] = len([o for o in orders if o.get('status') in ['confirmed','shipped','delivered']])
        a['total_sales_amount'] = sum(o.get('total_amount',0) for o in orders if o.get('status') in ['confirmed','shipped','delivered'])
        a['sales_today'] = sum(o.get('total_amount',0) for o in orders if o.get('created_at','')[:10]==today and o.get('status') in ['confirmed','shipped','delivered'])
        a['sales_7days'] = sum(o.get('total_amount',0) for o in orders if o.get('created_at','')[:10]>=week_ago and o.get('status') in ['confirmed','shipped','delivered'])
        comms = await db.commissions.find({"user_id": a['id']}, {"_id": 0}).to_list(100)
        a['commission_total'] = round(sum(c.get('commission_amount',0) for c in comms), 2)
        a['commission_pending'] = round(sum(c.get('commission_amount',0) for c in comms if c['status']=='pending'), 2)
        call_logs = await db.agent_call_logs.find({"agent_id": a['id']}, {"_id": 0}).sort("created_at", -1).to_list(10)
        a['call_logs'] = call_logs
    return {"agents": agents}

# ==================== AGENT CALL LOGS (DM → Agent calls) ====================
@api_router.post("/agents/{aid}/call-log")
async def log_agent_call(aid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['district_manager','admin','sales_manager']: raise HTTPException(status_code=403)
    log = {"id": f"acl-{uuid.uuid4().hex[:8]}", "agent_id": aid,
           "caller_id": current_user['id'], "caller_name": current_user.get('name',''),
           "details": data.get("details",""), "call_date": datetime.now(timezone.utc).isoformat()[:10],
           "created_at": datetime.now(timezone.utc).isoformat()}
    await db.agent_call_logs.insert_one(log); log.pop("_id", None)
    return {"call_log": log}

@api_router.get("/agents/{aid}/call-logs")
async def get_agent_call_logs(aid: str, current_user: dict = Depends(get_current_user)):
    return {"call_logs": await db.agent_call_logs.find({"agent_id": aid}, {"_id": 0}).sort("created_at", -1).to_list(50)}

# ==================== UNIFIED CALL LOG SHEET (HR/SM/DM/Admin) ====================
@api_router.get("/call-logs/all")
async def get_all_call_logs(month: str = "", year: str = "", current_user: dict = Depends(get_current_user)):
    role = current_user['role']
    if role not in ['admin','hr_manager','sales_manager','district_manager']:
        raise HTTPException(status_code=403)
    date_filter = {}
    if month and year:
        date_filter = {"$regex": f"^{year}-{month.zfill(2)}"}
    logs = []
    # Agent call logs (DM/SM/Admin)
    if role in ['admin','district_manager','hr_manager','sales_manager']:
        q = {"call_date": date_filter} if date_filter else {}
        ag_logs = await db.agent_call_logs.find(q, {"_id": 0}).sort("created_at", -1).to_list(500)
        for l in ag_logs:
            l['source'] = 'agent_call'
            l['type'] = 'Agent Call'
        logs.extend(ag_logs)
    # In-house telecaller call logs (HR/Admin/SM)
    if role in ['admin','hr_manager','sales_manager']:
        q2 = {}
        if date_filter: q2 = {"created_at": date_filter}
        ih_logs = await db.inhouse_call_logs.find(q2, {"_id": 0}).sort("created_at", -1).to_list(500)
        for l in ih_logs:
            l['source'] = 'inhouse_call'
            l['type'] = 'In-House Call'
        logs.extend(ih_logs)
    # HR call logs (Admin/HR)
    if role in ['admin','hr_manager']:
        q3 = {}
        if month and year: q3["call_date"] = {"$regex": f"^{year}-{month.zfill(2)}"}
        hr_logs = await db.hr_call_logs.find(q3, {"_id": 0}).sort("created_at", -1).to_list(500)
        for l in hr_logs:
            l['source'] = 'hr_call'
            l['type'] = 'HR Call'
            l['details'] = l.get('notes','') or l.get('next_action','')
            l['status'] = l.get('outcome','')
        logs.extend(hr_logs)
    # Telecaller call logs from leads (any role above)
    leads_q = {}
    leads = await db.leads.find({"call_logs": {"$exists": True, "$ne": []}}, {"_id": 0, "id": 1, "name": 1, "phone_number": 1, "assigned_to": 1, "assigned_to_name": 1, "call_logs": 1}).to_list(500)
    for ld in leads:
        for cl in (ld.get('call_logs') or []):
            cd = cl.get('created_at','') or cl.get('date','')
            if date_filter and not (cd[:7] == f"{year}-{month.zfill(2)}"): continue
            logs.append({
                "id": f"tcl-{ld['id']}-{cd[:19]}",
                "source": "telecaller_call",
                "type": "Telecaller Call",
                "contact_name": ld.get('name',''),
                "phone": ld.get('phone_number',''),
                "caller_name": ld.get('assigned_to_name',''),
                "details": cl.get('remarks','') or cl.get('notes',''),
                "status": cl.get('status',''),
                "created_at": cd,
                "call_date": cd[:10] if cd else ''
            })
    # Sort by created_at desc
    logs.sort(key=lambda x: x.get('created_at',''), reverse=True)
    return {"call_logs": logs[:1000]}

# ==================== CUSTOMER HISTORY (Lead Detail) ====================
@api_router.get("/leads/{lead_id}/history")
async def get_lead_history(lead_id: str, current_user: dict = Depends(get_current_user)):
    lead = await db.leads.find_one({"id": lead_id}, {"_id": 0})
    if not lead: raise HTTPException(status_code=404)
    orders = await db.orders.find({"lead_id": lead_id}, {"_id": 0}).sort("created_at", -1).to_list(50)
    return {"lead": lead, "orders": orders, "call_logs": lead.get("call_logs", [])}

# ==================== FUND REQUEST → EXPENSE AUTO ====================

@api_router.get("/hr-managers")
async def get_hr_managers(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','hr_manager']: raise HTTPException(status_code=403)
    return {"hr_managers": await db.hr_managers.find({}, {"_id": 0, "password_hash": 0}).to_list(100)}

@api_router.get("/social-media-managers")
async def get_social_media_managers(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    return {"social_media_managers": await db.social_media_managers.find({}, {"_id": 0, "password_hash": 0}).to_list(100)}

@api_router.get("/inhouse-telecallers")
async def get_inhouse_telecallers(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','social_media_manager']: raise HTTPException(status_code=403)
    return {"inhouse_telecallers": await db.inhouse_telecallers.find({}, {"_id": 0, "password_hash": 0}).to_list(100)}

@api_router.get("/content-strategists")
async def get_content_strategists(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','social_media_manager']: raise HTTPException(status_code=403)
    return {"content_strategists": await db.content_strategists.find({}, {"_id": 0, "password_hash": 0}).to_list(100)}

@api_router.get("/all-users")
async def get_all_users(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager', 'social_media_manager', 'finance_manager', 'district_manager', 'sales_manager']: raise HTTPException(status_code=403)
    all_users = []
    for coll_name, role in AUTH_COLLECTIONS.items():
        users = await db[coll_name].find({}, {"_id": 0, "password_hash": 0}).to_list(100)
        for u in users:
            u['role'] = role
            u['collection'] = coll_name
        all_users.extend(users)
    return {"users": all_users}

@api_router.get("/hr-team")
async def get_hr_team(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','sales_manager','hr_manager']: raise HTTPException(status_code=403)
    return {"hr_team": await db.hr_team.find({}, {"_id": 0}).to_list(100)}

def _create_user_factory(coll_name, id_prefix, default_pw, extra_fields=None):
    async def create_user(data: dict, background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
        email = data.get("email","").lower()
        if await db[coll_name].find_one({"email": email}): raise HTTPException(status_code=400, detail="Email exists")
        pw = data.get("password", default_pw)
        u = {"id": f"{id_prefix}-{uuid.uuid4().hex[:6]}", "email": email, "name": data.get("name",""),
             "password_hash": hash_password(pw), "salary": data.get("salary", 0),
             "created_at": datetime.now(timezone.utc).isoformat()}
        if extra_fields:
            for k,v in extra_fields.items(): u[k] = data.get(k, v)
        await db[coll_name].insert_one(u); u.pop("_id",None); u.pop("password_hash",None)
        # If this email was previously tombstoned, clear the tombstone (user is being re-added intentionally)
        await db.deleted_seed_emails.delete_one({"email": email})
        # Send welcome email
        if SMTP_EMAIL and SMTP_PASSWORD:
            try:
                msg = MIMEMultipart()
                msg['Subject'] = f"Welcome to Celesta Glow - Your Login Details"
                msg['From'] = SMTP_EMAIL; msg['To'] = email
                body = f"Hi {data.get('name','')},\n\nWelcome to Celesta Glow CRM!\n\nYour login details:\nEmail: {email}\nPassword: {pw}\n\nPlease login and change your password.\n\nBest regards,\nCelesta Glow Team"
                msg.attach(MIMEText(body, 'plain'))
                with smtplib.SMTP_SSL('smtp.gmail.com', 465) as s:
                    s.login(SMTP_EMAIL, SMTP_PASSWORD); s.send_message(msg)
            except Exception as e: logger.error(f"Welcome email failed: {e}")
        return {"user": u, "message": f"{coll_name} created"}
    return create_user

api_router.add_api_route("/telecallers", _create_user_factory("telecallers","tc","tc123",{"status":"active","commission_earned":0,"total_calls":0,"conversions":0,"language":""}), methods=["POST"])
api_router.add_api_route("/agents", _create_user_factory("agents","agent","agent123",{"district":"","area":"","region_id":"","phone":"","status":"active","inventory":{},"commission_earned":0,"total_sales":0}), methods=["POST"])
api_router.add_api_route("/managers", _create_user_factory("managers","mgr","mgr123",{"region_id":"","commission_earned":0,"assigned_districts":[]}), methods=["POST"])
api_router.add_api_route("/sales-managers", _create_user_factory("sales_managers","sm","sm123",{"commission_earned":0}), methods=["POST"])
api_router.add_api_route("/finance-managers", _create_user_factory("finance_managers","fin","fin123",{}), methods=["POST"])
api_router.add_api_route("/hr-managers", _create_user_factory("hr_managers","hr","hr123",{}), methods=["POST"])
api_router.add_api_route("/social-media-managers", _create_user_factory("social_media_managers","smm","social123",{}), methods=["POST"])
api_router.add_api_route("/inhouse-telecallers", _create_user_factory("inhouse_telecallers","iht","ih123",{"total_contacted":0,"total_followups":0}), methods=["POST"])
api_router.add_api_route("/content-strategists", _create_user_factory("content_strategists","cs","cs123",{}), methods=["POST"])
api_router.add_api_route("/content-developers", _create_user_factory("content_developers","cd","cd123",{}), methods=["POST"])
api_router.add_api_route("/assistant-sales-managers", _create_user_factory("assistant_sales_managers","asm","asm123",{"commission_earned":0,"managed_by":""}), methods=["POST"])
api_router.add_api_route("/assistant-district-managers", _create_user_factory("assistant_district_managers","adm","adm123",{"commission_earned":0,"managed_by":"","district":""}), methods=["POST"])
api_router.add_api_route("/inventory-managers", _create_user_factory("inventory_managers","inv","inv123",{}), methods=["POST"])
api_router.add_api_route("/digital-marketing-managers", _create_user_factory("digital_marketing_managers","dmm","dm123",{}), methods=["POST"])

@api_router.post("/hr-team")
async def create_hr_member(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','sales_manager','hr_manager']: raise HTTPException(status_code=403)
    m = {"id": f"hr-{uuid.uuid4().hex[:6]}", "name": data.get("name",""), "role_title": data.get("role_title",""),
         "email": data.get("email",""), "phone": data.get("phone",""), "department": data.get("department",""),
         "salary": data.get("salary",0), "created_at": datetime.now(timezone.utc).isoformat()}
    await db.hr_team.insert_one(m); m.pop("_id",None)
    return {"member": m, "message": "HR team member added"}

@api_router.put("/users/{user_id}/update")
async def update_user(user_id: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','district_manager','sales_manager','hr_manager','assistant_district_manager','assistant_sales_manager']: raise HTTPException(status_code=403)
    for coll in ROLE_COLLECTIONS.values():
        u = await db[coll].find_one({"id": user_id})
        if u:
            upd = {k:v for k,v in data.items() if k not in ["id","_id","password_hash"]}
            if "password" in data and data["password"]: upd["password_hash"] = hash_password(data["password"])
            await db[coll].update_one({"id": user_id}, {"$set": upd})
            await log_audit("update_user", coll, user_id, current_user['id'], current_user.get('name',''), f"Updated user fields: {list(upd.keys())}")
            return {"message": "User updated"}
    raise HTTPException(status_code=404, detail="User not found")

@api_router.put("/managers/{mid}/assign-districts")
async def assign_districts(mid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    districts = data.get("districts", [])
    await db.managers.update_one({"id": mid}, {"$set": {"assigned_districts": districts}})
    return {"message": f"Districts assigned: {', '.join(districts)}"}

# ==================== FUND REQUESTS ====================
@api_router.post("/fund-requests")
async def create_fund_request(data: dict, current_user: dict = Depends(get_current_user)):
    fr = {"id": f"fr-{uuid.uuid4().hex[:8]}", "requested_by": current_user['id'],
          "requested_by_name": current_user.get('name',''), "requested_by_role": current_user['role'],
          "amount": data.get("amount",0), "reason": data.get("reason",""), "category": data.get("category","general"),
          "status": "pending", "approved_by": None, "payment_proof_path": "",
          "created_at": datetime.now(timezone.utc).isoformat(), "updated_at": datetime.now(timezone.utc).isoformat()}
    await db.fund_requests.insert_one(fr); fr.pop("_id",None)
    return {"fund_request": fr, "message": "Fund request submitted"}

@api_router.get("/fund-requests")
async def get_fund_requests(current_user: dict = Depends(get_current_user)):
    q = {}
    if current_user['role'] in ['telecaller','agent']: q['requested_by'] = current_user['id']
    return {"fund_requests": await db.fund_requests.find(q, {"_id": 0}).sort("created_at", -1).to_list(200)}

@api_router.put("/fund-requests/{frid}/approve")
async def approve_fund_request(frid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','district_manager','sales_manager','finance_manager']: raise HTTPException(status_code=403)
    debit_from = data.get("debit_from", "bank")
    status = data.get("status","approved")
    await db.fund_requests.update_one({"id": frid}, {"$set": {"status": status, "approved_by": current_user['id'], "debit_from": debit_from, "updated_at": datetime.now(timezone.utc).isoformat()}})
    if status == "approved":
        fr = await db.fund_requests.find_one({"id": frid}, {"_id": 0})
        if fr:
            # Auto-add to expenses sheet
            exp = {"id": f"exp-{uuid.uuid4().hex[:8]}", "title": f"Fund: {fr.get('reason','')}", "amount": fr['amount'],
                   "category": fr.get('category','general'), "description": f"Auto from fund request by {fr.get('requested_by_name','')}",
                   "status": "approved", "debit_from": debit_from, "proof_path": "",
                   "created_by": fr.get('requested_by',''), "created_by_name": fr.get('requested_by_name',''),
                   "approved_by": current_user['id'], "created_at": datetime.now(timezone.utc).isoformat()}
            await db.expenses.insert_one(exp)
            await record_transaction("debit", "fund_disbursement", fr['amount'], f"Fund to {fr.get('requested_by_name','')} - {fr.get('reason','')}", reference_id=frid, method=debit_from, created_by=current_user['id'])
    return {"message": "Fund request updated"}

@api_router.put("/fund-requests/{frid}/complete")
async def complete_fund_request(frid: str, data: dict, current_user: dict = Depends(get_current_user)):
    await db.fund_requests.update_one({"id": frid}, {"$set": {"status": "completed", "payment_proof_path": data.get("payment_proof_path",""), "updated_at": datetime.now(timezone.utc).isoformat()}})
    return {"message": "Fund request completed"}

# ==================== EXPENSES ====================
@api_router.post("/expenses")
async def create_expense(data: dict, current_user: dict = Depends(get_current_user)):
    e = {"id": f"exp-{uuid.uuid4().hex[:8]}", "title": data.get("title",""), "amount": data.get("amount",0),
         "category": data.get("category","general"), "description": data.get("description",""),
         "proof_path": data.get("proof_path",""), "created_by": current_user['id'],
         "created_by_name": current_user.get('name',''), "status": "pending",
         "approved_by": None, "created_at": datetime.now(timezone.utc).isoformat()}
    await db.expenses.insert_one(e); e.pop("_id",None)
    return {"expense": e, "message": "Expense created"}

@api_router.get("/expenses")
async def get_expenses(current_user: dict = Depends(get_current_user)):
    return {"expenses": await db.expenses.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)}

@api_router.put("/expenses/{eid}/approve")
async def approve_expense(eid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','finance_manager']: raise HTTPException(status_code=403)
    debit_from = data.get("debit_from", "bank")
    await db.expenses.update_one({"id": eid}, {"$set": {"status": data.get("status","approved"), "approved_by": current_user['id'], "debit_from": debit_from}})
    if data.get("status") == "approved":
        exp = await db.expenses.find_one({"id": eid}, {"_id": 0})
        if exp:
            await record_transaction("debit", "expense", exp['amount'], f"Expense: {exp['title']} ({exp['category']})", reference_id=eid, method=debit_from, created_by=current_user['id'])
    return {"message": "Expense updated"}

DELETE_PASSWORD = "XYCDF6F@123"
wrong_password_attempts = {}

async def check_delete_password(password, current_user):
    """Check password with 2-attempt lockout + email notification"""
    uid = current_user['id']
    if password == DELETE_PASSWORD:
        wrong_password_attempts.pop(uid, None)
        return True
    wrong_password_attempts[uid] = wrong_password_attempts.get(uid, 0) + 1
    if wrong_password_attempts[uid] >= 2:
        # Send alert email
        try:
            msg = MIMEMultipart()
            msg['Subject'] = f"SECURITY ALERT: Wrong delete password by {current_user.get('name','')}"
            msg['From'] = SMTP_EMAIL; msg['To'] = "admin@celestaglow.com"
            body = f"User {current_user.get('name','')} ({current_user.get('email','')}) entered wrong delete password {wrong_password_attempts[uid]} times.\n\nTime: {datetime.now(timezone.utc).isoformat()}"
            msg.attach(MIMEText(body, 'plain'))
            if SMTP_EMAIL and SMTP_PASSWORD:
                with smtplib.SMTP_SSL('smtp.gmail.com', 465) as s:
                    s.login(SMTP_EMAIL, SMTP_PASSWORD); s.send_message(msg)
        except Exception as e: logger.error(f"Alert email failed: {e}")
        wrong_password_attempts[uid] = 0
    raise HTTPException(status_code=403, detail=f"Wrong password ({wrong_password_attempts.get(uid,0)} attempt{'s' if wrong_password_attempts.get(uid,0)!=1 else ''})")

@api_router.delete("/expenses/{eid}")
async def delete_expense(eid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    await check_delete_password(data.get("password",""), current_user)
    exp = await db.expenses.find_one({"id": eid}, {"_id": 0})
    if not exp: raise HTTPException(status_code=404)
    if exp.get("status") == "approved":
        method = exp.get("debit_from", "bank")
        await record_transaction("credit", "expense_reversal", exp['amount'], f"Reversed expense: {exp['title']}", reference_id=eid, method=method, created_by=current_user['id'])
    await db.expenses.delete_one({"id": eid})
    return {"message": "Expense deleted and balance restored"}

# ==================== PAYROLL ====================
@api_router.post("/payroll")
async def create_payroll(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','finance_manager','hr_manager']: raise HTTPException(status_code=403)
    pr = {"id": f"pay-{uuid.uuid4().hex[:8]}", "user_id": data.get("user_id",""), "user_name": data.get("user_name",""),
          "user_role": data.get("user_role",""), "month": data.get("month",""), "year": data.get("year",""),
          "basic_salary": data.get("basic_salary",0), "incentive": data.get("incentive",0), "bonus": data.get("bonus",0),
          "deductions": data.get("deductions",0), "advance_deductions": data.get("advance_deductions",0),
          "commission": data.get("commission",0),
          "working_days": data.get("working_days", 0), "total_working_days": data.get("total_working_days", 30),
          "net_salary": data.get("basic_salary",0) + data.get("incentive",0) + data.get("bonus",0) + data.get("commission",0) - data.get("deductions",0) - data.get("advance_deductions",0),
          "status": "pending", "paid_at": None, "proof_path": "",
          "created_at": datetime.now(timezone.utc).isoformat()}
    await db.payroll.insert_one(pr); pr.pop("_id",None)
    return {"payroll": pr, "message": "Payroll record created"}

@api_router.get("/payroll")
async def get_payroll(current_user: dict = Depends(get_current_user)):
    q = {}
    if current_user['role'] in ['telecaller','agent']: q['user_id'] = current_user['id']
    return {"payroll": await db.payroll.find(q, {"_id": 0}).sort("created_at", -1).to_list(200)}

@api_router.put("/payroll/{pid}/process")
async def process_payroll(pid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','finance_manager']: raise HTTPException(status_code=403)
    await db.payroll.update_one({"id": pid}, {"$set": {"status": "processed", "paid_at": datetime.now(timezone.utc).isoformat(), "proof_path": data.get("proof_path","")}})
    pr = await db.payroll.find_one({"id": pid}, {"_id": 0})
    if pr:
        await record_transaction("debit", "salary", pr.get('net_salary', 0), f"Salary: {pr.get('user_name','')} ({pr.get('month','')}/{pr.get('year','')})", reference_id=pid, method="bank", created_by=current_user['id'])
    return {"message": "Payroll processed"}

# ==================== TASKS ====================
@api_router.post("/tasks")
async def create_task(data: dict, current_user: dict = Depends(get_current_user)):
    t = {"id": f"task-{uuid.uuid4().hex[:8]}", "title": data.get("title",""), "description": data.get("description",""),
         "assigned_to": data.get("assigned_to",""), "assigned_to_name": data.get("assigned_to_name",""),
         "assigned_to_role": data.get("assigned_to_role",""), "priority": data.get("priority","medium"),
         "due_date": data.get("due_date",""), "status": "pending",
         "created_by": current_user['id'], "created_by_name": current_user.get('name',''),
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.tasks.insert_one(t); t.pop("_id",None)
    return {"task": t, "message": "Task created"}

@api_router.get("/tasks")
async def get_tasks(current_user: dict = Depends(get_current_user)):
    q = {}
    if current_user['role'] in ['telecaller','agent']: q['assigned_to'] = current_user['id']
    return {"tasks": await db.tasks.find(q, {"_id": 0}).sort("created_at", -1).to_list(200)}

@api_router.put("/tasks/{tid}")
async def update_task(tid: str, data: dict, current_user: dict = Depends(get_current_user)):
    u = {k:v for k,v in data.items() if k not in ["id","_id"]}
    await db.tasks.update_one({"id": tid}, {"$set": u})
    return {"message": "Task updated"}

# ==================== INSTRUCTIONS ====================
@api_router.post("/instructions")
async def create_instruction(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','sales_manager','district_manager']: raise HTTPException(status_code=403)
    i = {"id": f"inst-{uuid.uuid4().hex[:8]}", "title": data.get("title",""), "content": data.get("content",""),
         "category": data.get("category","general"), "target_role": data.get("target_role","telecaller"),
         "created_by": current_user['id'], "created_by_name": current_user.get('name',''),
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.instructions.insert_one(i); i.pop("_id",None)
    return {"instruction": i, "message": "Instruction created"}

@api_router.get("/instructions")
async def get_instructions(current_user: dict = Depends(get_current_user)):
    q = {}
    if current_user['role'] in ['telecaller','agent']: q['target_role'] = current_user['role']
    return {"instructions": await db.instructions.find(q, {"_id": 0}).sort("created_at", -1).to_list(100)}

# ==================== CONTENT / CONTACTS / INVESTMENTS ====================
@api_router.post("/content")
async def create_content(data: dict, current_user: dict = Depends(get_current_user)):
    c = {"id": f"cnt-{uuid.uuid4().hex[:8]}", "title": data.get("title",""), "type": data.get("type",""),
         "platform": data.get("platform",""), "status": data.get("status","draft"),
         "assigned_to": data.get("assigned_to",""), "budget": data.get("budget",0),
         "created_by": current_user['id'], "created_at": datetime.now(timezone.utc).isoformat()}
    await db.content_tracker.insert_one(c); c.pop("_id",None)
    return {"content": c}

@api_router.get("/content")
async def get_content(current_user: dict = Depends(get_current_user)):
    return {"content": await db.content_tracker.find({}, {"_id": 0}).sort("created_at", -1).to_list(200)}

@api_router.post("/contacts")
async def create_contact(data: dict, current_user: dict = Depends(get_current_user)):
    c = {"id": f"con-{uuid.uuid4().hex[:8]}", "name": data.get("name",""), "phone": data.get("phone",""),
         "email": data.get("email",""), "type": data.get("type","influencer"),
         "notes": data.get("notes",""), "last_contact_date": data.get("last_contact_date",""),
         "created_by": current_user['id'], "created_at": datetime.now(timezone.utc).isoformat()}
    await db.contacts.insert_one(c); c.pop("_id",None)
    return {"contact": c}

@api_router.get("/contacts")
async def get_contacts(current_user: dict = Depends(get_current_user)):
    return {"contacts": await db.contacts.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)}

@api_router.put("/contacts/{cid}")
async def update_contact(cid: str, data: dict, current_user: dict = Depends(get_current_user)):
    u = {k:v for k,v in data.items() if k not in ["id","_id"]}
    await db.contacts.update_one({"id": cid}, {"$set": u})
    return {"message": "Contact updated"}

@api_router.post("/investments")
async def create_investment(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','finance_manager']: raise HTTPException(status_code=403)
    i = {"id": f"inv-{uuid.uuid4().hex[:8]}", "title": data.get("title",""), "amount": data.get("amount",0),
         "source": data.get("source",""), "partner_type": data.get("partner_type","main"),
         "date": data.get("date",""), "notes": data.get("notes",""),
         "created_by": current_user['id'], "created_at": datetime.now(timezone.utc).isoformat()}
    await db.investments.insert_one(i); i.pop("_id",None)
    await record_transaction("credit", "investment", data.get("amount",0), f"Investment: {data.get('title','')} from {data.get('source','')} ({data.get('partner_type','main')} partner)", reference_id=i["id"], method="bank", created_by=current_user['id'])
    return {"investment": i}

@api_router.get("/investments")
async def get_investments(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','finance_manager']: raise HTTPException(status_code=403)
    return {"investments": await db.investments.find({}, {"_id": 0}).sort("created_at", -1).to_list(200)}

@api_router.delete("/investments/{iid}")
async def delete_investment(iid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    await check_delete_password(data.get("password",""), current_user)
    inv = await db.investments.find_one({"id": iid}, {"_id": 0})
    if not inv: raise HTTPException(status_code=404)
    await record_transaction("debit", "investment_reversal", inv['amount'], f"Reversed investment: {inv['title']}", reference_id=iid, method="bank", created_by=current_user['id'])
    await db.investments.delete_one({"id": iid})
    return {"message": "Investment deleted and balance adjusted"}

# ==================== CASH ASSIGNMENT TO EMPLOYEES ====================
@api_router.get("/finance/cash-holders")
async def get_cash_holders(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','finance_manager']: raise HTTPException(status_code=403)
    return {"holders": await db.cash_holders.find({}, {"_id": 0}).to_list(100)}

@api_router.post("/finance/assign-cash")
async def assign_cash(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','finance_manager']: raise HTTPException(status_code=403)
    user_id = data.get("user_id",""); amount = data.get("amount",0); user_name = data.get("user_name","")
    if amount <= 0: raise HTTPException(status_code=400)
    await db.cash_holders.update_one({"user_id": user_id}, {"$inc": {"amount": amount}, "$set": {"user_name": user_name, "updated_at": datetime.now(timezone.utc).isoformat()}}, upsert=True)
    await record_transaction("debit", "cash_to_employee", amount, f"Cash given to {user_name}", method="cash", created_by=current_user['id'])
    return {"message": f"Rs.{amount} assigned to {user_name}"}

@api_router.post("/finance/return-cash")
async def return_cash(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','finance_manager']: raise HTTPException(status_code=403)
    user_id = data.get("user_id",""); amount = data.get("amount",0); user_name = data.get("user_name","")
    if amount <= 0: raise HTTPException(status_code=400)
    await db.cash_holders.update_one({"user_id": user_id}, {"$inc": {"amount": -amount}, "$set": {"updated_at": datetime.now(timezone.utc).isoformat()}})
    await record_transaction("credit", "cash_from_employee", amount, f"Cash returned by {user_name}", method="cash", created_by=current_user['id'])
    return {"message": f"Rs.{amount} returned by {user_name}"}

# ==================== DASHBOARD STATS ====================
@api_router.get("/dashboard/stats")
async def get_dashboard_stats(current_user: dict = Depends(get_current_user)):
    role = current_user['role']
    stats = {}
    if role == 'telecaller':
        today = date.today().isoformat()
        uid = current_user['id']
        stats = {
            "today_calls": await db.leads.count_documents({"assigned_to": uid, "$or": [{"next_follow_up_date": today},{"status":"new"},{"next_relationship_date":today},{"next_repeat_order_date":today}]}),
            "total_leads": await db.leads.count_documents({"assigned_to": uid}),
            "interested": await db.leads.count_documents({"assigned_to": uid, "status": "interested"}),
            "follow_ups": await db.leads.count_documents({"assigned_to": uid, "next_follow_up_date": today}),
            "repeat_orders": await db.leads.count_documents({"assigned_to": uid, "next_repeat_order_date": today}),
            "relationship_calls": await db.leads.count_documents({"assigned_to": uid, "next_relationship_date": today}),
            "my_orders": await db.orders.count_documents({"created_by": uid}),
            "pending_tasks": await db.tasks.count_documents({"assigned_to": uid, "status": "pending"})
        }
    elif role in ['district_manager','sales_manager']:
        confirmed = await db.orders.find({"status":"confirmed"},{"_id":0,"total_amount":1}).to_list(1000)
        stats = {
            "total_orders": await db.orders.count_documents({}),
            "pending_orders": await db.orders.count_documents({"status":"pending"}),
            "active_agents": await db.agents.count_documents({"status":"active"}),
            "total_leads": await db.leads.count_documents({}),
            "total_revenue": round(sum(o.get("total_amount",0) for o in confirmed),2),
            "telecaller_count": await db.telecallers.count_documents({}),
            "pending_fund_requests": await db.fund_requests.count_documents({"status":"pending"})
        }
    elif role == 'agent':
        uid = current_user['id']
        today = date.today().isoformat()
        my_dlv = await db.orders.find({"created_by":uid,"status":"delivered"},{"_id":0,"total_amount":1}).to_list(500)
        comms = await db.commissions.find({"user_id":uid},{"_id":0,"commission_amount":1}).to_list(100)
        stats = {
            "total_sales": round(sum(o.get("total_amount",0) for o in my_dlv),2),
            "total_commission": round(sum(c.get("commission_amount",0) for c in comms),2),
            "total_orders": await db.orders.count_documents({"created_by": uid}),
            "repeat_visits": await db.leads.count_documents({"assigned_to": uid, "next_repeat_order_date": today}),
            "pending_tasks": await db.tasks.count_documents({"assigned_to": uid, "status": "pending"})
        }
    elif role == 'admin':
        delivered = await db.orders.find({"status":"delivered"},{"_id":0,"total_amount":1}).to_list(1000)
        total_expenses = await db.expenses.find({},{"_id":0,"amount":1}).to_list(1000)
        total_investments = await db.investments.find({},{"_id":0,"amount":1}).to_list(500)
        stats = {
            "total_leads": await db.leads.count_documents({}),
            "total_orders": await db.orders.count_documents({}),
            "total_revenue": round(sum(o.get("total_amount",0) for o in delivered),2),
            "telecaller_count": await db.telecallers.count_documents({}),
            "manager_count": await db.managers.count_documents({}),
            "agent_count": await db.agents.count_documents({}),
            "pending_orders": await db.orders.count_documents({"status":"pending"}),
            "pending_fund_requests": await db.fund_requests.count_documents({"status":"pending"}),
            "total_expenses": round(sum(e.get("amount",0) for e in total_expenses),2),
            "total_investment": round(sum(i.get("amount",0) for i in total_investments),2),
            "pending_expenses": await db.expenses.count_documents({"status":"pending"})
        }
    elif role == 'finance_manager':
        total_expenses = await db.expenses.find({},{"_id":0,"amount":1,"status":1}).to_list(1000)
        total_investments = await db.investments.find({},{"_id":0,"amount":1}).to_list(500)
        stats = {
            "total_expenses": round(sum(e.get("amount",0) for e in total_expenses),2),
            "pending_expenses": len([e for e in total_expenses if e.get("status")=="pending"]),
            "approved_expenses": round(sum(e['amount'] for e in total_expenses if e.get("status")=="approved"),2),
            "total_investment": round(sum(i.get("amount",0) for i in total_investments),2),
            "pending_payroll": await db.payroll.count_documents({"status":"pending"})
        }
    return {"stats": stats}

# ==================== FILE UPLOAD ====================
@api_router.post("/upload/payment-proof")
async def upload_payment_proof(file: UploadFile = File(...), current_user: dict = Depends(get_current_user)):
    if file.content_type not in ["image/jpeg","image/png","image/webp"]:
        raise HTTPException(status_code=400, detail="Invalid file type")
    contents = await file.read()
    if len(contents) > 5*1024*1024: raise HTTPException(status_code=400, detail="Max 5MB")
    ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    path = f"{APP_NAME}/proofs/{current_user['id']}/{uuid.uuid4()}.{ext}"
    try:
        result = put_object(path, contents, file.content_type)
        ref = {"id": str(uuid.uuid4()), "storage_path": result.get("path",path), "original_filename": file.filename,
               "content_type": file.content_type, "size": len(contents), "uploaded_by": current_user['id'],
               "created_at": datetime.now(timezone.utc).isoformat()}
        await db.files.insert_one(ref)
        return {"path": result.get("path",path), "filename": file.filename, "file_id": ref["id"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@api_router.get("/files/{file_path:path}")
async def download_file(file_path: str, current_user: dict = Depends(get_current_user)):
    try:
        data, ct = get_object(file_path)
        return Response(content=data, media_type=ct)
    except: raise HTTPException(status_code=404, detail="File not found")

# ==================== AI ====================
@api_router.post("/ai/parse-lead")
async def parse_lead_ai(data: dict, current_user: dict = Depends(get_current_user)):
    message = data.get("message","")
    if not message: raise HTTPException(status_code=400, detail="Message required")
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        chat = LlmChat(api_key=EMERGENT_LLM_KEY, session_id=f"parse-{uuid.uuid4().hex[:8]}",
            system_message="You are an AI for Celesta Glow, a Kerala beauty company. Parse customer messages and return ONLY valid JSON: {\"customer_name\":\"name or Customer\",\"product_interest\":\"sunscreen|facewash|bodylotion|general\",\"inquiry_summary\":\"brief summary\",\"urgency\":\"high|medium|low\",\"suggested_response\":\"friendly reply max 160 chars\"}"
        ).with_model("gemini","gemini-2.5-flash")
        resp = await chat.send_message(UserMessage(text=f"Parse:\n\n{message}"))
        text = resp.strip()
        for prefix in ["```json","```"]:
            if text.startswith(prefix): text = text[len(prefix):]
        if text.endswith("```"): text = text[:-3]
        return {"parsed": json.loads(text.strip())}
    except Exception as e:
        return {"parsed": {"customer_name":"Customer","product_interest":"general","inquiry_summary":message[:100],"urgency":"medium","suggested_response":"Thank you for contacting Celesta Glow!"}, "error": str(e)}

@api_router.post("/ai/generate-localities")
async def generate_localities(data: dict, current_user: dict = Depends(get_current_user)):
    district = data.get("district","")
    if not district: raise HTTPException(status_code=400, detail="District required")
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        chat = LlmChat(api_key=EMERGENT_LLM_KEY, session_id=f"loc-{uuid.uuid4().hex[:8]}",
            system_message="You are a geography expert for Kerala, India. Generate locality/area names for districts. Return ONLY a JSON array of strings."
        ).with_model("gemini","gemini-2.5-flash")
        resp = await chat.send_message(UserMessage(text=f"Generate 15-20 locality names for {district} district in Kerala, India. Include major residential areas, commercial hubs, and neighborhoods. Return as JSON array of strings."))
        text = resp.strip()
        for prefix in ["```json","```"]:
            if text.startswith(prefix): text = text[len(prefix):]
        if text.endswith("```"): text = text[:-3]
        return {"localities": json.loads(text.strip())}
    except Exception as e:
        return {"localities": [f"{district} Area 1",f"{district} Area 2",f"{district} Area 3"], "error": str(e)}

# ==================== AUDIT LOG ====================
async def log_audit(action, entity_type, entity_id, changed_by, changed_by_name, details=""):
    await db.audit_logs.insert_one({"id": f"audit-{uuid.uuid4().hex[:8]}", "action": action, "entity_type": entity_type, "entity_id": entity_id, "changed_by": changed_by, "changed_by_name": changed_by_name, "details": details, "timestamp": datetime.now(timezone.utc).isoformat()})

@api_router.get("/audit-logs")
async def get_audit_logs(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    return {"audit_logs": await db.audit_logs.find({}, {"_id": 0}).sort("timestamp", -1).to_list(500)}

# ==================== STATES ====================
@api_router.post("/states")
async def create_state(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    s = {"id": f"state-{uuid.uuid4().hex[:6]}", "name": data.get("name",""), "districts": data.get("districts",[]), "created_at": datetime.now(timezone.utc).isoformat()}
    await db.states.insert_one(s); s.pop("_id",None)
    await log_audit("create", "state", s["id"], current_user['id'], current_user.get('name',''), f"Created state: {s['name']}")
    return {"state": s, "message": "State created"}

@api_router.get("/states")
async def get_states(current_user: dict = Depends(get_current_user)):
    return {"states": await db.states.find({}, {"_id": 0}).to_list(100)}

@api_router.put("/states/{sid}")
async def update_state(sid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    u = {k:v for k,v in data.items() if k not in ["id","_id"]}
    await db.states.update_one({"id": sid}, {"$set": u})
    await log_audit("update", "state", sid, current_user['id'], current_user.get('name',''), f"Updated state")
    return {"state": await db.states.find_one({"id": sid}, {"_id": 0})}

# ==================== LEAVES ====================
@api_router.post("/leaves")
async def create_leave(data: dict, current_user: dict = Depends(get_current_user)):
    l = {"id": f"leave-{uuid.uuid4().hex[:8]}", "user_id": current_user['id'], "user_name": current_user.get('name',''), "user_role": current_user['role'],
         "type": data.get("type","casual"), "start_date": data.get("start_date",""), "end_date": data.get("end_date",""),
         "reason": data.get("reason",""), "status": "pending", "approved_by": None,
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.leaves.insert_one(l); l.pop("_id",None)
    return {"leave": l, "message": "Leave request submitted"}

@api_router.get("/leaves")
async def get_leaves(current_user: dict = Depends(get_current_user)):
    q = {}
    if current_user['role'] not in ['admin','hr_manager']: q['user_id'] = current_user['id']
    return {"leaves": await db.leaves.find(q, {"_id": 0}).sort("created_at", -1).to_list(200)}

@api_router.put("/leaves/{lid}/approve")
async def approve_leave(lid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','hr_manager']: raise HTTPException(status_code=403)
    await db.leaves.update_one({"id": lid}, {"$set": {"status": data.get("status","approved"), "approved_by": current_user['id']}})
    await log_audit("approve_leave", "leave", lid, current_user['id'], current_user.get('name',''), data.get("status","approved"))
    return {"message": "Leave updated"}

# ==================== COMPLAINTS ====================
@api_router.post("/complaints")
async def create_complaint(data: dict, current_user: dict = Depends(get_current_user)):
    c = {"id": f"comp-{uuid.uuid4().hex[:8]}", "user_id": current_user['id'], "user_name": current_user.get('name',''), "user_role": current_user['role'],
         "subject": data.get("subject",""), "description": data.get("description",""), "category": data.get("category","general"),
         "status": "open", "resolution": "", "handled_by": None,
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.complaints.insert_one(c); c.pop("_id",None)
    return {"complaint": c}

@api_router.get("/complaints")
async def get_complaints(current_user: dict = Depends(get_current_user)):
    q = {}
    if current_user['role'] not in ['admin','hr_manager']: q['user_id'] = current_user['id']
    return {"complaints": await db.complaints.find(q, {"_id": 0}).sort("created_at", -1).to_list(200)}

@api_router.put("/complaints/{cid}")
async def update_complaint(cid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','hr_manager']: raise HTTPException(status_code=403)
    u = {k:v for k,v in data.items() if k not in ["id","_id"]}
    u["handled_by"] = current_user['id']
    await db.complaints.update_one({"id": cid}, {"$set": u})
    await log_audit("handle_complaint", "complaint", cid, current_user['id'], current_user.get('name',''), data.get("status",""))
    return {"message": "Complaint updated"}

# ==================== INFLUENCERS ====================
@api_router.post("/influencers")
async def create_influencer(data: dict, current_user: dict = Depends(get_current_user)):
    inf = {"id": f"inf-{uuid.uuid4().hex[:8]}", "name": data.get("name",""), "platform": data.get("platform","instagram"),
           "followers": data.get("followers",0), "phone": data.get("phone",""), "email": data.get("email",""),
           "status": "new", "contact_logs": [], "product_requests": [],
           "remuneration": data.get("remuneration",0), "assigned_to": data.get("assigned_to", current_user['id']),
           "created_by": current_user['id'], "created_at": datetime.now(timezone.utc).isoformat()}
    await db.influencers.insert_one(inf); inf.pop("_id",None)
    return {"influencer": inf}

@api_router.get("/influencers")
async def get_influencers(current_user: dict = Depends(get_current_user)):
    q = {}
    if current_user['role'] == 'inhouse_telecaller': q['assigned_to'] = current_user['id']
    return {"influencers": await db.influencers.find(q, {"_id": 0}).sort("created_at", -1).to_list(500)}

@api_router.put("/influencers/{iid}")
async def update_influencer(iid: str, data: dict, current_user: dict = Depends(get_current_user)):
    u = {k:v for k,v in data.items() if k not in ["id","_id","contact_log","product_request"]}
    ops = {"$set": u}
    if "contact_log" in data:
        cl = data["contact_log"]
        cl["logged_at"] = datetime.now(timezone.utc).isoformat()
        cl["logged_by"] = current_user['id']
        ops["$push"] = {"contact_logs": cl}
        await db.inhouse_telecallers.update_one({"id": current_user['id']}, {"$inc": {"total_contacted": 1}})
    if "product_request" in data:
        pr = data["product_request"]
        pr["requested_at"] = datetime.now(timezone.utc).isoformat()
        pr["status"] = "requested"
        if "$push" in ops: ops["$push"]["product_requests"] = pr
        else: ops["$push"] = {"product_requests": pr}
    await db.influencers.update_one({"id": iid}, ops)
    return {"influencer": await db.influencers.find_one({"id": iid}, {"_id": 0})}

@api_router.put("/influencers/{iid}/dispatch")
async def dispatch_to_influencer(iid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['social_media_manager','admin']: raise HTTPException(status_code=403)
    inf = await db.influencers.find_one({"id": iid}, {"_id": 0})
    if not inf: raise HTTPException(status_code=404)
    prs = inf.get("product_requests",[])
    for i, pr in enumerate(prs):
        if pr.get("status") == "requested":
            prs[i]["status"] = "dispatched"
            prs[i]["dispatched_by"] = current_user['id']
            prs[i]["dispatched_at"] = datetime.now(timezone.utc).isoformat()
    await db.influencers.update_one({"id": iid}, {"$set": {"product_requests": prs, "status": "product_sent"}})
    if inf.get("remuneration", 0) > 0:
        await db.expenses.insert_one({"id": f"exp-{uuid.uuid4().hex[:8]}", "title": f"Influencer: {inf['name']}", "amount": inf['remuneration'],
             "category": "influencer_remuneration", "description": f"Remuneration for {inf['name']}", "proof_path": "",
             "created_by": current_user['id'], "created_by_name": current_user.get('name',''), "status": "pending",
             "approved_by": None, "created_at": datetime.now(timezone.utc).isoformat()})
    return {"message": "Product dispatched"}

# ==================== CONTENT PILLARS & BRIEFS ====================
@api_router.post("/content-pillars")
async def create_pillar(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['social_media_manager','admin']: raise HTTPException(status_code=403)
    p = {"id": f"pillar-{uuid.uuid4().hex[:6]}", "name": data.get("name",""), "description": data.get("description",""),
         "target_count": data.get("target_count",0), "completed_count": 0,
         "created_by": current_user['id'], "created_at": datetime.now(timezone.utc).isoformat()}
    await db.content_pillars.insert_one(p); p.pop("_id",None)
    return {"pillar": p}

@api_router.get("/content-pillars")
async def get_pillars(current_user: dict = Depends(get_current_user)):
    return {"pillars": await db.content_pillars.find({}, {"_id": 0}).to_list(100)}

@api_router.post("/content-briefs")
async def create_brief(data: dict, current_user: dict = Depends(get_current_user)):
    b = {"id": f"brief-{uuid.uuid4().hex[:8]}", "pillar_id": data.get("pillar_id",""), "pillar_name": data.get("pillar_name",""),
         "title": data.get("title",""), "description": data.get("description",""),
         "content_type": data.get("content_type","video"), "assigned_to": data.get("assigned_to",""),
         "assigned_to_name": data.get("assigned_to_name",""),
         "status": "pending", "script": "", "delivery_link": "", "due_date": data.get("due_date",""),
         "created_by": current_user['id'], "created_by_name": current_user.get('name',''),
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.content_briefs.insert_one(b); b.pop("_id",None)
    return {"brief": b}

@api_router.get("/content-briefs")
async def get_briefs(current_user: dict = Depends(get_current_user)):
    q = {}
    if current_user['role'] == 'content_strategist': q['assigned_to'] = current_user['id']
    return {"briefs": await db.content_briefs.find(q, {"_id": 0}).sort("created_at", -1).to_list(200)}

@api_router.put("/content-briefs/{bid}")
async def update_brief(bid: str, data: dict, current_user: dict = Depends(get_current_user)):
    u = {k:v for k,v in data.items() if k not in ["id","_id"]}
    await db.content_briefs.update_one({"id": bid}, {"$set": u})
    if data.get("status") == "completed":
        brief = await db.content_briefs.find_one({"id": bid}, {"_id": 0})
        if brief and brief.get("pillar_id"):
            await db.content_pillars.update_one({"id": brief["pillar_id"]}, {"$inc": {"completed_count": 1}})
    return {"brief": await db.content_briefs.find_one({"id": bid}, {"_id": 0})}

# ==================== INHOUSE TELECALLER STATS ====================
@api_router.get("/influencer-stats")
async def get_influencer_stats(current_user: dict = Depends(get_current_user)):
    today = date.today().isoformat()
    q = {"assigned_to": current_user['id']} if current_user['role'] == 'inhouse_telecaller' else {}
    infs = await db.influencers.find(q, {"_id": 0}).to_list(500)
    today_contacted = sum(1 for i in infs for cl in i.get("contact_logs",[]) if cl.get("logged_at","")[:10] == today)
    pending_followups = sum(1 for i in infs if i.get("status") in ["follow_up","contacted"])
    products_sent = sum(1 for i in infs if i.get("status") == "product_sent")
    total_remuneration = sum(i.get("remuneration",0) for i in infs)
    return {"stats": {"total_influencers": len(infs), "today_contacted": today_contacted, "pending_followups": pending_followups, "products_sent": products_sent, "total_remuneration": total_remuneration}}

# ==================== UNIVERSAL TASK SYSTEM ====================
@api_router.post("/tasks")
async def create_task(data: dict, current_user: dict = Depends(get_current_user)):
    t = {"id": f"task-{uuid.uuid4().hex[:8]}", "title": data.get("title",""), "description": data.get("description",""),
         "priority": data.get("priority","medium"), "status": "pending", "phase": "pending",
         "assigned_to": data.get("assigned_to",""), "assigned_to_name": data.get("assigned_to_name",""),
         "assigned_to_role": data.get("assigned_to_role",""),
         "created_by": current_user['id'], "created_by_name": current_user.get('name',''), "created_by_role": current_user['role'],
         "due_date": data.get("due_date",""), "proof_url": "", "proof_type": "",
         "completion_notes": "", "completed_at": None,
         "created_at": datetime.now(timezone.utc).isoformat(), "updated_at": datetime.now(timezone.utc).isoformat()}
    await db.tasks.insert_one(t); t.pop("_id", None)
    return {"task": t}

@api_router.get("/tasks")
async def get_tasks(current_user: dict = Depends(get_current_user)):
    if current_user['role'] in ['admin','hr_manager','sales_manager','district_manager','social_media_manager']:
        tasks = await db.tasks.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
    else:
        tasks = await db.tasks.find({"$or": [{"assigned_to": current_user['id']}, {"created_by": current_user['id']}]}, {"_id": 0}).sort("created_at", -1).to_list(200)
    return {"tasks": tasks}

@api_router.put("/tasks/{tid}")
async def update_task(tid: str, data: dict, current_user: dict = Depends(get_current_user)):
    u = {}
    if "phase" in data: u["phase"] = data["phase"]
    if "status" in data: u["status"] = data["status"]
    if "proof_url" in data: u["proof_url"] = data["proof_url"]
    if "proof_type" in data: u["proof_type"] = data["proof_type"]
    if "completion_notes" in data: u["completion_notes"] = data["completion_notes"]
    if data.get("phase") == "completed":
        u["completed_at"] = datetime.now(timezone.utc).isoformat()
        u["status"] = "completed"
    u["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.tasks.update_one({"id": tid}, {"$set": u})
    return {"message": "Task updated"}

# ==================== SETTLEMENT CHARGE CONFIG ====================
@api_router.get("/config/settlement")
async def get_settlement_config(current_user: dict = Depends(get_current_user)):
    cfg = await db.app_config.find_one({"key": "settlement"}, {"_id": 0})
    if not cfg: cfg = {"key": "settlement", "type": "percentage", "value": 0}
    return {"settlement": cfg}

@api_router.put("/config/settlement")
async def set_settlement_config(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    await db.app_config.update_one({"key": "settlement"}, {"$set": {"type": data.get("type","percentage"), "value": data.get("value",0)}}, upsert=True)
    return {"message": "Settlement config updated"}

@api_router.get("/config/commission-rates")
async def get_commission_rates(current_user: dict = Depends(get_current_user)):
    cfg = await db.app_config.find_one({"key": "commission_rates"}, {"_id": 0})
    if not cfg: cfg = {"key": "commission_rates", "rates": COMMISSION_RATES}
    return {"config": cfg}

@api_router.put("/config/commission-rates")
async def set_commission_rates(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    rates = data.get("rates", {})
    await db.app_config.update_one({"key": "commission_rates"}, {"$set": {"rates": rates}}, upsert=True)
    global COMMISSION_RATES
    COMMISSION_RATES.update(rates)
    return {"message": "Commission rates updated"}

# ==================== COMBINED SHIP+DELIVER ====================
@api_router.put("/orders/{order_id}/ship-and-deliver")
async def ship_and_deliver(order_id: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    order = await db.orders.find_one({"id": order_id}, {"_id": 0})
    if not order: raise HTTPException(status_code=404)
    if order['status'] not in ['confirmed','pending']: raise HTTPException(status_code=400, detail=f"Order is {order['status']}")
    now = datetime.now(timezone.utc).isoformat()
    # Get settlement config
    settlement_cfg = await db.app_config.find_one({"key": "settlement"}, {"_id": 0}) or {"type": "percentage", "value": 0}
    settlement_amt = 0
    if settlement_cfg.get("value", 0) > 0:
        if settlement_cfg["type"] == "percentage":
            settlement_amt = round(order['total_amount'] * settlement_cfg["value"] / 100, 2)
        else:
            settlement_amt = settlement_cfg["value"]
    net_order = order['total_amount'] - settlement_amt
    await db.orders.update_one({"id": order_id}, {"$set": {
        "status": "delivered", "approved_by": current_user['id'], "approved_at": now,
        "shipped_at": now, "delivered_at": now, "settlement_charge": settlement_amt,
        "net_amount": net_order, "updated_at": now
    }})
    await log_audit("ship_deliver", "order", order_id, current_user['id'], current_user.get('name',''), f"Ship+Deliver Rs.{order['total_amount']}")
    # Credit commission
    cr = order['created_by_role']
    rates = COMMISSION_RATES.copy()
    cfg = await db.app_config.find_one({"key": "commission_rates"}, {"_id": 0})
    if cfg and cfg.get("rates"): rates.update(cfg["rates"])
    pct = rates.get(cr, 0)
    amt = round(order['total_amount'] * pct / 100, 2)
    if amt > 0:
        comm = {"id": f"comm-{uuid.uuid4().hex[:8]}", "user_id": order['created_by'], "user_role": cr,
                "user_name": order.get('created_by_name',''), "order_id": order_id,
                "order_amount": order['total_amount'], "commission_percentage": pct,
                "commission_amount": amt, "status": "pending", "created_at": now, "paid_at": None, "paid_via": None, "notes": ""}
        await db.commissions.insert_one(comm)
        coll_map = {"telecaller": "telecallers", "agent": "agents", "district_manager": "managers", "sales_manager": "sales_managers"}
        if cr in coll_map: await db[coll_map[cr]].update_one({"id": order['created_by']}, {"$inc": {"commission_earned": amt}})
    # Revenue in finance
    pay_method = "cash" if order.get('payment_type') == "cod" else "bank"
    await record_transaction("credit", "order_revenue", order['total_amount'], f"Order {order_id} - {order['customer_name']}", reference_id=order_id, method=pay_method, created_by=current_user['id'])
    if settlement_amt > 0:
        await record_transaction("debit", "settlement_charge", settlement_amt, f"Settlement for {order_id}", reference_id=order_id, method=pay_method, created_by=current_user['id'])
    # Update lead
    if order.get('lead_id'):
        today = date.today()
        await db.leads.update_one({"id": order['lead_id']}, {"$set": {
            "status": "converted", "last_order_date": today.isoformat(),
            "next_repeat_order_date": (today + timedelta(days=35)).isoformat(), "updated_at": now
        }})
    return {"message": "Order shipped & delivered. Commission credited."}

# ==================== SOCIAL MEDIA SALES TRACKING ====================
@api_router.get("/social-media/sales-stats")
async def get_social_sales(current_user: dict = Depends(get_current_user)):
    orders = await db.orders.find({"status": "delivered"}, {"_id": 0}).to_list(1000)
    total_orders = len(orders)
    total_amount = sum(o.get('total_amount', 0) for o in orders)
    total_pieces = sum(sum(i.get('quantity', 0) for i in o.get('items', [])) for o in orders)
    product_wise = {}
    for o in orders:
        for item in o.get('items', []):
            pn = item.get('product_name', 'Unknown')
            if pn not in product_wise: product_wise[pn] = {"quantity": 0, "revenue": 0}
            product_wise[pn]["quantity"] += item.get('quantity', 0)
            product_wise[pn]["revenue"] += item.get('price', 0) * item.get('quantity', 0)
    return {"total_orders": total_orders, "total_amount": total_amount, "total_pieces": total_pieces, "product_wise": product_wise}

# ==================== CONTENT BRIEF AUTO-FORWARD ====================
@api_router.post("/content-briefs")
async def create_content_brief(data: dict, current_user: dict = Depends(get_current_user)):
    brief = {"id": f"brief-{uuid.uuid4().hex[:8]}", "title": data.get("title",""), "description": data.get("description",""),
             "content_type": data.get("content_type","video"), "pillar_name": data.get("pillar_name",""),
             "script": data.get("script",""), "due_date": data.get("due_date",""),
             "needs_shoot": data.get("needs_shoot", False),
             "videographer_name": "", "editor_name": "", "production_notes": "",
             "raw_footage_link": "", "edited_link": "", "delivery_link": "",
             "status": "scripted" if data.get("script") else "pending",
             "created_by": current_user['id'], "created_by_name": current_user.get('name',''),
             "created_at": datetime.now(timezone.utc).isoformat(), "updated_at": datetime.now(timezone.utc).isoformat()}
    # Auto-forward to videographer+editor if script provided and needs shoot
    if data.get("script") and data.get("needs_shoot"):
        vid_name = data.get("videographer_name", "")
        ed_name = data.get("editor_name", "")
        if not vid_name:
            vid = await db.videographers.find_one({}, {"_id": 0})
            if vid: vid_name = vid.get("name", "")
        if not ed_name:
            ed = await db.editors.find_one({}, {"_id": 0})
            if ed: ed_name = ed.get("name", "")
        brief["videographer_name"] = vid_name
        brief["editor_name"] = ed_name
        brief["status"] = "in_production"
        brief["production_notes"] = data.get("production_notes", "Auto-forwarded with script")
    await db.content_briefs.insert_one(brief); brief.pop("_id", None)
    return {"brief": brief}

# ==================== IN-HOUSE TELECALLER CALL LOGS & GOALS ====================
@api_router.post("/inhouse/call-logs")
async def create_call_log(data: dict, current_user: dict = Depends(get_current_user)):
    log = {"id": f"cl-{uuid.uuid4().hex[:8]}", "user_id": current_user['id'], "user_name": current_user.get('name',''),
           "call_type": data.get("call_type","general"), "contact_name": data.get("contact_name",""),
           "contact_phone": data.get("contact_phone",""), "notes": data.get("notes",""),
           "status": data.get("status","completed"), "follow_up_date": data.get("follow_up_date",""),
           "created_at": datetime.now(timezone.utc).isoformat()}
    await db.inhouse_call_logs.insert_one(log); log.pop("_id",None)
    await db.inhouse_telecallers.update_one({"id": current_user['id']}, {"$inc": {"total_contacted": 1}})
    return {"call_log": log}

@api_router.get("/inhouse/call-logs")
async def get_call_logs(current_user: dict = Depends(get_current_user)):
    q = {} if current_user['role'] in ['admin','hr_manager','social_media_manager'] else {"user_id": current_user['id']}
    return {"call_logs": await db.inhouse_call_logs.find(q, {"_id": 0}).sort("created_at", -1).to_list(500)}

@api_router.post("/inhouse/daily-goals")
async def set_daily_goal(data: dict, current_user: dict = Depends(get_current_user)):
    today = date.today().isoformat()
    goal = {"id": f"goal-{uuid.uuid4().hex[:8]}", "user_id": current_user['id'], "date": today,
            "target_calls": data.get("target_calls", 0), "target_followups": data.get("target_followups", 0),
            "created_at": datetime.now(timezone.utc).isoformat()}
    await db.daily_goals.update_one({"user_id": current_user['id'], "date": today}, {"$set": goal}, upsert=True)
    return {"goal": goal}

@api_router.get("/inhouse/daily-goals")
async def get_daily_goals(current_user: dict = Depends(get_current_user)):
    q = {} if current_user['role'] in ['admin','hr_manager'] else {"user_id": current_user['id']}
    return {"goals": await db.daily_goals.find(q, {"_id": 0}).sort("date", -1).to_list(100)}

# ==================== REGION LOCALITY WITH AGENT ASSIGNMENT ====================
@api_router.post("/regions/{rid}/localities")
async def add_locality(rid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','district_manager']: raise HTTPException(status_code=403)
    name = data.get("name","")
    if not name: raise HTTPException(status_code=400, detail="Locality name required")
    locality = {"name": name, "type": data.get("type","village"), "agents": data.get("agents",[]), "sub_regions": data.get("sub_regions",[])}
    await db.regions.update_one({"id": rid}, {"$push": {"localities": locality}})
    return {"message": "Locality added"}

@api_router.put("/regions/{rid}/localities/{idx}")
async def update_locality(rid: str, idx: int, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','district_manager']: raise HTTPException(status_code=403)
    region = await db.regions.find_one({"id": rid}, {"_id": 0})
    if not region or idx >= len(region.get("localities",[])): raise HTTPException(status_code=404)
    locs = region["localities"]
    for k, v in data.items():
        if k != "_id": locs[idx][k] = v
    await db.regions.update_one({"id": rid}, {"$set": {"localities": locs}})
    return {"message": "Locality updated"}

@api_router.put("/regions/{rid}/localities/{idx}/assign-agent")
async def assign_agent_to_locality(rid: str, idx: int, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','district_manager']: raise HTTPException(status_code=403)
    agent_id = data.get("agent_id","")
    region = await db.regions.find_one({"id": rid}, {"_id": 0})
    if not region or idx >= len(region.get("localities",[])): raise HTTPException(status_code=404)
    locs = region["localities"]
    if "agents" not in locs[idx]: locs[idx]["agents"] = []
    if agent_id not in locs[idx]["agents"]: locs[idx]["agents"].append(agent_id)
    await db.regions.update_one({"id": rid}, {"$set": {"localities": locs}})
    return {"message": f"Agent assigned to {locs[idx]['name']}"}

@api_router.put("/regions/{rid}/localities/{idx}/remove-agent")
async def remove_agent_from_locality(rid: str, idx: int, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','district_manager']: raise HTTPException(status_code=403)
    agent_id = data.get("agent_id","")
    region = await db.regions.find_one({"id": rid}, {"_id": 0})
    if not region or idx >= len(region.get("localities",[])): raise HTTPException(status_code=404)
    locs = region["localities"]
    if "agents" in locs[idx] and agent_id in locs[idx]["agents"]: locs[idx]["agents"].remove(agent_id)
    await db.regions.update_one({"id": rid}, {"$set": {"localities": locs}})
    return {"message": "Agent removed"}

# ==================== HR EMPLOYEE DATA ====================
@api_router.get("/hr/employees")
async def get_all_employees(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','hr_manager']: raise HTTPException(status_code=403)
    employees = []
    for coll_name, role in AUTH_COLLECTIONS.items():
        if role == 'admin': continue
        users = await db[coll_name].find({}, {"_id": 0, "password_hash": 0}).to_list(100)
        for u in users:
            u['role'] = role
            # Get payroll info
            latest_payroll = await db.payroll.find_one({"user_id": u['id']}, {"_id": 0}, sort=[("created_at", -1)])
            u['latest_payroll'] = latest_payroll
            employees.append(u)
    return {"employees": employees}

# ==================== VIDEOGRAPHER/EDITOR ENDPOINTS ====================
@api_router.get("/production/my-briefs")
async def get_my_production_briefs(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['videographer','editor','content_strategist','social_media_manager','admin']: raise HTTPException(status_code=403)
    q = {}
    if current_user['role'] == 'videographer':
        q = {"videographer_name": current_user.get('name','')}
    elif current_user['role'] == 'editor':
        q = {"editor_name": current_user.get('name','')}
    briefs = await db.content_briefs.find(q, {"_id": 0}).sort("created_at", -1).to_list(200)
    return {"briefs": briefs}

@api_router.put("/production/briefs/{bid}/upload-link")
async def upload_production_link(bid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['videographer','editor','content_strategist']: raise HTTPException(status_code=403)
    update = {}
    if data.get("raw_footage_link"): update["raw_footage_link"] = data["raw_footage_link"]
    if data.get("edited_link"): update["edited_link"] = data["edited_link"]
    if data.get("delivery_link"): update["delivery_link"] = data["delivery_link"]
    if data.get("status"): update["status"] = data["status"]
    update["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.content_briefs.update_one({"id": bid}, {"$set": update})
    return {"message": "Updated"}

# ==================== FINANCE LEDGER ====================
async def record_transaction(txn_type, category, amount, description, reference_id="", method="bank", created_by="system"):
    """Records a financial transaction and updates balances"""
    txn = {"id": f"txn-{uuid.uuid4().hex[:8]}", "type": txn_type, "category": category,
           "amount": round(amount, 2), "description": description, "reference_id": reference_id,
           "method": method, "created_by": created_by, "created_at": datetime.now(timezone.utc).isoformat()}
    await db.finance_ledger.insert_one(txn)
    # Update balance
    bal = await db.finance_balance.find_one({"id": "main"}) or {"cash": 0, "bank": 0}
    if txn_type == "credit":
        if method == "cash": await db.finance_balance.update_one({"id": "main"}, {"$inc": {"cash": amount}}, upsert=True)
        else: await db.finance_balance.update_one({"id": "main"}, {"$inc": {"bank": amount}}, upsert=True)
    elif txn_type == "debit":
        if method == "cash": await db.finance_balance.update_one({"id": "main"}, {"$inc": {"cash": -amount}}, upsert=True)
        else: await db.finance_balance.update_one({"id": "main"}, {"$inc": {"bank": -amount}}, upsert=True)

@api_router.get("/finance/balance")
async def get_finance_balance(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','finance_manager']: raise HTTPException(status_code=403)
    bal = await db.finance_balance.find_one({"id": "main"}, {"_id": 0})
    if not bal:
        bal = {"id": "main", "cash": 0, "bank": 0}
        await db.finance_balance.insert_one(bal)
        bal.pop("_id", None)
    return {"balance": {"cash": round(bal.get("cash", 0), 2), "bank": round(bal.get("bank", 0), 2), "total": round(bal.get("cash", 0) + bal.get("bank", 0), 2)}}

@api_router.get("/finance/ledger")
async def get_finance_ledger(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','finance_manager']: raise HTTPException(status_code=403)
    return {"transactions": await db.finance_ledger.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)}

@api_router.delete("/finance/transaction/{tid}")
async def delete_transaction(tid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    await check_delete_password(data.get("password",""), current_user)
    txn = await db.finance_ledger.find_one({"id": tid}, {"_id": 0})
    if not txn: raise HTTPException(status_code=404)
    # Reverse the balance effect
    if txn['type'] == 'credit':
        if txn['method'] == 'cash': await db.finance_balance.update_one({"id": "main"}, {"$inc": {"cash": -txn['amount']}})
        else: await db.finance_balance.update_one({"id": "main"}, {"$inc": {"bank": -txn['amount']}})
    elif txn['type'] == 'debit':
        if txn['method'] == 'cash': await db.finance_balance.update_one({"id": "main"}, {"$inc": {"cash": txn['amount']}})
        else: await db.finance_balance.update_one({"id": "main"}, {"$inc": {"bank": txn['amount']}})
    await db.finance_ledger.delete_one({"id": tid})
    return {"message": "Transaction deleted and balance reversed"}

# ==================== INSTRUCTIONS SYSTEM ====================
@api_router.post("/instructions")
async def create_instruction(data: dict, current_user: dict = Depends(get_current_user)):
    instr = {"id": f"instr-{uuid.uuid4().hex[:8]}", "title": data.get("title",""),
             "content": data.get("content",""), "target_role": data.get("target_role","all"),
             "target_user_id": data.get("target_user_id",""),
             "priority": data.get("priority","normal"),
             "created_by": current_user['id'], "created_by_name": current_user.get('name',''),
             "created_at": datetime.now(timezone.utc).isoformat(), "read_by": []}
    await db.instructions.insert_one(instr); instr.pop("_id",None)
    return {"instruction": instr}

@api_router.get("/instructions")
async def get_instructions(current_user: dict = Depends(get_current_user)):
    if current_user['role'] in ['admin','sales_manager','district_manager']:
        instrs = await db.instructions.find({}, {"_id": 0}).sort("created_at", -1).to_list(200)
    else:
        instrs = await db.instructions.find({"$or": [{"target_role": {"$in": [current_user['role'], "all"]}}, {"target_user_id": current_user['id']}]}, {"_id": 0}).sort("created_at", -1).to_list(100)
    return {"instructions": instrs}

@api_router.post("/finance/reset")
async def reset_finance(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    if data.get("password") != "XYCDF6F@123": raise HTTPException(status_code=403, detail="Wrong password")
    await db.finance_balance.update_one({"id": "main"}, {"$set": {"cash": 0, "bank": 0}}, upsert=True)
    await db.finance_ledger.delete_many({})
    await db.cash_holders.delete_many({})
    return {"message": "Finance reset to zero"}


HARD_RESET_PASSWORD = "AMVPA2478F@123"
pending_hard_reset = {}  # {admin_id: {"requested_at": datetime, "execute_at": datetime}}
_hard_reset_attempts = {}  # {admin_id: {"count": int, "lock_until": datetime}}

def _check_hard_reset_password(pw: str, user_id: str):
    """Throttle brute-force on hard-reset password."""
    rec = _hard_reset_attempts.get(user_id, {"count": 0, "lock_until": None})
    now = datetime.now(timezone.utc)
    if rec.get("lock_until") and now < rec["lock_until"]:
        wait = int((rec["lock_until"] - now).total_seconds() / 60) + 1
        raise HTTPException(status_code=429, detail=f"Too many wrong attempts. Locked for {wait} more minute(s).")
    if pw != HARD_RESET_PASSWORD:
        rec["count"] = rec.get("count", 0) + 1
        if rec["count"] >= 3:
            rec["lock_until"] = now + timedelta(minutes=15)
            rec["count"] = 0
            _hard_reset_attempts[user_id] = rec
            raise HTTPException(status_code=429, detail="3 wrong attempts — locked for 15 minutes.")
        _hard_reset_attempts[user_id] = rec
        raise HTTPException(status_code=403, detail=f"Wrong password ({rec['count']}/3 attempts)")
    # success — reset counter
    _hard_reset_attempts.pop(user_id, None)

@api_router.post("/admin/hard-reset")
async def hard_reset(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403)
    _check_hard_reset_password(data.get("password", ""), current_user['id'])
    # Schedule 48hr reset
    now = datetime.now(timezone.utc)
    pending_hard_reset["pending"] = {"requested_at": now.isoformat(), "execute_at": (now + timedelta(hours=48)).isoformat(), "requested_by": current_user['id']}
    await log_audit("hard_reset_scheduled", "system", "all", current_user['id'], current_user.get('name', ''), "Hard reset scheduled (48h cooldown)")
    return {"message": "Hard reset scheduled. Will execute in 48 hours. Use cancel endpoint to abort.", "execute_at": (now + timedelta(hours=48)).isoformat()}

@api_router.get("/admin/hard-reset/status")
async def hard_reset_status(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403)
    p = pending_hard_reset.get("pending")
    if not p:
        return {"pending": False}
    return {"pending": True, **p}

@api_router.post("/admin/hard-reset/cancel")
async def cancel_hard_reset(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403)
    if "pending" in pending_hard_reset:
        del pending_hard_reset["pending"]
        return {"message": "Hard reset cancelled"}
    return {"message": "No pending reset"}

@api_router.post("/admin/hard-reset/execute")
async def execute_hard_reset(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403)
    _check_hard_reset_password(data.get("password", ""), current_user['id'])
    for coll in ["leads", "orders", "commissions", "expenses", "investments", "payroll",
                 "fund_requests", "tasks", "instructions", "audit_logs", "leaves", "complaints",
                 "finance_ledger", "cash_holders", "influencers", "content_briefs", "contacts",
                 "inhouse_call_logs", "daily_goals", "revenue_entries", "advances"]:
        await db[coll].delete_many({})
    await db.finance_balance.update_one({"id": "main"}, {"$set": {"cash": 0, "bank": 0}}, upsert=True)
    for coll_name in ROLE_COLLECTIONS.values():
        await db[coll_name].update_many({}, {"$set": {"commission_earned": 0, "total_sales": 0, "total_calls": 0, "conversions": 0, "total_contacted": 0, "total_followups": 0}})
    pending_hard_reset.pop("pending", None)
    await log_audit("hard_reset", "system", "all", current_user['id'], current_user.get('name', ''), "Full system data reset")
    return {"message": "All operational data cleared. Users and products preserved."}

@api_router.delete("/users/{uid}")
async def delete_user(uid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    await check_delete_password(data.get("password", ""), current_user)
    if uid.startswith("admin"):
        raise HTTPException(status_code=400, detail="Cannot delete admin accounts")
    deleted = False
    deleted_email = None
    for coll_name in ROLE_COLLECTIONS.values():
        existing = await db[coll_name].find_one({"id": uid}, {"_id": 0, "email": 1})
        if existing:
            deleted_email = (existing.get("email") or "").lower()
            await db[coll_name].delete_one({"id": uid})
            deleted = True
            break
    if not deleted:
        raise HTTPException(status_code=404, detail="User not found")
    # Tombstone — prevents re-seeding on next backend restart
    if deleted_email:
        await db.deleted_seed_emails.update_one(
            {"email": deleted_email},
            {"$set": {"email": deleted_email, "deleted_at": datetime.now(timezone.utc).isoformat(),
                      "deleted_by": current_user['id'], "deleted_by_name": current_user.get('name', '')}},
            upsert=True
        )
    await log_audit("delete_user", "user", uid, current_user['id'], current_user.get('name', ''), f"Deleted user {uid} ({deleted_email})")
    return {"message": f"User {uid} deleted"}


@api_router.post("/finance/transaction")
async def create_manual_transaction(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','finance_manager']: raise HTTPException(status_code=403)
    txn_type = data.get("type", "credit")
    amount = data.get("amount", 0)
    if amount <= 0: raise HTTPException(status_code=400, detail="Amount must be positive")
    await record_transaction(txn_type, data.get("category", "manual"), amount,
        data.get("description", "Manual entry"), method=data.get("method", "bank"), created_by=current_user['id'])
    return {"message": "Transaction recorded"}

@api_router.post("/finance/transfer")
async def transfer_funds(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','finance_manager']: raise HTTPException(status_code=403)
    amount = data.get("amount", 0)
    direction = data.get("direction", "cash_to_bank")
    if amount <= 0: raise HTTPException(status_code=400, detail="Amount must be positive")
    if direction == "cash_to_bank":
        await db.finance_balance.update_one({"id": "main"}, {"$inc": {"cash": -amount, "bank": amount}}, upsert=True)
        await record_transaction("transfer", "internal", amount, f"Cash to Bank transfer Rs.{amount}", method="transfer", created_by=current_user['id'])
    else:
        await db.finance_balance.update_one({"id": "main"}, {"$inc": {"cash": amount, "bank": -amount}}, upsert=True)
        await record_transaction("transfer", "internal", amount, f"Bank to Cash withdrawal Rs.{amount}", method="transfer", created_by=current_user['id'])
    return {"message": "Transfer complete"}

# ==================== ROOT ====================
@api_router.get("/")
async def api_root():
    return {"message": "Celesta Glow CRM API", "version": "3.0", "status": "online"}

@api_router.get("/health")
async def health():
    return {"status": "healthy"}

@api_router.post("/admin/clear-data")
async def clear_data(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    colls = data.get("collections", [])
    cleared = []
    for c in colls:
        if c in ["fund_requests","expenses","investments","audit_logs","orders","leads","commissions","payroll"]:
            await db[c].delete_many({})
            cleared.append(c)
    # Reset commission_earned on all user collections
    if "commissions" in colls:
        for uc in ["telecallers","agents","managers","sales_managers"]:
            await db[uc].update_many({}, {"$set": {"commission_earned": 0}})
    return {"message": f"Cleared: {', '.join(cleared)}"}

@api_router.get("/commissions/summary")
async def get_commission_summary(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','sales_manager','district_manager','finance_manager','hr_manager']: raise HTTPException(status_code=403)
    comms = await db.commissions.find({}, {"_id": 0}).sort("created_at", -1).to_list(2000)
    today = date.today()
    week_start = (today - timedelta(days=today.weekday())).isoformat()
    month_start = today.replace(day=1).isoformat()
    by_user = {}
    for c in comms:
        uid = c['user_id']
        if uid not in by_user:
            by_user[uid] = {"user_id": uid, "user_name": c.get('user_name',''), "user_role": c.get('user_role',''),
                            "total": 0, "weekly": 0, "monthly": 0, "pending": 0, "paid": 0, "orders": []}
        by_user[uid]["total"] += c['commission_amount']
        if c.get('created_at','')[:10] >= week_start: by_user[uid]["weekly"] += c['commission_amount']
        if c.get('created_at','')[:10] >= month_start: by_user[uid]["monthly"] += c['commission_amount']
        if c['status'] == 'pending': by_user[uid]["pending"] += c['commission_amount']
        if c['status'] == 'paid': by_user[uid]["paid"] += c['commission_amount']
        by_user[uid]["orders"].append({"order_id": c['order_id'], "amount": c['commission_amount'],
            "order_amount": c.get('order_amount',0), "date": c.get('created_at','')[:10], "status": c['status']})
    # Per-day breakdown
    daily = {}
    for c in comms:
        d = c.get('created_at','')[:10]
        if d not in daily: daily[d] = 0
        daily[d] += c['commission_amount']
    daily_list = [{"date": k, "amount": round(v,2)} for k,v in sorted(daily.items(), reverse=True)]
    today_total = round(sum(c['commission_amount'] for c in comms if c.get('created_at','')[:10] == today.isoformat()), 2)
    for v in by_user.values():
        v["total"] = round(v["total"], 2); v["weekly"] = round(v["weekly"], 2)
        v["monthly"] = round(v["monthly"], 2); v["pending"] = round(v["pending"], 2); v["paid"] = round(v["paid"], 2)
        # Per day for this user
        ud = {}
        for o in v["orders"]:
            d = o["date"]
            if d not in ud: ud[d] = 0
            ud[d] += o["amount"]
        v["daily"] = [{"date": k, "amount": round(val,2)} for k,val in sorted(ud.items(), reverse=True)]
    return {"agents": list(by_user.values()), "total_weekly": round(sum(v["weekly"] for v in by_user.values()),2), "total_monthly": round(sum(v["monthly"] for v in by_user.values()),2), "total_today": today_total, "daily_breakdown": daily_list[:30]}

@api_router.get("/ai/generate-districts/{state_name}")
async def generate_districts_for_state(state_name: str, current_user: dict = Depends(get_current_user)):
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        chat = LlmChat(api_key=EMERGENT_LLM_KEY, session_id=f"dist-{uuid.uuid4().hex[:8]}",
            system_message="You are a geography expert for India. Return ONLY a JSON array of district name strings for the given state. No explanations."
        ).with_model("gemini","gemini-2.5-flash")
        resp = await chat.send_message(UserMessage(text=f"List all districts of {state_name} state in India. Return as JSON array of strings."))
        text = resp.strip()
        for prefix in ["```json","```"]:
            if text.startswith(prefix): text = text[len(prefix):]
        if text.endswith("```"): text = text[:-3]
        return {"districts": json.loads(text.strip())}
    except Exception as e:
        return {"districts": [], "error": str(e)}

@api_router.get("/ai/generate-localities/{district_name}")
async def generate_localities_for_district(district_name: str, state_name: str = "Kerala", current_user: dict = Depends(get_current_user)):
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        chat = LlmChat(api_key=EMERGENT_LLM_KEY, session_id=f"loc-{uuid.uuid4().hex[:8]}",
            system_message="You are a geography expert for India. Return ONLY a JSON array of locality/area name strings for the given district. Include major towns, taluks, panchayats. Return 15-25 localities. No explanations."
        ).with_model("gemini","gemini-2.5-flash")
        resp = await chat.send_message(UserMessage(text=f"List major localities, taluks and areas in {district_name} district, {state_name} state, India. Return as JSON array of strings."))
        text = resp.strip()
        for prefix in ["```json","```"]:
            if text.startswith(prefix): text = text[len(prefix):]
        if text.endswith("```"): text = text[:-3]
        return {"localities": json.loads(text.strip())}
    except Exception as e:
        return {"localities": [], "error": str(e)}

@api_router.put("/states/{sid}/assign-manager")
async def assign_manager_to_district(sid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    district = data.get("district","")
    manager_id = data.get("manager_id","")
    manager_name = data.get("manager_name","")
    state = await db.states.find_one({"id": sid}, {"_id": 0})
    if not state: raise HTTPException(status_code=404)
    assignments = state.get("district_managers", {})
    assignments[district] = {"manager_id": manager_id, "manager_name": manager_name}
    await db.states.update_one({"id": sid}, {"$set": {"district_managers": assignments}})
    # Also update the manager's assigned_districts
    mgr = await db.managers.find_one({"id": manager_id}, {"_id": 0})
    current_districts = mgr.get("assigned_districts", []) if mgr else []
    if district not in current_districts:
        current_districts.append(district)
        await db.managers.update_one({"id": manager_id}, {"$set": {"assigned_districts": current_districts}})
    return {"message": f"{manager_name} assigned to {district}"}

@api_router.post("/states/{sid}/clear")
async def clear_state_data(sid: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin': raise HTTPException(status_code=403)
    await db.states.delete_one({"id": sid})
    return {"message": "State deleted"}


# ==================== FINANCE MONTHLY STATS ====================
@api_router.get("/finance/monthly-stats")
async def get_finance_monthly_stats(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'finance_manager']:
        raise HTTPException(status_code=403, detail="Access denied")
    txns = await db.finance_ledger.find({}, {"_id": 0}).to_list(5000)
    expenses = await db.expenses.find({"status": "approved"}, {"_id": 0}).to_list(5000)
    monthly = {}
    for t in txns:
        month_key = t.get('created_at', '')[:7]  # YYYY-MM
        if not month_key or len(month_key) < 7:
            continue
        if month_key not in monthly:
            monthly[month_key] = {"month": month_key, "credits": 0, "debits": 0, "expenses": 0}
        if t.get('type') == 'credit':
            monthly[month_key]["credits"] += t.get('amount', 0)
        elif t.get('type') == 'debit':
            monthly[month_key]["debits"] += t.get('amount', 0)
    for e in expenses:
        month_key = e.get('created_at', '')[:7]
        if not month_key or len(month_key) < 7:
            continue
        if month_key not in monthly:
            monthly[month_key] = {"month": month_key, "credits": 0, "debits": 0, "expenses": 0}
        monthly[month_key]["expenses"] += e.get('amount', 0)
    result = sorted(monthly.values(), key=lambda x: x['month'])
    for r in result:
        r["credits"] = round(r["credits"], 2)
        r["debits"] = round(r["debits"], 2)
        r["expenses"] = round(r["expenses"], 2)
    return {"monthly_stats": result}


# ==================== P&L REVENUE ENTRIES ====================
@api_router.post("/revenue-entries")
async def create_revenue_entry(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'finance_manager']:
        raise HTTPException(status_code=403)
    entry = {"id": f"rev-{uuid.uuid4().hex[:8]}", "platform": data.get("platform", "offline"),
             "sale_amount": data.get("sale_amount", 0), "platform_fee": data.get("platform_fee", 0),
             "shipping_cost": data.get("shipping_cost", 0), "settlement_charge": data.get("settlement_charge", 0),
             "net_received": data.get("sale_amount", 0) - data.get("platform_fee", 0) - data.get("shipping_cost", 0) - data.get("settlement_charge", 0),
             "order_ref": data.get("order_ref", ""), "notes": data.get("notes", ""),
             "date": data.get("date", date.today().isoformat()),
             "created_by": current_user['id'], "created_by_name": current_user.get('name', ''),
             "created_at": datetime.now(timezone.utc).isoformat()}
    await db.revenue_entries.insert_one(entry); entry.pop("_id", None)
    return {"entry": entry, "message": "Revenue entry added"}

@api_router.get("/revenue-entries")
async def get_revenue_entries(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'finance_manager']:
        raise HTTPException(status_code=403)
    return {"entries": await db.revenue_entries.find({}, {"_id": 0}).sort("date", -1).to_list(1000)}

@api_router.delete("/revenue-entries/{rid}")
async def delete_revenue_entry(rid: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403)
    await db.revenue_entries.delete_one({"id": rid})
    return {"message": "Entry deleted"}

@api_router.get("/pnl")
async def get_profit_loss(month: str = "", year: str = "", current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'finance_manager']:
        raise HTTPException(status_code=403)
    # Revenue: CRM orders (delivered) + external revenue entries
    oq = {"status": "delivered"}
    if month and year:
        prefix = f"{year}-{month.zfill(2)}"
        oq["created_at"] = {"$regex": f"^{prefix}"}
    crm_orders = await db.orders.find(oq, {"_id": 0}).to_list(5000)
    crm_revenue = sum(o.get('total_amount', 0) for o in crm_orders)
    # External entries
    eq = {}
    if month and year:
        prefix = f"{year}-{month.zfill(2)}"
        eq["date"] = {"$regex": f"^{prefix}"}
    ext_entries = await db.revenue_entries.find(eq, {"_id": 0}).to_list(5000)
    by_platform = {}
    for e in ext_entries:
        p = e.get('platform', 'other')
        if p not in by_platform:
            by_platform[p] = {"sale_amount": 0, "platform_fee": 0, "shipping_cost": 0, "settlement_charge": 0, "net_received": 0, "count": 0}
        by_platform[p]["sale_amount"] += e.get('sale_amount', 0)
        by_platform[p]["platform_fee"] += e.get('platform_fee', 0)
        by_platform[p]["shipping_cost"] += e.get('shipping_cost', 0)
        by_platform[p]["settlement_charge"] += e.get('settlement_charge', 0)
        by_platform[p]["net_received"] += e.get('net_received', 0)
        by_platform[p]["count"] += 1
    total_ext_revenue = sum(v["net_received"] for v in by_platform.values())
    total_revenue = crm_revenue + total_ext_revenue
    # Settlement charges on CRM prepaid orders
    settlement_cfg = await db.config.find_one({"id": "settlement"}, {"_id": 0})
    settlement = settlement_cfg.get("settlement", {"type": "percentage", "value": 0}) if settlement_cfg else {"type": "percentage", "value": 0}
    prepaid_orders = [o for o in crm_orders if o.get('payment_type') in ['online', 'upi']]
    if settlement["type"] == "percentage":
        crm_settlement = sum(o.get('total_amount', 0) * settlement["value"] / 100 for o in prepaid_orders)
    else:
        crm_settlement = len(prepaid_orders) * settlement["value"]
    # Expenses
    xq = {"status": "approved"}
    if month and year:
        prefix = f"{year}-{month.zfill(2)}"
        xq["created_at"] = {"$regex": f"^{prefix}"}
    expenses = await db.expenses.find(xq, {"_id": 0}).to_list(5000)
    exp_by_cat = {}
    for e in expenses:
        cat = e.get('category', 'general')
        exp_by_cat[cat] = exp_by_cat.get(cat, 0) + e.get('amount', 0)
    total_expenses = sum(exp_by_cat.values())
    # Payroll
    pq = {"status": "processed"}
    if month and year:
        pq["month"] = month; pq["year"] = year
    payroll = await db.payroll.find(pq, {"_id": 0}).to_list(500)
    total_salary = sum(p.get('net_salary', 0) for p in payroll)
    # Commissions
    cq = {}
    if month and year:
        prefix = f"{year}-{month.zfill(2)}"
        cq["created_at"] = {"$regex": f"^{prefix}"}
    comms = await db.commissions.find(cq, {"_id": 0}).to_list(5000)
    total_commissions = sum(c.get('commission_amount', 0) for c in comms)
    gross_profit = total_revenue - crm_settlement
    net_profit = gross_profit - total_expenses - total_salary - total_commissions
    return {
        "revenue": {"crm_orders": round(crm_revenue, 2), "crm_count": len(crm_orders), "external": {k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in by_platform.items()}, "total_external": round(total_ext_revenue, 2), "total": round(total_revenue, 2)},
        "deductions": {"settlement_charges": round(crm_settlement, 2), "prepaid_count": len(prepaid_orders)},
        "gross_profit": round(gross_profit, 2),
        "expenses": {"by_category": {k: round(v, 2) for k, v in exp_by_cat.items()}, "total": round(total_expenses, 2), "salary": round(total_salary, 2), "commissions": round(total_commissions, 2)},
        "net_profit": round(net_profit, 2),
        "month": month, "year": year
    }

# ==================== ADVANCE PAYMENTS ====================
@api_router.post("/advances")
async def create_advance(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager', 'finance_manager']:
        raise HTTPException(status_code=403)
    adv = {"id": f"adv-{uuid.uuid4().hex[:8]}", "user_id": data.get("user_id", ""),
           "user_name": data.get("user_name", ""), "user_role": data.get("user_role", ""),
           "amount": data.get("amount", 0), "type": data.get("type", "advance"),
           "reason": data.get("reason", ""), "status": "active",
           "deducted_in_payroll": False, "payroll_id": None,
           "created_by": current_user['id'], "created_by_name": current_user.get('name', ''),
           "created_at": datetime.now(timezone.utc).isoformat()}
    await db.advances.insert_one(adv); adv.pop("_id", None)
    # Record in finance as debit (cash given to employee)
    await record_transaction("debit", "advance", adv['amount'], f"Advance to {adv['user_name']} ({adv['type']})", reference_id=adv['id'], method=data.get("method", "cash"), created_by=current_user['id'])
    return {"advance": adv, "message": "Advance recorded"}

@api_router.get("/advances")
async def get_advances(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager', 'finance_manager']:
        raise HTTPException(status_code=403)
    return {"advances": await db.advances.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)}

@api_router.get("/advances/user/{uid}")
async def get_user_advances(uid: str, current_user: dict = Depends(get_current_user)):
    advs = await db.advances.find({"user_id": uid, "status": "active", "deducted_in_payroll": False}, {"_id": 0}).to_list(100)
    return {"advances": advs, "total_pending": sum(a.get('amount', 0) for a in advs)}

@api_router.delete("/advances/{aid}")
async def delete_advance(aid: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    adv = await db.advances.find_one({"id": aid}, {"_id": 0})
    if not adv:
        raise HTTPException(status_code=404)
    if adv.get("deducted_in_payroll"):
        raise HTTPException(status_code=400, detail="Already deducted in payroll, cannot remove")
    await db.advances.delete_one({"id": aid})
    await record_transaction("credit", "advance_reversal", adv['amount'], f"Advance reversed: {adv['user_name']}", reference_id=aid, method="cash", created_by=current_user['id'])
    return {"message": "Advance removed and balance restored"}

# ==================== EMAIL TEMPLATES ====================
@api_router.post("/hr/send-email")
async def hr_send_email(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    template = data.get("template", "custom")
    to_email = data.get("to_email", "")
    emp_name = data.get("emp_name", "")
    if not to_email:
        raise HTTPException(status_code=400, detail="Email required")
    position = data.get('position', '—')
    salary = data.get('salary', 0)
    incentive = data.get('incentive', 0) or 0
    joining_date = data.get('joining_date', '—')
    effective_date = data.get('effective_date', '—')
    old_salary = data.get('old_salary', 0)
    new_salary = data.get('new_salary', 0)
    reason = data.get('reason', '—')
    details_text = data.get('details', '')
    department = data.get('department', 'Operations')
    reporting_to = data.get('reporting_to', 'HR Manager')

    if template == "welcome":
        subject = f"Welcome to {COMPANY['name']} – Appointment & Joining Confirmation"
        rows = [
            ("Employee Name", f"<b>{emp_name}</b>"),
            ("Designation", position),
            ("Department", department),
            ("Reporting To", reporting_to),
            ("Date of Joining", joining_date),
            ("Monthly Gross Salary", f"₹ {salary:,}"),
            ("Performance Incentive", f"₹ {incentive:,} / month (target-based)" if incentive else "Performance-based (as per role policy)"),
            ("Work Schedule", COMPANY['work_hours']),
            ("Probation Period", COMPANY['probation']),
        ]
        body = _letterhead("Appointment & Welcome Letter") + f"""
<p style='font-family:Georgia,serif;font-size:13px'>Dear <b>{emp_name}</b>,</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>It is our absolute pleasure to welcome you to the <b>{COMPANY['name']}</b> family. After careful evaluation of your skills, experience and aspirations, we are delighted to confirm your appointment with us. We are confident that your contribution will help us continue to grow and serve our customers with excellence.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>Below are the key details of your appointment:</p>
{_details_table(rows)}
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>Kindly report to our office on your joining date by 9:30 AM with the following: PAN card, Aadhaar, two passport-size photographs, education certificates, previous experience letters and a cancelled cheque for salary processing.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>Once again, a very warm welcome on board. We look forward to a long and rewarding association.</p>
""" + _letterhead_footer(show_terms=True)
    elif template == "increment":
        subject = f"Salary Revision – Appreciation Letter | {COMPANY['name']}"
        rows = [
            ("Employee Name", f"<b>{emp_name}</b>"),
            ("Designation", position),
            ("Previous Monthly Salary", f"₹ {old_salary:,}"),
            ("Revised Monthly Salary", f"<span style='color:{COMPANY['primary_color']};font-weight:600'>₹ {new_salary:,}</span>"),
            ("Increment Amount", f"₹ {(new_salary - old_salary):,} per month"),
            ("Effective From", effective_date),
        ]
        body = _letterhead("Salary Revision Letter") + f"""
<p style='font-family:Georgia,serif;font-size:13px'>Dear <b>{emp_name}</b>,</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>We sincerely appreciate your dedication, consistency and the value you have brought to <b>{COMPANY['name']}</b>. In recognition of your performance and continued commitment, we are pleased to inform you of a revision in your compensation.</p>
{_details_table(rows)}
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>All other terms of your employment remain unchanged. We trust that this revision will further motivate you and look forward to your continued contributions.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>Congratulations once again, and keep glowing!</p>
""" + _letterhead_footer()
    elif template == "termination":
        subject = f"Notice of Termination – {COMPANY['name']}"
        rows = [
            ("Employee Name", f"<b>{emp_name}</b>"),
            ("Designation", position),
            ("Effective Date of Termination", f"<span style='color:{COMPANY['danger_color']};font-weight:600'>{effective_date}</span>"),
            ("Reason", reason),
        ]
        body = _letterhead("Notice of Termination", accent=COMPANY['danger_color']) + f"""
<p style='font-family:Georgia,serif;font-size:13px'>Dear <b>{emp_name}</b>,</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>This letter serves as formal notice that your employment with <b>{COMPANY['name']}</b> stands terminated with effect from the date mentioned below. This decision has been taken after due consideration in accordance with our company policy and the terms of your employment agreement.</p>
{_details_table(rows)}
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'><b>Action Required:</b></p>
<ul style='font-family:Georgia,serif;font-size:12.5px;line-height:1.8;padding-left:22px'>
<li>Return all company property — laptop, ID card, SIM, samples, documents and any other assets — on or before your last working day.</li>
<li>Complete a formal handover of pending tasks, customer files and credentials to your reporting manager.</li>
<li>Settle any outstanding company dues, if applicable.</li>
<li>Your full and final settlement (pending salary, leave encashment, applicable deductions) will be processed within 30–45 days from the effective date and credited to your registered bank account.</li>
</ul>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>For any clarification, please write to <b>{COMPANY['email']}</b> or call <b>{COMPANY['phone']}</b>. We wish you the best in your future endeavors.</p>
""" + _letterhead_footer()
    elif template == "warning":
        subject = f"Official Warning Letter – {COMPANY['name']}"
        rows = [
            ("Employee Name", f"<b>{emp_name}</b>"),
            ("Designation", position),
            ("Subject of Warning", f"<span style='color:{COMPANY['warning_color']};font-weight:600'>{reason}</span>"),
            ("Date Issued", datetime.now(timezone.utc).strftime('%d %B %Y')),
        ]
        body = _letterhead("Official Warning Letter", accent=COMPANY['warning_color']) + f"""
<p style='font-family:Georgia,serif;font-size:13px'>Dear <b>{emp_name}</b>,</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>It has come to our attention that there has been a deviation from the standards of professional conduct expected at <b>{COMPANY['name']}</b>. This letter is being issued as a formal record of that observation.</p>
{_details_table(rows)}
<div style='background:#FFF7E6;border-left:3px solid {COMPANY['warning_color']};padding:14px 18px;margin:14px 0;font-family:Arial,sans-serif;font-size:12px;line-height:1.7'>
<p style='margin:0 0 6px;font-weight:600'>Details of the incident / observation:</p>
<p style='margin:0;color:#2C3531'>{details_text or 'Details discussed verbally with the reporting manager.'}</p>
</div>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>You are hereby advised to take immediate corrective action and ensure that such conduct is not repeated. Continued deviation may invite further disciplinary measures, including, but not limited to, suspension or termination as per company policy.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>We believe in your potential and would encourage you to discuss any challenges or support you may need with your reporting manager or HR. Please acknowledge receipt of this letter.</p>
""" + _letterhead_footer()
    elif template == "offer":
        subject = f"Job Offer – {position} | {COMPANY['name']}"
        ctc_annual = (int(salary) + int(incentive or 0)) * 12 if salary else 0
        rows = [
            ("Candidate Name", f"<b>{emp_name}</b>"),
            ("Position Offered", f"<b>{position}</b>"),
            ("Department", department),
            ("Reporting To", reporting_to),
            ("Date of Joining", joining_date),
            ("Monthly Fixed Salary", f"₹ {salary:,}"),
            ("Monthly Incentive (Variable)", f"₹ {incentive:,}" if incentive else "Performance-linked"),
            ("Estimated Annual CTC", f"₹ {ctc_annual:,}" if ctc_annual else "As per role"),
            ("Work Schedule", COMPANY['work_hours']),
            ("Notice Period", COMPANY['notice_period']),
            ("Probation", COMPANY['probation']),
        ]
        body = _letterhead("Letter of Offer") + f"""
<p style='font-family:Georgia,serif;font-size:13px'>Dear <b>{emp_name}</b>,</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>Following our recent discussions and assessment of your candidature, we are delighted to extend an offer of employment with <b>{COMPANY['name']}</b>. We were impressed with your background and believe you will be a valuable addition to our team.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>The principal terms of our offer are summarised below:</p>
{_details_table(rows)}
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'><b>What we offer beyond compensation:</b></p>
<ul style='font-family:Georgia,serif;font-size:12.5px;line-height:1.8;padding-left:22px'>
<li>Structured onboarding & training programme</li>
<li>Performance reviews twice a year with clear growth pathways</li>
<li>Paid leaves: {COMPANY['leave_policy']}</li>
<li>Festival bonuses, employee discount on company products</li>
<li>A respectful, collaborative and growth-oriented work culture</li>
</ul>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>This offer is valid for <b>7 days</b> from the date of issue. Please confirm your acceptance by replying to <b>{COMPANY['email']}</b> or calling <b>{COMPANY['phone']}</b>. Upon acceptance, a formal Appointment Letter will be issued on your day of joining.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>We look forward to welcoming you on board!</p>
""" + _letterhead_footer(show_terms=True)
    elif template == "employment":
        subject = f"Employment Confirmation – {COMPANY['name']}"
        rows = [
            ("Employee Name", f"<b>{emp_name}</b>"),
            ("Designation", position),
            ("Department", department),
            ("Date of Joining", joining_date),
            ("Confirmation Date", effective_date if effective_date != '—' else datetime.now(timezone.utc).strftime('%d %B %Y')),
            ("Monthly Salary", f"₹ {salary:,}"),
            ("Employment Status", "<b style='color:#3B5249'>Confirmed (Permanent)</b>"),
        ]
        body = _letterhead("Employment Confirmation Letter") + f"""
<p style='font-family:Georgia,serif;font-size:13px'>Dear <b>{emp_name}</b>,</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>We are pleased to confirm your employment with <b>{COMPANY['name']}</b> on a permanent basis, having successfully completed your probation period. Your performance, attitude and contribution during the probation have been highly commendable.</p>
{_details_table(rows)}
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>All terms and conditions of your initial appointment letter shall continue to apply, along with full eligibility for company benefits including paid leaves, festival bonuses, and the employee welfare schemes.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>We look forward to your continued dedication and many more milestones together. Welcome to the permanent team!</p>
""" + _letterhead_footer(show_terms=True)
    elif template == "agreement":
        subject = f"Employment Agreement & Code of Conduct – {COMPANY['name']}"
        body = _letterhead("Employment Agreement") + f"""
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>This Employment Agreement (the "Agreement") is entered into on <b>{datetime.now(timezone.utc).strftime('%d %B %Y')}</b> between <b>{COMPANY['name']}</b>, having its registered office at {COMPANY['address_line1']}, {COMPANY['address_line2']} (hereinafter referred to as the "<b>Company</b>"), and <b>{emp_name}</b>, designated as <b>{position}</b> (hereinafter referred to as the "<b>Employee</b>").</p>
{_details_table([
    ("1. Position", position),
    ("2. Compensation", f"₹ {salary:,} per month (gross)"),
    ("3. Date of Joining", joining_date),
    ("4. Work Hours", COMPANY['work_hours']),
    ("5. Probation Period", COMPANY['probation']),
    ("6. Notice Period", COMPANY['notice_period']),
])}
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7;margin-top:14px'><b>7. Confidentiality.</b> The Employee shall not, during or after the term of employment, disclose any proprietary or confidential information including customer lists, pricing, formulations, supplier data, or business strategy to any third party.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'><b>8. Non-Compete.</b> During employment and for a period of 6 months thereafter, the Employee shall not directly or indirectly engage with a direct competitor in the same product category within Kerala.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'><b>9. Intellectual Property.</b> All work, content, designs, formulations, scripts, customer data and code created during the course of employment shall remain the sole property of the Company.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'><b>10. Code of Conduct.</b> The Employee shall maintain professional behaviour, respect colleagues and customers, abide by anti-harassment and anti-discrimination policies, and refrain from any activity that may bring disrepute to the Company.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'><b>11. Termination.</b> Either party may terminate this Agreement by serving the notice period mentioned above. The Company reserves the right of summary termination in case of misconduct, fraud or breach of policy.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'><b>12. Governing Law.</b> This Agreement shall be governed by the laws of India and disputes, if any, shall be subject to the exclusive jurisdiction of courts at Calicut, Kerala.</p>
<table style='width:100%;border:none;margin:36px 0 18px;font-family:Arial,sans-serif;font-size:12px'><tr>
<td style='border:none;width:50%;text-align:left'>
<div style='border-top:1px solid #2C3531;padding-top:6px;display:inline-block;min-width:200px'>
<p style='margin:0;font-weight:600'>{emp_name}</p>
<p style='margin:0;font-size:10px;color:#59615D'>(Employee)</p>
<p style='margin:8px 0 0;font-size:10px'>Date: __________________</p>
</div></td>
<td style='border:none;width:50%;text-align:right'>
<div style='border-top:1px solid #2C3531;padding-top:6px;display:inline-block;min-width:200px;text-align:left'>
<p style='margin:0;font-weight:600'>For {COMPANY['name']}</p>
<p style='margin:0;font-size:10px;color:#59615D'>(Authorized Signatory)</p>
<p style='margin:8px 0 0;font-size:10px'>Date: __________________</p>
</div></td>
</tr></table>
""" + _letterhead_footer()
    elif template == "relieving":
        subject = f"Relieving Letter – {COMPANY['name']}"
        rows = [
            ("Employee Name", f"<b>{emp_name}</b>"),
            ("Designation", position),
            ("Date of Joining", joining_date),
            ("Last Working Day", effective_date),
            ("Reason for Separation", reason if reason != '—' else "Resignation accepted"),
        ]
        body = _letterhead("Relieving Letter") + f"""
<p style='font-family:Georgia,serif;font-size:13px'>Dear <b>{emp_name}</b>,</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>This is to formally confirm that you have been relieved from your duties at <b>{COMPANY['name']}</b> with effect from the close of business on the date mentioned below. We acknowledge that you have completed all formalities including handover of duties, return of company property and clearance of dues.</p>
{_details_table(rows)}
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>Your full & final settlement, including any pending salary, leave encashment and applicable statutory amounts, will be credited to your registered bank account within 30–45 working days from your last working day. Form 16 and other tax-related documents will be shared in due course.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.7'>We thank you for the contributions you have made during your tenure with us, and we wish you continued success and fulfilment in all your future endeavors.</p>
""" + _letterhead_footer()
    elif template == "experience":
        subject = f"Experience Certificate – {emp_name} | {COMPANY['name']}"
        body = _letterhead("Experience Certificate") + f"""
<p style='font-family:Georgia,serif;font-size:13px;text-align:center;letter-spacing:1px;color:#59615D;margin:6px 0 22px'>To Whomsoever It May Concern</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.85'>This is to certify that <b>{emp_name}</b> was employed with <b>{COMPANY['name']}</b> as <b>{position}</b> from <b>{joining_date}</b> to <b>{effective_date}</b>.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.85'>During this period, {emp_name.split()[0] if emp_name else 'the employee'} was associated with our <b>{department}</b> department and was responsible for duties commensurate with the role. We found {emp_name.split()[0] if emp_name else 'the employee'} to be sincere, hardworking and a quick learner. Their conduct, punctuality and team spirit during the tenure was found to be satisfactory and professional.</p>
<p style='font-family:Georgia,serif;font-size:13px;line-height:1.85'>We extend our best wishes for {('his' if data.get('gender','').lower()=='male' else 'her' if data.get('gender','').lower()=='female' else 'their')} future endeavors.</p>
<p style='font-family:Georgia,serif;font-size:12px;color:#59615D;margin-top:24px;font-style:italic'>This certificate is issued upon request of the said employee.</p>
""" + _letterhead_footer(signatory="Authorized Signatory · HR Department")
    else:
        subject = data.get("subject", f"Communication from {COMPANY['name']}")
        custom_msg = data.get('message', '')
        # Convert plain newlines to <br> for nicer rendering
        custom_msg_html = custom_msg.replace('\n', '<br>') if '<' not in custom_msg else custom_msg
        body = _letterhead(subject if subject else "Official Communication") + f"""
<p style='font-family:Georgia,serif;font-size:13px'>Dear <b>{emp_name or 'Team Member'}</b>,</p>
<div style='font-family:Georgia,serif;font-size:13px;line-height:1.8;color:#2C3531;margin:10px 0 18px'>{custom_msg_html}</div>
<p style='font-family:Georgia,serif;font-size:12.5px;line-height:1.7;color:#59615D'>For any queries or clarifications, feel free to write to us at <b>{COMPANY['email']}</b> or call <b>{COMPANY['phone']}</b>.</p>
""" + _letterhead_footer()
    success = await send_email_async(to_email, subject, body)
    # Log communication
    comm = {"id": f"comm-{uuid.uuid4().hex[:8]}", "template": template, "to_email": to_email,
            "emp_name": emp_name, "subject": subject, "status": "sent" if success else "failed",
            "sent_by": current_user['id'], "sent_by_name": current_user.get('name', ''),
            "created_at": datetime.now(timezone.utc).isoformat()}
    await db.hr_communications.insert_one(comm); comm.pop("_id", None)
    return {"message": "Email sent" if success else "Email failed (SMTP not configured)", "communication": comm}

@api_router.post("/hr/bulk-email")
async def hr_bulk_email(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    emails = data.get("emails", [])
    subject = data.get("subject", "Message from Celesta Glow")
    message = data.get("message", "")
    results = []
    for em in emails:
        body = f"""<div style='font-family:Arial;max-width:600px;margin:0 auto;padding:20px'>
<h2 style='color:#3B5249'>Celesta Glow</h2>
<p>Dear <b>{em.get('name','')}</b>,</p>
<div>{message}</div>
<p>Regards,<br><b>Celesta Glow HR Team</b></p></div>"""
        success = await send_email_async(em.get('email',''), subject, body)
        results.append({"email": em.get('email',''), "status": "sent" if success else "failed"})
    return {"results": results, "total": len(emails), "sent": sum(1 for r in results if r['status'] == 'sent')}

@api_router.get("/hr/communications")
async def get_hr_communications(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    return {"communications": await db.hr_communications.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)}


# ==================== CONTENT PILLARS & SCRIPTS ====================
@api_router.post("/content/pillars")
async def create_pillar(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'social_media_manager', 'content_strategist']:
        raise HTTPException(status_code=403)
    pillar = {"id": f"pil-{uuid.uuid4().hex[:8]}", "title": data.get("title",""), "description": data.get("description",""),
              "status": "active", "created_by": current_user['id'], "created_by_name": current_user.get('name',''),
              "created_at": datetime.now(timezone.utc).isoformat()}
    await db.content_pillars.insert_one(pillar); pillar.pop("_id", None)
    return {"pillar": pillar}

@api_router.get("/content/pillars")
async def get_pillars(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'social_media_manager', 'content_strategist', 'content_developer']:
        raise HTTPException(status_code=403)
    pillars = await db.content_pillars.find({}, {"_id": 0}).sort("created_at", -1).to_list(100)
    for p in pillars:
        p['scripts'] = await db.content_scripts.find({"pillar_id": p['id']}, {"_id": 0}).to_list(50)
    return {"pillars": pillars}

@api_router.post("/content/scripts")
async def create_script(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'social_media_manager', 'content_strategist']:
        raise HTTPException(status_code=403)
    script = {"id": f"scr-{uuid.uuid4().hex[:8]}", "pillar_id": data.get("pillar_id",""),
              "title": data.get("title",""), "script_text": data.get("script_text",""),
              "priority": data.get("priority", "P2"), "status": "draft",
              "assigned_videographer": "", "assigned_editor": "", "assigned_designer": "",
              "video_status": "pending", "edit_status": "pending", "design_status": "pending",
              "post_status": "pending", "post_link": "",
              "video_link": "", "edited_link": "", "design_link": "",
              "created_by": current_user['id'], "created_by_name": current_user.get('name',''),
              "created_at": datetime.now(timezone.utc).isoformat()}
    await db.content_scripts.insert_one(script); script.pop("_id", None)
    return {"script": script}

@api_router.put("/content/scripts/{sid}")
async def update_script(sid: str, data: dict, current_user: dict = Depends(get_current_user)):
    update = {k: v for k, v in data.items() if k not in ["id", "_id"]}
    update["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.content_scripts.update_one({"id": sid}, {"$set": update})
    return {"message": "Script updated"}

@api_router.post("/content/scripts/{sid}/assign")
async def assign_script(sid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'social_media_manager']:
        raise HTTPException(status_code=403)
    updates = {"status": "assigned", "updated_at": datetime.now(timezone.utc).isoformat()}
    if data.get("content_developer_id"):
        updates["assigned_to"] = data["content_developer_id"]
        updates["video_status"] = "assigned"
        updates["edit_status"] = "pending"
        updates["design_status"] = "pending"
    # Legacy support
    if data.get("videographer_id"):
        updates["assigned_videographer"] = data["videographer_id"]
        updates["video_status"] = "assigned"
    if data.get("editor_id"):
        updates["assigned_editor"] = data["editor_id"]
        updates["edit_status"] = "assigned"
    if data.get("designer_id"):
        updates["assigned_designer"] = data["designer_id"]
        updates["design_status"] = "assigned"
    await db.content_scripts.update_one({"id": sid}, {"$set": updates})
    return {"message": "Script assigned to production team"}

@api_router.get("/content/my-tasks")
async def get_my_content_tasks(current_user: dict = Depends(get_current_user)):
    role = current_user['role']
    uid = current_user['id']
    if role == 'content_developer':
        tasks = await db.content_scripts.find({"$or": [{"assigned_to": uid}, {"assigned_videographer": uid}, {"assigned_editor": uid}, {"assigned_designer": uid}]}, {"_id": 0}).sort("priority", 1).to_list(100)
    elif role == 'videographer':
        tasks = await db.content_scripts.find({"assigned_videographer": uid}, {"_id": 0}).sort("priority", 1).to_list(100)
    elif role == 'editor':
        tasks = await db.content_scripts.find({"assigned_editor": uid}, {"_id": 0}).sort("priority", 1).to_list(100)
    elif role == 'graphic_designer':
        tasks = await db.content_scripts.find({"assigned_designer": uid}, {"_id": 0}).sort("priority", 1).to_list(100)
    else:
        raise HTTPException(status_code=403)
    # Attach pillar name
    for t in tasks:
        pillar = await db.content_pillars.find_one({"id": t.get('pillar_id')}, {"_id": 0, "title": 1})
        t['pillar_title'] = pillar['title'] if pillar else ""
    return {"tasks": tasks}

# ==================== INFLUENCER OUTREACH TRACKING ====================
@api_router.post("/influencer/outreach")
async def log_influencer_outreach(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['inhouse_telecaller', 'admin', 'social_media_manager']:
        raise HTTPException(status_code=403)
    entry = {"id": f"inf-{uuid.uuid4().hex[:8]}", "influencer_name": data.get("influencer_name",""),
             "platform": data.get("platform","instagram"), "followers": data.get("followers",0),
             "category": data.get("category","nano"), "contact": data.get("contact",""),
             "status": data.get("status","contacted"), "barter_type": data.get("barter_type",""),
             "response": data.get("response",""), "notes": data.get("notes",""),
             "created_by": current_user['id'], "created_by_name": current_user.get('name',''),
             "created_at": datetime.now(timezone.utc).isoformat()}
    await db.influencer_outreach.insert_one(entry); entry.pop("_id", None)
    return {"entry": entry}

@api_router.get("/influencer/outreach")
async def get_influencer_outreach(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['inhouse_telecaller', 'admin', 'social_media_manager', 'hr_manager']:
        raise HTTPException(status_code=403)
    query = {}
    if current_user['role'] == 'inhouse_telecaller':
        query["created_by"] = current_user['id']
    entries = await db.influencer_outreach.find(query, {"_id": 0}).sort("created_at", -1).to_list(500)
    stats = {"total": len(entries), "contacted": len([e for e in entries if e['status'] == 'contacted']),
             "responded": len([e for e in entries if e['status'] == 'responded']),
             "converted": len([e for e in entries if e['status'] == 'converted']),
             "product_sent": len([e for e in entries if e['status'] == 'product_sent'])}
    return {"entries": entries, "stats": stats}

@api_router.put("/influencer/outreach/{eid}")
async def update_influencer_outreach(eid: str, data: dict, current_user: dict = Depends(get_current_user)):
    update = {k: v for k, v in data.items() if k not in ["id", "_id"]}
    update["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.influencer_outreach.update_one({"id": eid}, {"$set": update})
    return {"message": "Outreach updated"}

# ==================== HIRING TRACKER (HR Support Telecaller) ====================
@api_router.post("/hiring/candidates")
async def log_hiring_candidate(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['inhouse_telecaller', 'admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    entry = {"id": f"hire-{uuid.uuid4().hex[:8]}", "name": data.get("name",""),
             "phone": data.get("phone",""), "email": data.get("email",""),
             "position": data.get("position","telecaller"),
             "status": data.get("status","contacted"), "location": data.get("location",""),
             "experience": data.get("experience",""), "qualification": data.get("qualification",""),
             "skills": data.get("skills",""), "expected_salary": data.get("expected_salary",0),
             "interview_date": data.get("interview_date",""), "interview_notes": data.get("interview_notes",""),
             "source": data.get("source","direct"), "notes": data.get("notes",""),
             "forwarded_to": data.get("forwarded_to",""), "forwarded_to_name": data.get("forwarded_to_name",""),
             "forwarded_role": data.get("forwarded_role",""), "forwarded_at": "",
             "created_by": current_user['id'], "created_by_name": current_user.get('name',''),
             "created_at": datetime.now(timezone.utc).isoformat()}
    await db.hiring_candidates.insert_one(entry); entry.pop("_id", None)
    return {"entry": entry}

@api_router.get("/hiring/candidates")
async def get_hiring_candidates(request: Request, current_user: dict = Depends(get_current_user)):
    role = current_user['role']
    if role not in ['inhouse_telecaller', 'admin', 'hr_manager', 'sales_manager', 'district_manager', 'social_media_manager']:
        raise HTTPException(status_code=403)
    include_hired = request.query_params.get('include_hired', 'false').lower() == 'true'
    query = {}
    if role == 'inhouse_telecaller':
        query["created_by"] = current_user['id']
    elif role == 'sales_manager':
        # SM sees telecaller/telesales candidates either forwarded to them or selected/interviewed status
        query = {"$and": [{"position": {"$in": ["telecaller", "telesales"]}},
                          {"$or": [{"forwarded_to": current_user['id']},
                                   {"status": {"$in": ["interviewed", "selected", "interested", "contacted"]}}]}]}
    elif role == 'district_manager':
        query = {"$and": [{"position": "agent"},
                          {"$or": [{"forwarded_to": current_user['id']},
                                   {"status": {"$in": ["interviewed", "selected", "interested", "contacted"]}}]}]}
    # Auto-hide hired candidates from active list (HR/admin can opt-in via include_hired=true)
    if not include_hired:
        if role in ('hr_manager', 'admin', 'inhouse_telecaller'):
            query = {"$and": [query, {"status": {"$ne": "hired"}}]} if query else {"status": {"$ne": "hired"}}
    entries = await db.hiring_candidates.find(query, {"_id": 0}).sort("created_at", -1).to_list(500)
    stats = {"total": len(entries), "contacted": len([e for e in entries if e['status'] == 'contacted']),
             "interested": len([e for e in entries if e['status'] == 'interested']),
             "interviewed": len([e for e in entries if e['status'] == 'interviewed']),
             "selected": len([e for e in entries if e['status'] == 'selected']),
             "hired": len([e for e in entries if e['status'] == 'hired']),
             "forwarded": len([e for e in entries if e.get('forwarded_to')])}
    return {"entries": entries, "stats": stats}

@api_router.put("/hiring/candidates/{cid}")
async def update_hiring_candidate(cid: str, data: dict, current_user: dict = Depends(get_current_user)):
    update = {k: v for k, v in data.items() if k not in ["id", "_id"]}
    update["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.hiring_candidates.update_one({"id": cid}, {"$set": update})
    return {"message": "Candidate updated"}

# Forward candidate to a specific manager (SM/DM)
@api_router.post("/hiring/forward/{cid}")
async def forward_hire_candidate(cid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    target_user_id = data.get("target_user_id", "")
    target_role = data.get("target_role", "")  # sales_manager | district_manager
    if not target_user_id or target_role not in ("sales_manager", "district_manager"):
        raise HTTPException(status_code=400, detail="target_user_id and valid target_role required")
    coll = "sales_managers" if target_role == "sales_manager" else "managers"
    target = await db[coll].find_one({"id": target_user_id}, {"_id": 0})
    if not target: raise HTTPException(status_code=404, detail="Target manager not found")
    cand = await db.hiring_candidates.find_one({"id": cid}, {"_id": 0})
    if not cand: raise HTTPException(status_code=404)
    await db.hiring_candidates.update_one({"id": cid}, {"$set": {
        "forwarded_to": target_user_id, "forwarded_to_name": target.get("name",""),
        "forwarded_role": target_role, "forwarded_at": datetime.now(timezone.utc).isoformat(),
        "status": data.get("status", cand.get("status","interviewed"))}})
    await _notify(user_id=target_user_id, title="New Candidate Forwarded",
                  message=f"HR forwarded candidate {cand['name']} ({cand.get('position','')}) for your review",
                  ntype="info", link="/hiring")
    return {"message": f"Forwarded to {target.get('name','')}"}

# Get available managers for HR to forward candidates
@api_router.get("/hr/managers-for-forwarding")
async def get_managers_for_forwarding(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']: raise HTTPException(status_code=403)
    sms = await db.sales_managers.find({}, {"_id": 0, "id": 1, "name": 1, "email": 1}).to_list(50)
    dms = await db.managers.find({}, {"_id": 0, "id": 1, "name": 1, "email": 1, "district": 1}).to_list(50)
    return {"sales_managers": sms, "district_managers": dms}

# All managers across roles - for campaign-manager linking dropdown
@api_router.get("/all-managers")
async def get_all_managers(current_user: dict = Depends(get_current_user)):
    out = []
    role_collections = {
        "hr_manager":"hr_managers","sales_manager":"sales_managers","district_manager":"managers",
        "social_media_manager":"social_media_managers","finance_manager":"finance_managers",
        "inventory_manager":"inventory_managers","digital_marketing_manager":"digital_marketing_managers",
        "content_strategist":"content_strategists","assistant_sales_manager":"assistant_sales_managers",
        "assistant_district_manager":"assistant_district_managers"}
    for role, coll in role_collections.items():
        users = await db[coll].find({}, {"_id":0,"id":1,"name":1,"email":1}).to_list(50)
        for u in users: u["role"] = role; out.append(u)
    return {"managers": out}

# ----- HR Call Log (HR also makes calls — interviews, candidate followups, employee comms) -----
@api_router.post("/hr/call-logs")
async def add_hr_call_log(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']: raise HTTPException(status_code=403)
    log = {"id": f"hrcl-{uuid.uuid4().hex[:8]}", "caller_id": current_user['id'],
           "caller_name": current_user.get('name',''),
           "contact_name": data.get("contact_name",""), "phone": data.get("phone",""),
           "purpose": data.get("purpose","candidate_followup"),  # candidate_followup | interview | employee_comm | offer | other
           "linked_candidate_id": data.get("linked_candidate_id",""),
           "linked_employee_id": data.get("linked_employee_id",""),
           "duration_min": int(data.get("duration_min", 0)),
           "outcome": data.get("outcome","contacted"),  # contacted | not_reachable | scheduled_interview | accepted_offer | rejected_offer | follow_up
           "next_action": data.get("next_action",""), "next_action_date": data.get("next_action_date",""),
           "notes": data.get("notes",""),
           "call_date": data.get("call_date", date.today().isoformat()),
           "created_at": datetime.now(timezone.utc).isoformat()}
    await db.hr_call_logs.insert_one(log); log.pop("_id", None)
    # If linked to a candidate, optionally update their status based on outcome
    if log["linked_candidate_id"]:
        outcome_to_status = {"scheduled_interview": "interviewed", "accepted_offer": "selected",
                             "rejected_offer": "rejected", "follow_up": "interested",
                             "contacted": "contacted"}
        new_status = outcome_to_status.get(log["outcome"])
        if new_status:
            await db.hiring_candidates.update_one({"id": log["linked_candidate_id"]},
                                                  {"$set": {"status": new_status,
                                                            "updated_at": datetime.now(timezone.utc).isoformat()}})
    return {"log": log}

@api_router.get("/hr/call-logs")
async def get_hr_call_logs(month: str = "", year: str = "", candidate_id: str = "", current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']: raise HTTPException(status_code=403)
    q = {}
    if candidate_id: q["linked_candidate_id"] = candidate_id
    if month and year: q["call_date"] = {"$regex": f"^{year}-{month.zfill(2)}"}
    logs = await db.hr_call_logs.find(q, {"_id": 0}).sort("created_at", -1).to_list(500)
    today_iso = date.today().isoformat()
    today_count = len([l for l in logs if l.get("call_date") == today_iso])
    return {"call_logs": logs, "today_count": today_count, "total": len(logs)}



# ==================== PROMOTION ENDPOINTS ====================
@api_router.post("/promote/agent-to-adm")
async def promote_agent_to_adm(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'district_manager']:
        raise HTTPException(status_code=403)
    agent_id = data.get("agent_id", "")
    agent = await db.agents.find_one({"id": agent_id}, {"_id": 0})
    if not agent: raise HTTPException(status_code=404, detail="Agent not found")
    new_id = f"adm-{uuid.uuid4().hex[:6]}"
    adm = {"id": new_id, "name": agent['name'], "email": agent['email'], "password_hash": agent.get('password_hash',''),
           "phone": agent.get('phone',''), "district": agent.get('district',''), "region_id": agent.get('region_id',''),
           "salary": agent.get('salary',0), "incentive": agent.get('incentive',0), "commission_earned": 0,
           "managed_by": current_user['id'], "status": "active",
           "created_at": datetime.now(timezone.utc).isoformat()}
    await db.assistant_district_managers.insert_one(adm)
    await db.agents.delete_one({"id": agent_id})
    adm.pop("_id", None)
    return {"message": f"{agent['name']} promoted to Assistant District Manager", "user": adm}

@api_router.post("/promote/tc-to-asm")
async def promote_tc_to_asm(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'sales_manager']:
        raise HTTPException(status_code=403)
    tc_id = data.get("telecaller_id", "")
    tc = await db.telecallers.find_one({"id": tc_id}, {"_id": 0})
    if not tc: raise HTTPException(status_code=404, detail="Telecaller not found")
    new_id = f"asm-{uuid.uuid4().hex[:6]}"
    asm = {"id": new_id, "name": tc['name'], "email": tc['email'], "password_hash": tc.get('password_hash',''),
           "phone": tc.get('phone',''), "salary": tc.get('salary',0), "incentive": tc.get('incentive',0),
           "commission_earned": 0, "managed_by": current_user['id'], "status": "active",
           "created_at": datetime.now(timezone.utc).isoformat()}
    await db.assistant_sales_managers.insert_one(asm)
    await db.telecallers.delete_one({"id": tc_id})
    asm.pop("_id", None)
    return {"message": f"{tc['name']} promoted to Assistant Sales Manager", "user": asm}

# ==================== INVENTORY MANAGER ====================
@api_router.get("/inventory/orders")
async def get_inventory_orders(status: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'inventory_manager']:
        raise HTTPException(status_code=403)
    query = {}
    if status: query['status'] = status
    orders = await db.orders.find(query, {"_id": 0}).sort("created_at", -1).to_list(1000)
    stats = {"total": len(orders), "pending": len([o for o in orders if o.get('status')=='pending']),
             "confirmed": len([o for o in orders if o.get('status')=='confirmed']),
             "shipped": len([o for o in orders if o.get('status')=='shipped']),
             "delivered": len([o for o in orders if o.get('status')=='delivered']),
             "not_shipped": len([o for o in orders if o.get('status')=='confirmed' and not o.get('shipped_at')])}
    return {"orders": orders, "stats": stats}

@api_router.put("/inventory/orders/{oid}/ship")
async def mark_order_shipped(oid: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'inventory_manager']:
        raise HTTPException(status_code=403)
    await db.orders.update_one({"id": oid}, {"$set": {"status": "shipped", "shipped_at": datetime.now(timezone.utc).isoformat(), "shipped_by": current_user['id']}})
    return {"message": "Order marked as shipped"}

@api_router.put("/inventory/orders/{oid}/deliver")
async def mark_order_delivered_inv(oid: str, background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'inventory_manager']:
        raise HTTPException(status_code=403)
    order = await db.orders.find_one({"id": oid}, {"_id": 0})
    if not order: raise HTTPException(status_code=404)
    await db.orders.update_one({"id": oid}, {"$set": {"status": "delivered", "delivered_at": datetime.now(timezone.utc).isoformat(), "delivered_by": current_user['id']}})
    # Trigger commission chain
    pay_method = "cash" if order.get('payment_type') == "cod" else "bank"
    await record_transaction("credit", "order_revenue", order['total_amount'], f"Order {oid} delivered", reference_id=oid, method=pay_method, created_by=current_user['id'])
    # Commission for creator
    creator_id = order.get('created_by', '')
    creator_role = None
    for coll_name, role in AUTH_COLLECTIONS.items():
        u = await db[coll_name].find_one({"id": creator_id})
        if u: creator_role = role; break
    rates = await db.config.find_one({"id": "commission_rates"}, {"_id": 0})
    rate_map = rates.get("rates", {}) if rates else {"telecaller": 8, "agent": 10, "district_manager": 5, "sales_manager": 5, "assistant_district_manager": 3, "assistant_sales_manager": 3, "inhouse_telecaller": 10}
    if creator_role and creator_role in rate_map:
        comm_amt = round(order['total_amount'] * rate_map[creator_role] / 100, 2)
        comm = {"id": f"comm-{uuid.uuid4().hex[:8]}", "user_id": creator_id, "user_name": order.get('customer_name',''),
                "user_role": creator_role, "order_id": oid, "commission_amount": comm_amt,
                "status": "credited", "created_at": datetime.now(timezone.utc).isoformat()}
        await db.commissions.insert_one(comm)
        coll = ROLE_COLLECTIONS.get(creator_role)
        if coll: await db[coll].update_one({"id": creator_id}, {"$inc": {"commission_earned": comm_amt}})
    # Manager commission chain
    if creator_role == 'agent':
        for mgr in await db.managers.find({}, {"_id": 0}).to_list(20):
            mgr_rate = rate_map.get('district_manager', 5)
            mgr_comm = round(order['total_amount'] * mgr_rate / 100, 2)
            await db.commissions.insert_one({"id": f"comm-{uuid.uuid4().hex[:8]}", "user_id": mgr['id'], "user_name": mgr['name'], "user_role": "district_manager", "order_id": oid, "commission_amount": mgr_comm, "status": "credited", "created_at": datetime.now(timezone.utc).isoformat()})
            await db.managers.update_one({"id": mgr['id']}, {"$inc": {"commission_earned": mgr_comm}})
            break
    elif creator_role == 'telecaller':
        for sm in await db.sales_managers.find({}, {"_id": 0}).to_list(5):
            sm_rate = rate_map.get('sales_manager', 5)
            sm_comm = round(order['total_amount'] * sm_rate / 100, 2)
            await db.commissions.insert_one({"id": f"comm-{uuid.uuid4().hex[:8]}", "user_id": sm['id'], "user_name": sm['name'], "user_role": "sales_manager", "order_id": oid, "commission_amount": sm_comm, "status": "credited", "created_at": datetime.now(timezone.utc).isoformat()})
            await db.sales_managers.update_one({"id": sm['id']}, {"$inc": {"commission_earned": sm_comm}})
            break
    return {"message": "Order delivered, commissions credited"}

# ==================== ATTENDANCE ====================
IST_OFFSET = timedelta(hours=5, minutes=30)
def _ist_now():
    """Current datetime in IST."""
    return datetime.now(timezone.utc) + IST_OFFSET
def _ist_today_iso():
    return _ist_now().date().isoformat()
def _hours_between(login: str, logout: str) -> float:
    """Hours worked between two HH:MM strings (login deducts 30-min lunch)."""
    if not login or not logout: return 0
    try:
        from datetime import datetime as dt2
        h1 = dt2.strptime(login, "%H:%M"); h2 = dt2.strptime(logout, "%H:%M")
        diff = (h2 - h1).total_seconds() / 3600
        if diff <= 0: return 0
        # Deduct 30-min lunch if worked > 5h
        if diff > 5: diff -= 0.5
        return round(diff, 2)
    except Exception:
        return 0

@api_router.post("/attendance")
async def mark_attendance(data: dict, current_user: dict = Depends(get_current_user)):
    """HR-only attendance marking. Idempotent per (user_id, date)."""
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403, detail="Only HR / Admin can mark attendance")
    user_id = data.get("user_id", "")
    att_date = data.get("date") or _ist_today_iso()
    if not user_id: raise HTTPException(status_code=400, detail="user_id required")
    status = data.get("status", "present")  # present | absent | half_day | leave
    login_time = data.get("login_time", "") or ("09:30" if status in ("present", "half_day") else "")
    logout_time = data.get("logout_time", "")

    # 5:30 PM IST gate for logout_time updates
    if logout_time:
        ist_now = _ist_now()
        cutoff = ist_now.replace(hour=17, minute=30, second=0, microsecond=0)
        # Only enforce gate when marking TODAY's attendance
        if att_date == _ist_today_iso() and ist_now < cutoff:
            mins_left = int((cutoff - ist_now).total_seconds() / 60)
            raise HTTPException(status_code=400,
                detail=f"Logout time can only be set after 5:30 PM IST ({mins_left} min remaining)")

    hours = _hours_between(login_time, logout_time) if login_time and logout_time else 0
    record = {
        "user_id": user_id,
        "user_name": data.get("user_name", ""),
        "user_role": data.get("user_role", ""),
        "date": att_date,
        "login_time": login_time,
        "logout_time": logout_time,
        "status": status,
        "hours_worked": hours,
        "marked_by": current_user['id'],
        "marked_by_name": current_user.get('name', ''),
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    existing = await db.attendance.find_one({"user_id": user_id, "date": att_date}, {"_id": 0})
    if existing:
        await db.attendance.update_one({"id": existing['id']}, {"$set": record})
        record['id'] = existing['id']
        record['created_at'] = existing.get('created_at', record['updated_at'])
        return {"attendance": record, "message": "Attendance updated"}
    record['id'] = f"att-{uuid.uuid4().hex[:8]}"
    record['created_at'] = record['updated_at']
    await db.attendance.insert_one(record); record.pop("_id", None)
    return {"attendance": record, "message": "Attendance marked"}

@api_router.get("/attendance")
async def get_attendance(month: str = "", year: str = "", user_id: str = "", date_filter: str = "", current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    query = {}
    if user_id: query["user_id"] = user_id
    if date_filter: query["date"] = date_filter
    elif month and year: query["date"] = {"$regex": f"^{year}-{month.zfill(2)}"}
    records = await db.attendance.find(query, {"_id": 0}).sort("date", -1).to_list(2000)
    return {"records": records}

@api_router.get("/attendance/daily")
async def get_attendance_daily(date_filter: str = "", current_user: dict = Depends(get_current_user)):
    """One row per employee for a given date (defaults to today IST). Includes employees with no record."""
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    target = date_filter or _ist_today_iso()
    # Gather all active employees across role collections (excluding admins)
    employees = []
    for role, coll in ROLE_COLLECTIONS.items():
        if role == 'admin': continue
        users = await db[coll].find({}, {"_id": 0, "id": 1, "name": 1, "email": 1}).to_list(500)
        for u in users:
            u['role'] = role
            employees.append(u)
    # Get existing attendance for target date
    existing = await db.attendance.find({"date": target}, {"_id": 0}).to_list(1000)
    by_uid = {r['user_id']: r for r in existing}
    rows = []
    for emp in employees:
        rec = by_uid.get(emp['id'])
        rows.append({
            "user_id": emp['id'], "user_name": emp.get('name', ''),
            "user_role": emp.get('role', ''), "user_email": emp.get('email', ''),
            "date": target,
            "login_time": rec.get('login_time', '') if rec else '',
            "logout_time": rec.get('logout_time', '') if rec else '',
            "status": rec.get('status', 'unmarked') if rec else 'unmarked',
            "hours_worked": rec.get('hours_worked', 0) if rec else 0,
            "marked_by_name": rec.get('marked_by_name', '') if rec else '',
            "att_id": rec.get('id', '') if rec else ''
        })
    rows.sort(key=lambda r: (r['user_role'], r['user_name']))
    # Compute IST gating info
    ist_now = _ist_now()
    cutoff = ist_now.replace(hour=17, minute=30, second=0, microsecond=0)
    can_set_logout = ist_now >= cutoff or target != _ist_today_iso()
    return {
        "date": target,
        "rows": rows,
        "ist_now": ist_now.strftime("%H:%M"),
        "can_set_logout": can_set_logout,
        "logout_unlock_at": "17:30 IST",
        "summary": {
            "total": len(rows),
            "present": len([r for r in rows if r['status'] == 'present']),
            "half_day": len([r for r in rows if r['status'] == 'half_day']),
            "leave": len([r for r in rows if r['status'] == 'leave']),
            "absent": len([r for r in rows if r['status'] == 'absent']),
            "unmarked": len([r for r in rows if r['status'] == 'unmarked']),
        }
    }

@api_router.get("/attendance/monthly-summary")
async def get_monthly_attendance_summary(month: str = "", year: str = "", current_user: dict = Depends(get_current_user)):
    """Totals per employee for a given month: total hours worked + present/leave/absent days."""
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    ist = _ist_now()
    m = month or str(ist.month)
    y = year or str(ist.year)
    prefix = f"{y}-{m.zfill(2)}"
    records = await db.attendance.find({"date": {"$regex": f"^{prefix}"}}, {"_id": 0}).to_list(5000)
    by_uid = {}
    for r in records:
        uid = r['user_id']
        s = by_uid.setdefault(uid, {
            "user_id": uid, "user_name": r.get('user_name', ''),
            "user_role": r.get('user_role', ''),
            "total_hours": 0, "present_days": 0, "half_days": 0,
            "leave_days": 0, "absent_days": 0, "marked_days": 0
        })
        s['total_hours'] = round(s['total_hours'] + (r.get('hours_worked') or 0), 2)
        s['marked_days'] += 1
        st = r.get('status', '')
        if st == 'present': s['present_days'] += 1
        elif st == 'half_day': s['half_days'] += 1
        elif st == 'leave': s['leave_days'] += 1
        elif st == 'absent': s['absent_days'] += 1
    # Include all employees (even with 0 records)
    for role, coll in ROLE_COLLECTIONS.items():
        if role == 'admin': continue
        users = await db[coll].find({}, {"_id": 0, "id": 1, "name": 1}).to_list(500)
        for u in users:
            if u['id'] not in by_uid:
                by_uid[u['id']] = {
                    "user_id": u['id'], "user_name": u.get('name', ''),
                    "user_role": role, "total_hours": 0, "present_days": 0,
                    "half_days": 0, "leave_days": 0, "absent_days": 0, "marked_days": 0
                }
    summary = sorted(by_uid.values(), key=lambda x: (-x['total_hours'], x['user_name']))
    return {"month": m, "year": y, "summary": summary,
            "totals": {"total_hours": round(sum(s['total_hours'] for s in summary), 2),
                       "total_present": sum(s['present_days'] for s in summary)}}

# Self check-in/check-out — DEPRECATED. Returns 403 to enforce HR-only marking.
@api_router.post("/attendance/check-in")
async def attendance_check_in(current_user: dict = Depends(get_current_user)):
    raise HTTPException(status_code=403, detail="Self check-in disabled. HR will mark your attendance.")

@api_router.post("/attendance/check-out")
async def attendance_check_out(current_user: dict = Depends(get_current_user)):
    raise HTTPException(status_code=403, detail="Self check-out disabled. HR will update your logout time after 5:30 PM IST.")

@api_router.get("/attendance/today")
async def attendance_today(current_user: dict = Depends(get_current_user)):
    today = _ist_today_iso()
    rec = await db.attendance.find_one({"user_id": current_user['id'], "date": today}, {"_id": 0})
    return {"attendance": rec or None, "date": today, "ist_now": _ist_now().strftime("%H:%M")}

# ==================== EMPLOYEE TASK SHEETS ====================
@api_router.post("/employee-tasks")
async def create_employee_task(data: dict, current_user: dict = Depends(get_current_user)):
    task = {"id": f"etask-{uuid.uuid4().hex[:8]}", "user_id": data.get("user_id", current_user['id']),
            "user_name": data.get("user_name", current_user.get('name','')),
            "title": data.get("title",""), "description": data.get("description",""),
            "status": data.get("status","pending"), "date": data.get("date", date.today().isoformat()),
            "completed_at": "", "created_by": current_user['id'],
            "created_at": datetime.now(timezone.utc).isoformat()}
    await db.employee_tasks.insert_one(task); task.pop("_id", None)
    return {"task": task}

@api_router.get("/employee-tasks")
async def get_employee_tasks(user_id: str = "", month: str = "", year: str = "", current_user: dict = Depends(get_current_user)):
    query = {}
    if current_user['role'] not in ['admin', 'hr_manager']:
        query["user_id"] = current_user['id']
    elif user_id:
        query["user_id"] = user_id
    if month and year: query["date"] = {"$regex": f"^{year}-{month.zfill(2)}"}
    tasks = await db.employee_tasks.find(query, {"_id": 0}).sort("date", -1).to_list(500)
    return {"tasks": tasks}

@api_router.put("/employee-tasks/{tid}")
async def update_employee_task(tid: str, data: dict, current_user: dict = Depends(get_current_user)):
    update = {k: v for k, v in data.items() if k not in ["id", "_id"]}
    if data.get("status") == "completed": update["completed_at"] = datetime.now(timezone.utc).isoformat()
    await db.employee_tasks.update_one({"id": tid}, {"$set": update})
    return {"message": "Task updated"}

# ==================== DIGITAL MARKETING CAMPAIGNS ====================
@api_router.post("/campaigns")
async def create_campaign(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'digital_marketing_manager']:
        raise HTTPException(status_code=403)
    camp = {"id": f"camp-{uuid.uuid4().hex[:8]}", "name": data.get("name",""), "manager": data.get("manager",""),
            "objective": data.get("objective","leads"), "budget": float(data.get("budget",0) or 0),
            "daily_budget": float(data.get("daily_budget",0) or 0),
            "weekly_budget": float(data.get("weekly_budget",0) or 0),
            "platform": data.get("platform","meta"),
            "sub_platform": data.get("sub_platform",""),
            "ad_type": data.get("ad_type",""),
            "audience": data.get("audience",""), "start_date": data.get("start_date",""),
            "end_date": data.get("end_date",""),
            "manager_id": data.get("manager_id",""),
            "manager_role": data.get("manager_role",""),
            "manager_name": data.get("manager_name",""),
            "leads_count": 0, "impressions": 0, "messages": 0, "clicks": 0,
            "spend": 0, "conversions": 0, "leads_generated": 0, "website_purchases": 0,
            "status": data.get("status","running"),
            "created_by": current_user['id'], "created_at": datetime.now(timezone.utc).isoformat()}
    await db.campaigns.insert_one(camp); camp.pop("_id", None)
    return {"campaign": camp}

@api_router.get("/campaigns")
async def get_campaigns(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'digital_marketing_manager', 'hr_manager', 'sales_manager', 'district_manager']:
        raise HTTPException(status_code=403)
    return {"campaigns": await db.campaigns.find({}, {"_id": 0}).sort("created_at", -1).to_list(100)}

@api_router.put("/campaigns/{cid}")
async def update_campaign(cid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'digital_marketing_manager']:
        raise HTTPException(status_code=403)
    update = {k: v for k, v in data.items() if k not in ["id", "_id"]}
    await db.campaigns.update_one({"id": cid}, {"$set": update})
    return {"message": "Campaign updated"}

@api_router.delete("/campaigns/{cid}")
async def delete_campaign(cid: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'digital_marketing_manager']:
        raise HTTPException(status_code=403)
    await db.campaigns.delete_one({"id": cid})
    await db.campaign_leads.delete_many({"campaign_id": cid})
    return {"message": "Campaign deleted"}

@api_router.put("/campaign-leads/{lid}")
async def update_campaign_lead(lid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'digital_marketing_manager', 'sales_manager', 'district_manager', 'hr_manager']:
        raise HTTPException(status_code=403)
    update = {k: v for k, v in data.items() if k not in ["id", "_id"]}
    update['updated_at'] = datetime.now(timezone.utc).isoformat()
    await db.campaign_leads.update_one({"id": lid}, {"$set": update})
    # Increment campaign conversions when converted
    if data.get("status") == "converted":
        lead = await db.campaign_leads.find_one({"id": lid}, {"_id": 0})
        if lead and lead.get("campaign_id"):
            await db.campaigns.update_one({"id": lead["campaign_id"]}, {"$inc": {"conversions": 1}})
    return {"message": "Lead updated"}

@api_router.post("/campaign-leads")
async def create_campaign_lead(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'digital_marketing_manager']:
        raise HTTPException(status_code=403)
    lead = {"id": f"clead-{uuid.uuid4().hex[:8]}", "campaign_id": data.get("campaign_id",""),
            "name": data.get("name",""), "phone": data.get("phone",""), "email": data.get("email",""),
            "type": data.get("type","customer"), "department": data.get("department","sales_manager"),
            "status": data.get("status","new"), "notes": data.get("notes",""),
            "assigned_to": data.get("assigned_to",""),
            "created_by": current_user['id'], "created_at": datetime.now(timezone.utc).isoformat()}
    await db.campaign_leads.insert_one(lead); lead.pop("_id", None)
    if data.get("campaign_id"):
        await db.campaigns.update_one({"id": data["campaign_id"]}, {"$inc": {"leads_generated": 1}})
    return {"lead": lead}

@api_router.get("/campaign-leads")
async def get_campaign_leads(department: str = "", current_user: dict = Depends(get_current_user)):
    query = {}
    if department: query["department"] = department
    if current_user['role'] == 'sales_manager': query["department"] = {"$in": ["sales_manager", "telecaller"]}
    elif current_user['role'] == 'district_manager': query["department"] = {"$in": ["district_manager", "agent"]}
    elif current_user['role'] == 'hr_manager': query["department"] = {"$in": ["hr_manager", "hiring"]}
    return {"leads": await db.campaign_leads.find(query, {"_id": 0}).sort("created_at", -1).to_list(500)}

# ==================== CONTACTS BOOK ====================
@api_router.post("/contacts-book")
async def add_contact(data: dict, current_user: dict = Depends(get_current_user)):
    contact = {"id": f"cb-{uuid.uuid4().hex[:8]}", "name": data.get("name",""), "phone": data.get("phone",""),
               "email": data.get("email",""), "category": data.get("category","general"),
               "company": data.get("company",""), "notes": data.get("notes",""),
               "created_by": current_user['id'], "created_at": datetime.now(timezone.utc).isoformat()}
    await db.contacts_book.insert_one(contact); contact.pop("_id", None)
    return {"contact": contact}

@api_router.get("/contacts-book")
async def get_contacts_book(category: str = "", current_user: dict = Depends(get_current_user)):
    query = {}
    if category: query["category"] = category
    return {"contacts": await db.contacts_book.find(query, {"_id": 0}).sort("name", 1).to_list(500)}

@api_router.put("/contacts-book/{cid}")
async def update_contact(cid: str, data: dict, current_user: dict = Depends(get_current_user)):
    update = {k: v for k, v in data.items() if k not in ["id", "_id"]}
    await db.contacts_book.update_one({"id": cid}, {"$set": update})
    return {"message": "Contact updated"}

# ==================== HIRE APPROVAL ====================
@api_router.post("/hiring/approve/{cid}")
async def approve_hire(cid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager', 'sales_manager', 'district_manager', 'social_media_manager']:
        raise HTTPException(status_code=403)
    action = data.get("action", "")
    candidate = await db.hiring_candidates.find_one({"id": cid}, {"_id": 0})
    if not candidate: raise HTTPException(status_code=404)

    # MANAGER SELECTION (intermediate step) — manager recommends, HR does final hire
    if action == "select":
        if current_user['role'] not in ['sales_manager', 'district_manager', 'admin']:
            raise HTTPException(status_code=403, detail="Only managers can select candidates")
        await db.hiring_candidates.update_one({"id": cid}, {"$set": {
            "status": "selected",
            "manager_selected_by": current_user['id'],
            "manager_selected_by_name": current_user.get('name', ''),
            "manager_selected_by_role": current_user['role'],
            "manager_selected_at": datetime.now(timezone.utc).isoformat()
        }})
        # Notify HR for final hire
        await _notify(role="hr_manager",
                      title="Candidate Recommended for Hire",
                      message=f"{current_user.get('name','')} ({current_user['role'].replace('_',' ')}) selected {candidate['name']} for {candidate.get('position','')}. Please complete final hiring.",
                      ntype="success", link="/hr-manager")
        return {"message": f"{candidate['name']} marked as selected. HR will complete final hire."}

    if action == "reject":
        # Manager or HR can reject
        update = {"status": "rejected",
                  "rejected_by": current_user['id'],
                  "rejected_by_name": current_user.get('name', ''),
                  "rejected_at": datetime.now(timezone.utc).isoformat()}
        await db.hiring_candidates.update_one({"id": cid}, {"$set": update})
        return {"message": "Candidate rejected"}

    if action == "hire":
        # FINAL HIRE — only HR / Admin
        if current_user['role'] not in ['admin', 'hr_manager']:
            raise HTTPException(status_code=403, detail="Only HR can complete the final hire")
        position = candidate.get("position", "telecaller")
        role_map = {"telecaller": ("telecallers", "tc", "tc123"), "agent": ("agents", "agent", "agent123"),
                    "telesales": ("telecallers", "tc", "tc123"), "content_developer": ("content_developers", "cd", "cd123"),
                    "district_manager": ("managers", "mgr", "mgr123"), "sales_manager": ("sales_managers", "sm", "sm123")}
        coll, prefix, default_pw = role_map.get(position, ("telecallers", "tc", "tc123"))
        new_id = f"{prefix}-{uuid.uuid4().hex[:6]}"
        new_email = candidate.get('email') or f"{candidate.get('phone','')}@celestaglow.com"
        new_user = {"id": new_id, "name": candidate['name'], "email": new_email,
                    "password_hash": hash_password(default_pw), "phone": candidate.get('phone',''),
                    "salary": data.get('salary', candidate.get('expected_salary', 0)) or 0,
                    "incentive": data.get('incentive', 0) or 0,
                    "commission_earned": 0, "status": "active",
                    "created_at": datetime.now(timezone.utc).isoformat()}
        if coll == "agents": new_user.update({"district": candidate.get('location',''), "area": "", "region_id": "", "inventory": {}, "total_sales": 0})
        if coll == "telecallers": new_user.update({"total_calls": 0, "conversions": 0, "language": ""})
        await db[coll].insert_one(new_user)
        await db.hiring_candidates.update_one({"id": cid}, {"$set": {
            "status": "hired",
            "hired_as_id": new_id,
            "hired_by": current_user['id'],
            "hired_by_name": current_user.get('name', ''),
            "hired_at": datetime.now(timezone.utc).isoformat()
        }})
        await _notify(role="hr_manager", title="New Hire Completed", message=f"{candidate['name']} hired as {position}", ntype="success")
        # Notify the selecting manager too
        if candidate.get('manager_selected_by'):
            await _notify(user_id=candidate['manager_selected_by'],
                          title="Candidate Hired",
                          message=f"HR has completed hiring of {candidate['name']} (your selection)",
                          ntype="success")
        new_user.pop("_id", None); new_user.pop("password_hash", None)
        return {"message": f"{candidate['name']} hired as {position}", "user": new_user}
    return {"message": "No action taken"}

# ==================== RELATIONSHIP CALLS TABLE ====================
@api_router.get("/relationship-calls")
async def get_relationship_calls(current_user: dict = Depends(get_current_user)):
    today = date.today().isoformat()
    role = current_user['role']
    query = {"$or": [{"next_relationship_date": {"$lte": today, "$ne": ""}}, {"next_repeat_order_date": {"$lte": today, "$ne": ""}}]}
    if role in ['telecaller', 'agent']: query["assigned_to"] = current_user['id']
    leads = await db.leads.find(query, {"_id": 0}).to_list(500)
    rel_calls = [{"id": l['id'], "name": l.get('name',''), "phone": l.get('phone_number',''),
                  "order_date": l.get('last_order_date',''), "product": l.get('interested_products',''),
                  "staff": l.get('assigned_to',''), "type": "relationship" if l.get('next_relationship_date','') <= today else "repeat",
                  "due_date": l.get('next_relationship_date','') or l.get('next_repeat_order_date',''),
                  "status": "called" if l.get('callback_done') else "pending"} for l in leads]
    stats = {"pending": len([c for c in rel_calls if c['status']=='pending']),
             "called": len([c for c in rel_calls if c['status']=='called']),
             "total": len(rel_calls)}
    return {"calls": rel_calls, "stats": stats}

@api_router.put("/relationship-calls/{lid}/mark-called")
async def mark_relationship_called(lid: str, data: dict, current_user: dict = Depends(get_current_user)):
    update = {"callback_done": True, "updated_at": datetime.now(timezone.utc).isoformat()}
    if data.get("remarks"): update["customer_remarks"] = data["remarks"]
    if data.get("ordered"):
        update["next_repeat_order_date"] = (date.today() + timedelta(days=30)).isoformat()
        update["next_relationship_date"] = (date.today() + timedelta(days=15)).isoformat()
    await db.leads.update_one({"id": lid}, {"$set": update})
    return {"message": "Marked as called"}

# ==================== ALL-USERS ACCESS UPDATE ====================
@api_router.get("/team-members")
async def get_team_members(current_user: dict = Depends(get_current_user)):
    """Get team members based on role hierarchy"""
    role = current_user['role']
    members = []
    if role in ['district_manager', 'assistant_district_manager']:
        agents = await db.agents.find({}, {"_id": 0, "password_hash": 0}).to_list(100)
        for a in agents: a['role'] = 'agent'
        adms = await db.assistant_district_managers.find({}, {"_id": 0, "password_hash": 0}).to_list(50)
        for a in adms: a['role'] = 'assistant_district_manager'
        members = agents + adms
    elif role in ['sales_manager', 'assistant_sales_manager']:
        tcs = await db.telecallers.find({}, {"_id": 0, "password_hash": 0}).to_list(100)
        for t in tcs: t['role'] = 'telecaller'
        asms = await db.assistant_sales_managers.find({}, {"_id": 0, "password_hash": 0}).to_list(50)
        for a in asms: a['role'] = 'assistant_sales_manager'
        members = tcs + asms
    return {"members": members}


# ==================== DELETE ORDER WITH PASSWORD ====================
@api_router.delete("/orders/{oid}")
async def delete_order(oid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin']:
        raise HTTPException(status_code=403)
    await check_delete_password(data.get("password", ""), current_user)
    await db.orders.delete_one({"id": oid})
    await db.commissions.delete_many({"order_id": oid})
    return {"message": f"Order {oid} deleted"}

# ==================== HR CALL LOG (legacy POST kept for backward compat) ====================
@api_router.post("/hr/call-log")
async def hr_log_call(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    log = {"id": f"hrcall-{uuid.uuid4().hex[:8]}", "candidate_name": data.get("candidate_name",""),
           "phone": data.get("phone",""), "role_applied": data.get("role_applied",""),
           "source": data.get("source",""), "status": data.get("status","contacted"),
           "interview_status": data.get("interview_status","pending"),
           "remarks": data.get("remarks",""), "forward_to": data.get("forward_to",""),
           "next_follow_up": data.get("next_follow_up",""),
           "contact_name": data.get("candidate_name",""), "purpose": "candidate_followup",
           "outcome": data.get("status","contacted"), "duration_min": 0,
           "linked_candidate_id": "", "next_action": data.get("remarks",""),
           "next_action_date": data.get("next_follow_up",""),
           "notes": data.get("remarks",""), "call_date": date.today().isoformat(),
           "caller_id": current_user['id'], "caller_name": current_user.get('name',''),
           "created_by": current_user['id'], "created_by_name": current_user.get('name',''),
           "created_at": datetime.now(timezone.utc).isoformat()}
    await db.hr_call_logs.insert_one(log); log.pop("_id", None)
    return {"call_log": log}

@api_router.put("/hr/call-log/{lid}")
async def update_hr_call_log(lid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    update = {k: v for k, v in data.items() if k not in ["id", "_id"]}
    update["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.hr_call_logs.update_one({"id": lid}, {"$set": update})
    return {"message": "Updated"}

# ==================== DEFAULT TASK SHEETS PER ROLE ====================
DEFAULT_ROLE_TASKS = {
    "telecaller": ["Make 30+ calls daily", "Log every call with status and remarks", "Follow up on interested leads within 24h", "Update lead status after each call", "Create orders for interested customers", "Track repeat orders (30-day cycle)", "Maintain relationship calls (15-day cycle)"],
    "agent": ["Visit assigned localities daily", "Create orders during home visits", "Collect payments and upload proofs", "Follow up repeat orders every 30 days", "Build customer relationships (15-day visits)", "Report daily to District Manager", "Maintain product knowledge"],
    "district_manager": ["Monitor agent performance daily", "Review pending orders", "Track repeat orders across team", "Call agents to discuss targets", "Approve/reject orders", "Review agent rankings weekly", "Submit fund requests as needed"],
    "assistant_district_manager": ["Monitor assigned agents", "Create orders like an agent", "Track agent repeat orders", "Report to District Manager", "Review team commissions"],
    "sales_manager": ["Monitor telecaller performance", "Review call stats and conversions", "Track repeat order targets", "Create instruction sheets", "Assign tasks to telecallers", "Review monthly projections"],
    "assistant_sales_manager": ["Monitor assigned telecallers", "Track call conversions", "Report to Sales Manager", "Review telecaller commissions"],
    "hr_manager": ["Process monthly payroll", "Mark daily attendance", "Handle leave requests", "Track hiring pipeline", "Send official communications", "Monitor employee task completion", "Review department productivity"],
    "finance_manager": ["Approve/reject expenses", "Process fund requests", "Manage cash vs bank balance", "Record external revenue", "Review P&L monthly", "Process payroll payments"],
    "social_media_manager": ["Create content pillars", "Write scripts for content team", "Assign tasks to content developer", "Monitor influencer outreach", "Track content production pipeline", "Review and approve final content"],
    "content_developer": ["Review assigned scripts/briefs", "Shoot video content", "Edit raw footage", "Create graphic designs", "Upload links to Google Drive", "Mark content as posted with link"],
    "inhouse_telecaller": ["Find and contact influencers", "Track influencer responses", "Log hiring candidates", "Set daily call goals", "Follow up on interested influencers/candidates"],
    "inventory_manager": ["Process new orders daily", "Mark orders as shipped", "Mark orders as delivered", "Track not-shipped orders", "Coordinate deliveries"],
    "digital_marketing_manager": ["Create and manage campaigns", "Distribute leads to departments", "Track campaign performance", "Generate daily/monthly reports"]
}

@api_router.get("/employee-tasks/defaults/{role}")
async def get_default_tasks(role: str, current_user: dict = Depends(get_current_user)):
    return {"tasks": DEFAULT_ROLE_TASKS.get(role, [])}

@api_router.post("/employee-tasks/seed/{user_id}")
async def seed_employee_tasks(user_id: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']:
        raise HTTPException(status_code=403)
    role = data.get("role", "")
    user_name = data.get("user_name", "")
    tasks_list = DEFAULT_ROLE_TASKS.get(role, [])
    today = date.today().isoformat()
    for t in tasks_list:
        task = {"id": f"etask-{uuid.uuid4().hex[:8]}", "user_id": user_id, "user_name": user_name,
                "title": t, "description": "", "status": "pending", "date": today,
                "completed_at": "", "created_by": current_user['id'],
                "created_at": datetime.now(timezone.utc).isoformat()}
        await db.employee_tasks.insert_one(task)
    return {"message": f"Seeded {len(tasks_list)} tasks for {user_name}"}

# ==================== BATCH 2-6: ALL NEW ENDPOINTS ====================

# ----- SMM ↔ Content Developer DIRECT ASSIGNMENT (script/post/reel/edit/design — any type) -----
@api_router.post("/content-assignments")
async def create_content_assignment(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'social_media_manager', 'content_strategist']: raise HTTPException(status_code=403)
    asn = {"id": f"casn-{uuid.uuid4().hex[:8]}",
           "title": data.get("title",""), "description": data.get("description",""),
           "content_type": data.get("content_type","reel"),  # reel | post | story | video | script | design | edit | other
           "platform": data.get("platform","instagram"),
           "script": data.get("script",""), "brief": data.get("brief",""),
           "reference_links": data.get("reference_links",""),
           "assigned_to": data.get("assigned_to",""), "assigned_to_name": data.get("assigned_to_name",""),
           "assigned_by": current_user['id'], "assigned_by_name": current_user.get('name',''),
           "assigned_by_role": current_user['role'],
           "priority": data.get("priority","medium"),
           "deadline": data.get("deadline",""),
           "status": "assigned",  # assigned | in_progress | submitted | approved | revision | completed
           "completion_link": "", "completion_notes": "",
           "feedback": "", "revision_count": 0,
           "created_at": datetime.now(timezone.utc).isoformat()}
    await db.content_assignments.insert_one(asn); asn.pop("_id", None)
    if asn['assigned_to']:
        await _notify(user_id=asn['assigned_to'],
                      title="New Content Assignment",
                      message=f"{asn['assigned_by_name']} assigned: {asn['title']} ({asn['content_type']})",
                      ntype="info", link="/content-developer")
    return {"assignment": asn}

@api_router.get("/content-assignments")
async def get_content_assignments(current_user: dict = Depends(get_current_user)):
    role = current_user['role']
    uid = current_user['id']
    if role in ['admin']:
        q = {}
    elif role in ['social_media_manager', 'content_strategist']:
        q = {"assigned_by": uid}
    elif role == 'content_developer':
        q = {"assigned_to": uid}
    else:
        raise HTTPException(status_code=403)
    items = await db.content_assignments.find(q, {"_id": 0}).sort("created_at", -1).to_list(300)
    stats = {"total": len(items),
             "assigned": len([i for i in items if i['status']=='assigned']),
             "in_progress": len([i for i in items if i['status']=='in_progress']),
             "submitted": len([i for i in items if i['status']=='submitted']),
             "completed": len([i for i in items if i['status']=='completed']),
             "revision": len([i for i in items if i['status']=='revision'])}
    return {"assignments": items, "stats": stats}

@api_router.put("/content-assignments/{aid}")
async def update_content_assignment(aid: str, data: dict, current_user: dict = Depends(get_current_user)):
    asn = await db.content_assignments.find_one({"id": aid}, {"_id": 0})
    if not asn: raise HTTPException(status_code=404)
    role = current_user['role']
    uid = current_user['id']
    # Permissions: assignee can update status/completion, assigner can give feedback/approve, admin all
    update = {k: v for k, v in data.items() if k not in ["id","_id","assigned_to","assigned_by","created_at"]}
    if role == 'content_developer' and asn['assigned_to'] != uid: raise HTTPException(status_code=403)
    if role in ['social_media_manager','content_strategist'] and asn['assigned_by'] != uid and role != 'admin':
        if role != 'admin': raise HTTPException(status_code=403)
    update["updated_at"] = datetime.now(timezone.utc).isoformat()
    if update.get("status") == "revision":
        update["revision_count"] = (asn.get("revision_count", 0) or 0) + 1
    await db.content_assignments.update_one({"id": aid}, {"$set": update})
    # Cross-notifications
    new_status = update.get("status")
    if new_status and role == 'content_developer':
        # CD updated → notify assigner
        await _notify(user_id=asn['assigned_by'],
                      title=f"Content {new_status.replace('_',' ').title()}",
                      message=f"{current_user.get('name','')} updated '{asn['title']}' to {new_status}",
                      ntype="info" if new_status != "submitted" else "success",
                      link="/social-media")
    elif new_status in ("revision","approved","completed") and role in ('social_media_manager','content_strategist','admin'):
        # Assigner gave feedback → notify CD
        await _notify(user_id=asn['assigned_to'],
                      title=f"Content {new_status.replace('_',' ').title()}",
                      message=f"{current_user.get('name','')}: {update.get('feedback','')[:100]}",
                      ntype="warning" if new_status == "revision" else "success",
                      link="/content-developer")
    return {"message": "Updated"}

@api_router.delete("/content-assignments/{aid}")
async def delete_content_assignment(aid: str, current_user: dict = Depends(get_current_user)):
    asn = await db.content_assignments.find_one({"id": aid}, {"_id": 0})
    if not asn: raise HTTPException(status_code=404)
    if current_user['role'] != 'admin' and asn['assigned_by'] != current_user['id']:
        raise HTTPException(status_code=403)
    await db.content_assignments.delete_one({"id": aid})
    return {"message": "Deleted"}

# Get list of content developers for SMM/strategist dropdown
@api_router.get("/content-developers")
async def list_content_devs(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','social_media_manager','content_strategist','hr_manager']:
        raise HTTPException(status_code=403)
    cds = await db.content_developers.find({}, {"_id": 0, "id": 1, "name": 1, "email": 1}).to_list(50)
    return {"content_developers": cds}

# ----- DIGITAL MARKETING: per-day metrics per campaign (Meta vs Google etc.) -----
@api_router.post("/campaigns/{cid}/daily-metrics")
async def add_daily_metric(cid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'digital_marketing_manager']: raise HTTPException(status_code=403)
    # Validate campaign exists
    campaign = await db.campaigns.find_one({"id": cid}, {"_id": 0})
    if not campaign: raise HTTPException(status_code=404, detail="Campaign not found")
    metric_date = data.get("date", date.today().isoformat())
    # Upsert per (campaign_id, date)
    rec = {"id": f"dm-{uuid.uuid4().hex[:8]}", "campaign_id": cid,
           "date": metric_date,
           "leads": int(data.get("leads", 0)), "impressions": int(data.get("impressions", 0)),
           "messages": int(data.get("messages", 0)), "clicks": int(data.get("clicks", 0)),
           "spend": float(data.get("spend", 0)), "conversions": int(data.get("conversions", 0)),
           "reach": int(data.get("reach", 0)), "engagement": int(data.get("engagement", 0)),
           "notes": data.get("notes", ""),
           "logged_by": current_user['id'], "logged_by_name": current_user.get('name',''),
           "created_at": datetime.now(timezone.utc).isoformat()}
    await db.campaign_daily_metrics.update_one({"campaign_id": cid, "date": metric_date},
                                               {"$set": rec}, upsert=True)
    # Roll up totals on the campaign for quick KPIs
    pipeline = [{"$match": {"campaign_id": cid}},
                {"$group": {"_id": "$campaign_id",
                            "total_leads": {"$sum": "$leads"},
                            "total_impressions": {"$sum": "$impressions"},
                            "total_messages": {"$sum": "$messages"},
                            "total_clicks": {"$sum": "$clicks"},
                            "total_spend": {"$sum": "$spend"},
                            "total_conversions": {"$sum": "$conversions"}}}]
    agg = await db.campaign_daily_metrics.aggregate(pipeline).to_list(1)
    if agg:
        a = agg[0]
        await db.campaigns.update_one({"id": cid}, {"$set": {
            "leads_count": a['total_leads'], "impressions": a['total_impressions'],
            "messages": a['total_messages'], "clicks": a['total_clicks'],
            "spend": a['total_spend'], "conversions": a['total_conversions']}})
    return {"metric": rec}

@api_router.get("/campaigns/{cid}/daily-metrics")
async def get_daily_metrics(cid: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'digital_marketing_manager']: raise HTTPException(status_code=403)
    rows = await db.campaign_daily_metrics.find({"campaign_id": cid}, {"_id": 0}).sort("date", -1).to_list(365)
    totals = {"leads": sum(r['leads'] for r in rows), "impressions": sum(r['impressions'] for r in rows),
              "messages": sum(r['messages'] for r in rows), "clicks": sum(r['clicks'] for r in rows),
              "spend": round(sum(r['spend'] for r in rows), 2),
              "conversions": sum(r['conversions'] for r in rows),
              "ctr": round((sum(r['clicks'] for r in rows) / sum(r['impressions'] for r in rows) * 100), 2) if sum(r['impressions'] for r in rows) else 0,
              "cpl": round(sum(r['spend'] for r in rows) / sum(r['leads'] for r in rows), 2) if sum(r['leads'] for r in rows) else 0}
    return {"metrics": rows, "totals": totals}

@api_router.post("/campaigns/quick-update")
async def quick_update_metrics(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'digital_marketing_manager']: raise HTTPException(status_code=403)
    metric_date = data.get("date", date.today().isoformat())
    updates = data.get("updates", [])  # [{campaign_id, leads, impressions, messages, clicks, spend, conversions}]
    saved = 0
    for u in updates:
        cid = u.get("campaign_id")
        if not cid: continue
        campaign = await db.campaigns.find_one({"id": cid}, {"_id": 0})
        if not campaign: continue
        rec = {"id": f"dm-{uuid.uuid4().hex[:8]}", "campaign_id": cid, "date": metric_date,
               "leads": int(u.get("leads", 0)), "impressions": int(u.get("impressions", 0)),
               "messages": int(u.get("messages", 0)), "clicks": int(u.get("clicks", 0)),
               "spend": float(u.get("spend", 0)), "conversions": int(u.get("conversions", 0)),
               "reach": int(u.get("reach", 0)), "engagement": int(u.get("engagement", 0)),
               "notes": u.get("notes", ""),
               "logged_by": current_user['id'], "logged_by_name": current_user.get('name',''),
               "created_at": datetime.now(timezone.utc).isoformat()}
        await db.campaign_daily_metrics.update_one({"campaign_id": cid, "date": metric_date},
                                                   {"$set": rec}, upsert=True)
        # Roll up
        pipeline = [{"$match": {"campaign_id": cid}},
                    {"$group": {"_id": "$campaign_id",
                                "total_leads": {"$sum": "$leads"},
                                "total_impressions": {"$sum": "$impressions"},
                                "total_messages": {"$sum": "$messages"},
                                "total_clicks": {"$sum": "$clicks"},
                                "total_spend": {"$sum": "$spend"},
                                "total_conversions": {"$sum": "$conversions"}}}]
        agg = await db.campaign_daily_metrics.aggregate(pipeline).to_list(1)
        if agg:
            a = agg[0]
            await db.campaigns.update_one({"id": cid}, {"$set": {
                "leads_count": a['total_leads'], "impressions": a['total_impressions'],
                "messages": a['total_messages'], "clicks": a['total_clicks'],
                "spend": a['total_spend'], "conversions": a['total_conversions']}})
        saved += 1
    return {"saved": saved, "date": metric_date}

# Aggregate metrics for dashboard overview (today, last 7 days)
@api_router.get("/campaigns/overview")
async def campaigns_overview(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'digital_marketing_manager']: raise HTTPException(status_code=403)
    today = date.today().isoformat()
    last_7 = [(date.today() - timedelta(days=i)).isoformat() for i in range(7)]
    today_metrics = await db.campaign_daily_metrics.find({"date": today}, {"_id": 0}).to_list(500)
    week_metrics = await db.campaign_daily_metrics.find({"date": {"$in": last_7}}, {"_id": 0}).to_list(2000)
    def sum_field(lst, f): return sum((x.get(f, 0) or 0) for x in lst)
    today_t = {"leads": sum_field(today_metrics, "leads"),
               "impressions": sum_field(today_metrics, "impressions"),
               "messages": sum_field(today_metrics, "messages"),
               "spend": round(sum_field(today_metrics, "spend"), 2),
               "conversions": sum_field(today_metrics, "conversions")}
    week_t = {"leads": sum_field(week_metrics, "leads"),
              "impressions": sum_field(week_metrics, "impressions"),
              "messages": sum_field(week_metrics, "messages"),
              "spend": round(sum_field(week_metrics, "spend"), 2),
              "conversions": sum_field(week_metrics, "conversions")}
    week_t["cpl"] = round(week_t["spend"] / week_t["leads"], 2) if week_t["leads"] else 0
    # Per-day chart for last 7 days
    daily_chart = []
    for d in reversed(last_7):
        day_rows = [m for m in week_metrics if m["date"] == d]
        daily_chart.append({"date": d, "leads": sum_field(day_rows,"leads"),
                            "spend": round(sum_field(day_rows,"spend"), 2),
                            "messages": sum_field(day_rows,"messages")})
    return {"today": today_t, "week": week_t, "chart": daily_chart}

# Group all campaigns by platform (Meta/Google/etc.)
@api_router.get("/campaigns/by-platform")
async def campaigns_by_platform(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'digital_marketing_manager']: raise HTTPException(status_code=403)
    campaigns = await db.campaigns.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
    # Map subplatform → parent (Meta = facebook+instagram+whatsapp; Google = google+youtube)
    def parent_of(p):
        p = (p or "other").lower()
        if p in ("facebook","instagram","whatsapp","meta"): return "meta"
        if p in ("google","youtube","youtube_ads","gads"): return "google"
        return p
    groups = {}
    for c in campaigns:
        parent = parent_of(c.get("platform"))
        groups.setdefault(parent, {"platform": parent, "campaigns": [], "total_spend": 0, "total_leads": 0, "total_impressions": 0, "total_messages": 0, "total_conversions": 0})
        groups[parent]["campaigns"].append(c)
        groups[parent]["total_spend"] += float(c.get("spend", 0) or 0)
        groups[parent]["total_leads"] += int(c.get("leads_count", 0) or 0)
        groups[parent]["total_impressions"] += int(c.get("impressions", 0) or 0)
        groups[parent]["total_messages"] += int(c.get("messages", 0) or 0)
        groups[parent]["total_conversions"] += int(c.get("conversions", 0) or 0)
    return {"groups": list(groups.values())}

# ----- Helper: notify user/role -----
async def _notify(*, user_id: str = "", role: str = "", title: str = "", message: str = "", ntype: str = "info", link: str = ""):
    try:
        await db.notifications.insert_one({"id": f"ntf-{uuid.uuid4().hex[:8]}",
            "user_id": user_id, "role": role, "title": title, "message": message,
            "type": ntype, "link": link, "read": False,
            "created_at": datetime.now(timezone.utc).isoformat()})
    except Exception: pass

# ----- HR: Leave Balance, Birthdays, Resignation, Document Preview -----
@api_router.get("/leaves/balance")
async def get_leave_balance(user_id: str = "", current_user: dict = Depends(get_current_user)):
    target_id = user_id if (user_id and current_user['role'] in ['admin','hr_manager']) else current_user['id']
    bal = await db.leave_balances.find_one({"user_id": target_id}, {"_id": 0})
    if not bal:
        bal = {"user_id": target_id, "casual": 12, "sick": 6, "earned": 12, "casual_used": 0, "sick_used": 0, "earned_used": 0}
    used = await db.leave_requests.find({"user_id": target_id, "status": "approved"}, {"_id": 0}).to_list(200)
    bal['casual_used'] = sum(u.get('days', 1) for u in used if u.get('leave_type') == 'casual')
    bal['sick_used'] = sum(u.get('days', 1) for u in used if u.get('leave_type') == 'sick')
    bal['earned_used'] = sum(u.get('days', 1) for u in used if u.get('leave_type') == 'earned')
    return {"balance": bal}

@api_router.put("/leaves/balance/{user_id}")
async def update_leave_balance(user_id: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']: raise HTTPException(status_code=403)
    data['user_id'] = user_id
    await db.leave_balances.update_one({"user_id": user_id}, {"$set": data}, upsert=True)
    return {"message": "Updated"}

@api_router.get("/employees/birthdays")
async def get_birthdays(current_user: dict = Depends(get_current_user)):
    today = date.today()
    today_md = today.strftime("%m-%d")
    upcoming = []; today_list = []
    for coll in ROLE_COLLECTIONS.values():
        async for u in db[coll].find({}, {"_id": 0, "id": 1, "name": 1, "email": 1, "dob": 1, "joining_date": 1, "role": 1}):
            if u.get('dob'):
                try:
                    md = u['dob'][5:10]
                    if md == today_md: today_list.append({**u, "type": "birthday"})
                except Exception: pass
            if u.get('joining_date'):
                try:
                    md = u['joining_date'][5:10]
                    yrs = today.year - int(u['joining_date'][:4])
                    if md == today_md and yrs > 0: today_list.append({**u, "type": "anniversary", "years": yrs})
                except Exception: pass
    return {"today": today_list, "upcoming": upcoming}

@api_router.post("/resignations")
async def create_resignation(data: dict, current_user: dict = Depends(get_current_user)):
    r = {"id": f"res-{uuid.uuid4().hex[:8]}", "user_id": data.get("user_id", current_user['id']),
         "user_name": data.get("user_name", current_user.get('name','')),
         "reason": data.get("reason",""), "notice_days": data.get("notice_days", 30),
         "last_working_day": data.get("last_working_day",""), "status": "pending",
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.resignations.insert_one(r); r.pop("_id", None)
    return {"resignation": r}

@api_router.get("/resignations")
async def get_resignations(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']: raise HTTPException(status_code=403)
    return {"resignations": await db.resignations.find({}, {"_id": 0}).sort("created_at", -1).to_list(200)}

@api_router.put("/resignations/{rid}")
async def update_resignation(rid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']: raise HTTPException(status_code=403)
    await db.resignations.update_one({"id": rid}, {"$set": data})
    return {"message": "Updated"}

# ----- FINANCE: GST, Vendor ledger, Recurring expenses, Export -----
@api_router.post("/finance/gst")
async def add_gst(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'finance_manager']: raise HTTPException(status_code=403)
    gst = {"id": f"gst-{uuid.uuid4().hex[:8]}", "type": data.get("type","sale"),
           "amount": float(data.get("amount", 0)), "rate": float(data.get("rate", 18)),
           "gst_amount": float(data.get("amount", 0)) * float(data.get("rate", 18)) / 100,
           "ref_no": data.get("ref_no", ""), "notes": data.get("notes", ""),
           "date": data.get("date", date.today().isoformat()),
           "created_at": datetime.now(timezone.utc).isoformat()}
    await db.gst_entries.insert_one(gst); gst.pop("_id", None)
    return {"gst": gst}

@api_router.get("/finance/gst")
async def get_gst(month: str = "", year: str = "", current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'finance_manager']: raise HTTPException(status_code=403)
    q = {}
    if month and year: q["date"] = {"$regex": f"^{year}-{month.zfill(2)}"}
    entries = await db.gst_entries.find(q, {"_id": 0}).sort("date", -1).to_list(500)
    out_total = sum(e['gst_amount'] for e in entries if e['type'] == 'sale')
    in_total = sum(e['gst_amount'] for e in entries if e['type'] == 'purchase')
    return {"entries": entries, "output_gst": round(out_total, 2), "input_gst": round(in_total, 2), "net_payable": round(out_total - in_total, 2)}

@api_router.post("/vendors")
async def create_vendor(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'finance_manager', 'inventory_manager']: raise HTTPException(status_code=403)
    v = {"id": f"vnd-{uuid.uuid4().hex[:8]}", "name": data.get("name",""),
         "contact": data.get("contact", ""), "phone": data.get("phone", ""), "email": data.get("email", ""),
         "address": data.get("address", ""), "gst_number": data.get("gst_number", ""),
         "category": data.get("category", "supplier"), "balance": float(data.get("balance", 0)),
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.vendors.insert_one(v); v.pop("_id", None)
    return {"vendor": v}

@api_router.get("/vendors")
async def get_vendors(current_user: dict = Depends(get_current_user)):
    return {"vendors": await db.vendors.find({}, {"_id": 0}).sort("created_at", -1).to_list(200)}

@api_router.post("/vendors/{vid}/transaction")
async def vendor_transaction(vid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'finance_manager']: raise HTTPException(status_code=403)
    t = {"id": f"vtxn-{uuid.uuid4().hex[:8]}", "vendor_id": vid,
         "type": data.get("type", "payment"), "amount": float(data.get("amount", 0)),
         "notes": data.get("notes", ""), "date": data.get("date", date.today().isoformat()),
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.vendor_transactions.insert_one(t); t.pop("_id", None)
    delta = -t['amount'] if t['type'] == 'payment' else t['amount']
    await db.vendors.update_one({"id": vid}, {"$inc": {"balance": delta}})
    return {"transaction": t}

@api_router.get("/vendors/{vid}/ledger")
async def vendor_ledger(vid: str, current_user: dict = Depends(get_current_user)):
    return {"transactions": await db.vendor_transactions.find({"vendor_id": vid}, {"_id": 0}).sort("date", -1).to_list(200)}

@api_router.post("/finance/recurring")
async def create_recurring(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'finance_manager']: raise HTTPException(status_code=403)
    r = {"id": f"rec-{uuid.uuid4().hex[:8]}", "name": data.get("name",""),
         "category": data.get("category", "rent"), "amount": float(data.get("amount", 0)),
         "frequency": data.get("frequency", "monthly"),
         "next_due_date": data.get("next_due_date", ""), "active": True,
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.recurring_expenses.insert_one(r); r.pop("_id", None)
    return {"recurring": r}

@api_router.get("/finance/recurring")
async def get_recurring(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'finance_manager']: raise HTTPException(status_code=403)
    return {"recurring": await db.recurring_expenses.find({}, {"_id": 0}).sort("created_at", -1).to_list(100)}

@api_router.delete("/finance/recurring/{rid}")
async def delete_recurring(rid: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'finance_manager']: raise HTTPException(status_code=403)
    await db.recurring_expenses.delete_one({"id": rid})
    return {"message": "Deleted"}

# ----- INVENTORY: Stock, Low-stock alerts, PO, Returns -----
@api_router.put("/products/{pid}/stock")
async def update_stock(pid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'inventory_manager']: raise HTTPException(status_code=403)
    await db.products.update_one({"id": pid}, {"$set": {"stock": int(data.get("stock", 0)),
        "low_stock_threshold": int(data.get("low_stock_threshold", 10)),
        "stock_updated_at": datetime.now(timezone.utc).isoformat()}})
    return {"message": "Stock updated"}

@api_router.get("/products/low-stock")
async def low_stock(current_user: dict = Depends(get_current_user)):
    products = await db.products.find({}, {"_id": 0}).to_list(500)
    low = [p for p in products if (p.get("stock", 0) or 0) <= (p.get("low_stock_threshold", 10) or 10)]
    return {"products": low, "count": len(low)}

@api_router.post("/purchase-orders")
async def create_po(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'inventory_manager', 'finance_manager']: raise HTTPException(status_code=403)
    po = {"id": f"po-{uuid.uuid4().hex[:8]}", "vendor_id": data.get("vendor_id", ""),
          "vendor_name": data.get("vendor_name", ""), "items": data.get("items", []),
          "total_amount": float(data.get("total_amount", 0)), "status": "pending",
          "expected_date": data.get("expected_date", ""),
          "created_at": datetime.now(timezone.utc).isoformat(), "created_by": current_user['id']}
    await db.purchase_orders.insert_one(po); po.pop("_id", None)
    return {"po": po}

@api_router.get("/purchase-orders")
async def get_pos(current_user: dict = Depends(get_current_user)):
    return {"pos": await db.purchase_orders.find({}, {"_id": 0}).sort("created_at", -1).to_list(200)}

@api_router.put("/purchase-orders/{pid}")
async def update_po(pid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'inventory_manager', 'finance_manager']: raise HTTPException(status_code=403)
    await db.purchase_orders.update_one({"id": pid}, {"$set": data})
    return {"message": "Updated"}

@api_router.post("/returns")
async def create_return(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'inventory_manager', 'agent', 'district_manager']: raise HTTPException(status_code=403)
    r = {"id": f"ret-{uuid.uuid4().hex[:8]}", "order_id": data.get("order_id", ""),
         "reason": data.get("reason", ""), "type": data.get("type", "return"),
         "amount": float(data.get("amount", 0)), "status": "pending",
         "notes": data.get("notes", ""),
         "created_at": datetime.now(timezone.utc).isoformat(), "created_by": current_user['id']}
    await db.returns_rto.insert_one(r); r.pop("_id", None)
    return {"return": r}

@api_router.get("/returns")
async def get_returns(current_user: dict = Depends(get_current_user)):
    return {"returns": await db.returns_rto.find({}, {"_id": 0}).sort("created_at", -1).to_list(200)}

@api_router.put("/returns/{rid}")
async def update_return(rid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'inventory_manager', 'finance_manager']: raise HTTPException(status_code=403)
    await db.returns_rto.update_one({"id": rid}, {"$set": data})
    return {"message": "Updated"}

# ----- DIGITAL MARKETING: Platform breakdown -----
@api_router.get("/campaigns/analytics")
async def campaign_analytics(month: str = "", year: str = "", current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'digital_marketing_manager']: raise HTTPException(status_code=403)
    q = {}
    if month and year: q["created_at"] = {"$regex": f"^{year}-{month.zfill(2)}"}
    campaigns = await db.campaigns.find(q, {"_id": 0}).to_list(500)
    leads_all = await db.campaign_leads.find({}, {"_id": 0}).to_list(2000)
    # Group by platform
    plats = {}
    for c in campaigns:
        p = c.get("platform", "other")
        plats.setdefault(p, {"platform": p, "spend": 0, "leads": 0, "conversions": 0, "revenue": 0})
        plats[p]["spend"] += float(c.get("budget", 0) or 0)
        plats[p]["leads"] += int(c.get("leads_count", 0) or 0)
        plats[p]["conversions"] += int(c.get("conversions", 0) or 0)
    # Compute metrics per platform
    for p in plats.values():
        p["cpl"] = round(p["spend"] / p["leads"], 2) if p["leads"] else 0
        p["conversion_rate"] = round((p["conversions"] / p["leads"]) * 100, 2) if p["leads"] else 0
    total_spend = sum(p['spend'] for p in plats.values())
    total_leads = sum(p['leads'] for p in plats.values())
    total_conv = sum(p['conversions'] for p in plats.values())
    return {"platforms": list(plats.values()),
            "summary": {"total_spend": total_spend, "total_leads": total_leads, "total_conversions": total_conv,
                       "overall_cpl": round(total_spend / total_leads, 2) if total_leads else 0,
                       "overall_cvr": round((total_conv / total_leads) * 100, 2) if total_leads else 0}}

# ----- SOCIAL MEDIA: Calendar, Influencer add/edit, Post analytics -----
@api_router.post("/content-calendar")
async def add_calendar(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'social_media_manager', 'content_strategist']: raise HTTPException(status_code=403)
    e = {"id": f"cal-{uuid.uuid4().hex[:8]}", "title": data.get("title",""),
         "platform": data.get("platform", "instagram"), "content_type": data.get("content_type", "post"),
         "scheduled_date": data.get("scheduled_date", ""), "status": data.get("status", "scheduled"),
         "assigned_to": data.get("assigned_to", ""), "notes": data.get("notes", ""),
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.content_calendar.insert_one(e); e.pop("_id", None)
    return {"entry": e}

@api_router.get("/content-calendar")
async def get_calendar(current_user: dict = Depends(get_current_user)):
    return {"entries": await db.content_calendar.find({}, {"_id": 0}).sort("scheduled_date", 1).to_list(500)}

@api_router.put("/content-calendar/{cid}")
async def update_calendar(cid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'social_media_manager', 'content_strategist']: raise HTTPException(status_code=403)
    await db.content_calendar.update_one({"id": cid}, {"$set": data})
    return {"message": "Updated"}

@api_router.delete("/content-calendar/{cid}")
async def delete_calendar(cid: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'social_media_manager']: raise HTTPException(status_code=403)
    await db.content_calendar.delete_one({"id": cid})
    return {"message": "Deleted"}

@api_router.put("/influencers/{iid}")
async def update_influencer(iid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'social_media_manager', 'inhouse_telecaller']: raise HTTPException(status_code=403)
    await db.influencer_outreach.update_one({"id": iid}, {"$set": data})
    return {"message": "Updated"}

@api_router.delete("/influencers/{iid}")
async def delete_influencer(iid: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'social_media_manager']: raise HTTPException(status_code=403)
    await db.influencer_outreach.delete_one({"id": iid})
    return {"message": "Deleted"}

@api_router.post("/posts/{pid}/metrics")
async def update_post_metrics(pid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'social_media_manager', 'content_developer']: raise HTTPException(status_code=403)
    metrics = {"views": int(data.get("views", 0)), "likes": int(data.get("likes", 0)),
               "comments": int(data.get("comments", 0)), "shares": int(data.get("shares", 0)),
               "engagement_rate": float(data.get("engagement_rate", 0)),
               "metrics_updated_at": datetime.now(timezone.utc).isoformat()}
    await db.content_briefs.update_one({"id": pid}, {"$set": metrics})
    return {"metrics": metrics}

# ----- CONTENT DEVELOPER: Shoot Plans -----
@api_router.post("/shoot-plans")
async def create_shoot_plan(data: dict, current_user: dict = Depends(get_current_user)):
    p = {"id": f"shp-{uuid.uuid4().hex[:8]}", "title": data.get("title", ""),
         "shoot_date": data.get("shoot_date", date.today().isoformat()),
         "location": data.get("location", ""), "items_needed": data.get("items_needed", []),
         "team": data.get("team", []), "status": "scheduled",
         "assigned_to": data.get("assigned_to", current_user['id']),
         "deadline": data.get("deadline", ""), "notes": data.get("notes", ""),
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.shoot_plans.insert_one(p); p.pop("_id", None)
    return {"plan": p}

@api_router.get("/shoot-plans")
async def get_shoot_plans(current_user: dict = Depends(get_current_user)):
    q = {}
    if current_user['role'] == 'content_developer':
        q["assigned_to"] = current_user['id']
    return {"plans": await db.shoot_plans.find(q, {"_id": 0}).sort("shoot_date", 1).to_list(200)}

@api_router.put("/shoot-plans/{pid}")
async def update_shoot_plan(pid: str, data: dict, current_user: dict = Depends(get_current_user)):
    await db.shoot_plans.update_one({"id": pid}, {"$set": data})
    return {"message": "Updated"}

# ----- TARGETS & LEADERBOARDS -----
@api_router.post("/targets")
async def set_target(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'sales_manager', 'district_manager', 'hr_manager']: raise HTTPException(status_code=403)
    t = {"id": f"tgt-{uuid.uuid4().hex[:8]}", "user_id": data.get("user_id", ""),
         "user_name": data.get("user_name", ""),
         "target_type": data.get("target_type", "orders"),
         "target_value": float(data.get("target_value", 0)),
         "month": data.get("month", str(date.today().month)),
         "year": data.get("year", str(date.today().year)),
         "created_at": datetime.now(timezone.utc).isoformat(), "set_by": current_user['id']}
    await db.targets.insert_one(t); t.pop("_id", None)
    return {"target": t}

@api_router.get("/targets")
async def get_targets(user_id: str = "", current_user: dict = Depends(get_current_user)):
    q = {"user_id": user_id} if user_id else {"user_id": current_user['id']}
    return {"targets": await db.targets.find(q, {"_id": 0}).sort("created_at", -1).to_list(50)}

@api_router.get("/leaderboard/{role}")
async def get_leaderboard(role: str, month: str = "", year: str = "", current_user: dict = Depends(get_current_user)):
    coll = ROLE_COLLECTIONS.get(role)
    if not coll: return {"leaderboard": []}
    users = await db[coll].find({}, {"_id": 0, "id": 1, "name": 1}).to_list(200)
    rows = []
    for u in users:
        oq = {"created_by": u['id'], "status": "delivered"}
        if month and year: oq["created_at"] = {"$regex": f"^{year}-{month.zfill(2)}"}
        orders = await db.crm_orders.find(oq, {"_id": 0}).to_list(500)
        revenue = sum(o.get('total_amount', 0) for o in orders)
        comm = await db.commissions.find({"user_id": u['id']}, {"_id": 0}).to_list(500)
        comm_total = sum(c.get('amount', 0) for c in comm)
        rows.append({**u, "orders": len(orders), "revenue": revenue, "commission": comm_total})
    rows.sort(key=lambda x: x['revenue'], reverse=True)
    return {"leaderboard": rows[:20]}

# ----- HR: Generic add-employee (any role) -----
@api_router.post("/hr/add-employee")
async def hr_add_employee(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']: raise HTTPException(status_code=403)
    role = data.get("role", "")
    coll = ROLE_COLLECTIONS.get(role)
    if not coll: raise HTTPException(status_code=400, detail=f"Invalid role: {role}")
    email = (data.get("email","") or "").lower()
    if not email or not data.get("name"): raise HTTPException(status_code=400, detail="Name & email required")
    if await db[coll].find_one({"email": email}): raise HTTPException(status_code=400, detail="Email already exists")
    pw = data.get("password") or "celesta123"
    prefix_map = {"telecaller":"tc","agent":"ag","sales_manager":"sm","district_manager":"dm",
                  "assistant_sales_manager":"asm","assistant_district_manager":"adm",
                  "hr_manager":"hr","finance_manager":"fin","social_media_manager":"smm",
                  "content_strategist":"cs","content_developer":"cd","inventory_manager":"inv",
                  "digital_marketing_manager":"dmm","inhouse_telecaller":"ih"}
    new_id = f"{prefix_map.get(role,'usr')}-{uuid.uuid4().hex[:6]}"
    u = {"id": new_id, "email": email, "name": data.get("name"),
         "phone": data.get("phone",""), "salary": float(data.get("salary", 0) or 0),
         "dob": data.get("dob",""), "joining_date": data.get("joining_date", date.today().isoformat()),
         "address": data.get("address",""), "designation": data.get("designation",""),
         "password_hash": hash_password(pw),
         "created_at": datetime.now(timezone.utc).isoformat(),
         "created_by": current_user['id']}
    for k in ("district","region","manager_id","assigned_to","sales_manager_id","district_manager_id"):
        if k in data: u[k] = data[k]
    await db[coll].insert_one(u); u.pop("_id", None); u.pop("password_hash", None)
    await _notify(user_id=new_id, title="Welcome!", message=f"You have been added as {role.replace('_',' ')}. Email: {email} / Password: {pw}", ntype="success")
    return {"user": u, "default_password": pw}

# ----- DM: Campaign visibility for non-DMM managers -----
@api_router.get("/campaigns/for-manager")
async def campaigns_for_manager(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['hr_manager','social_media_manager','district_manager','sales_manager','admin','finance_manager']:
        raise HTTPException(status_code=403)
    if current_user['role'] == 'admin':
        q = {}
    else:
        q = {"$or": [{"manager_id": current_user['id']}, {"manager_role": current_user['role']}]}
    camps = await db.campaigns.find(q, {"_id": 0}).sort("created_at", -1).to_list(200)
    return {"campaigns": camps}

# ----- Content Assignment: post-approval workflow -----
@api_router.post("/content-assignments/{aid}/approve-to-post")
async def approve_to_post(aid: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin','social_media_manager','content_strategist']:
        raise HTTPException(status_code=403)
    asn = await db.content_assignments.find_one({"id": aid}, {"_id": 0})
    if not asn: raise HTTPException(status_code=404)
    update = {"status": "approved", "approved_at": datetime.now(timezone.utc).isoformat(),
              "approval_notes": data.get("approval_notes","")}
    await db.content_assignments.update_one({"id": aid}, {"$set": update})
    await _notify(user_id=asn['assigned_to'], title="Approved — Ready to Post",
                  message=f"{current_user.get('name','')} approved '{asn['title']}'. Please post and mark as posted.",
                  ntype="success", link="/content-developer")
    return {"message": "Approved for posting"}

@api_router.post("/content-assignments/{aid}/mark-posted")
async def mark_posted(aid: str, data: dict, current_user: dict = Depends(get_current_user)):
    asn = await db.content_assignments.find_one({"id": aid}, {"_id": 0})
    if not asn: raise HTTPException(status_code=404)
    if current_user['role'] != 'admin' and asn['assigned_to'] != current_user['id']:
        raise HTTPException(status_code=403)
    update = {"status": "posted", "posted_at": datetime.now(timezone.utc).isoformat(),
              "post_url": data.get("post_url",""), "post_notes": data.get("post_notes","")}
    await db.content_assignments.update_one({"id": aid}, {"$set": update})
    await _notify(user_id=asn['assigned_by'], title="Content Posted",
                  message=f"'{asn['title']}' is live: {data.get('post_url','')}",
                  ntype="success", link="/social-media")
    return {"message": "Marked as posted"}

# ----- CUSTOMER SEARCH -----
@api_router.get("/customers/search")
async def search_customers(q: str = "", current_user: dict = Depends(get_current_user)):
    if not q or len(q) < 2: return {"results": []}
    rgx = {"$regex": q, "$options": "i"}
    leads = await db.leads.find({"$or": [{"name": rgx}, {"phone_number": rgx}, {"email": rgx}]},
                                {"_id": 0}).limit(30).to_list(30)
    orders = await db.crm_orders.find({"$or": [{"customer_name": rgx}, {"phone_number": rgx}]},
                                       {"_id": 0}).limit(30).to_list(30)
    return {"leads": leads, "orders": orders}

# ----- NOTIFICATIONS -----
@api_router.post("/notifications/create")
async def create_notification(data: dict, current_user: dict = Depends(get_current_user)):
    n = {"id": f"ntf-{uuid.uuid4().hex[:8]}", "user_id": data.get("user_id", ""),
         "role": data.get("role", ""), "title": data.get("title", ""),
         "message": data.get("message", ""), "type": data.get("type", "info"),
         "link": data.get("link", ""), "read": False,
         "created_at": datetime.now(timezone.utc).isoformat()}
    await db.notifications.insert_one(n); n.pop("_id", None)
    return {"notification": n}

@api_router.get("/notifications")
async def get_notifications(current_user: dict = Depends(get_current_user)):
    notes = await db.notifications.find({"$or": [{"user_id": current_user['id']}, {"role": current_user['role']}, {"role": "all"}]},
                                         {"_id": 0}).sort("created_at", -1).limit(50).to_list(50)
    unread = len([n for n in notes if not n.get("read")])
    return {"notifications": notes, "unread": unread}

@api_router.put("/notifications/{nid}/read")
async def mark_read(nid: str, current_user: dict = Depends(get_current_user)):
    await db.notifications.update_one({"id": nid}, {"$set": {"read": True}})
    return {"message": "Read"}

@api_router.post("/notifications/read-all")
async def mark_all_read(current_user: dict = Depends(get_current_user)):
    await db.notifications.update_many(
        {"$or": [{"user_id": current_user['id']}, {"role": current_user['role']}, {"role": "all"}]},
        {"$set": {"read": True}})
    return {"message": "All read"}

# ----- ACTIVITY FEED / AUDIT LOG -----
@api_router.get("/activity-feed")
async def activity_feed(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager']: raise HTTPException(status_code=403)
    activities = await db.activity_log.find({}, {"_id": 0}).sort("created_at", -1).limit(100).to_list(100)
    return {"activities": activities}

# ----- SALES FUNNEL & CLV -----
@api_router.get("/analytics/funnel")
async def sales_funnel(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'hr_manager', 'sales_manager', 'district_manager', 'finance_manager']: raise HTTPException(status_code=403)
    total_leads = await db.leads.count_documents({})
    contacted = await db.leads.count_documents({"status": {"$in": ["interested", "called", "follow_up"]}})
    converted = await db.leads.count_documents({"status": "converted"})
    delivered_orders = await db.crm_orders.count_documents({"status": "delivered"})
    return {"funnel": [
        {"stage": "Total Leads", "count": total_leads, "rate": 100},
        {"stage": "Contacted", "count": contacted, "rate": round((contacted/total_leads)*100, 2) if total_leads else 0},
        {"stage": "Converted", "count": converted, "rate": round((converted/total_leads)*100, 2) if total_leads else 0},
        {"stage": "Delivered Orders", "count": delivered_orders, "rate": round((delivered_orders/total_leads)*100, 2) if total_leads else 0}
    ]}

@api_router.get("/analytics/clv")
async def customer_lifetime_value(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['admin', 'finance_manager', 'sales_manager']: raise HTTPException(status_code=403)
    pipeline = [{"$match": {"status": "delivered"}},
                {"$group": {"_id": "$phone_number", "total": {"$sum": "$total_amount"},
                            "orders": {"$sum": 1}, "name": {"$first": "$customer_name"}}},
                {"$sort": {"total": -1}}, {"$limit": 50}]
    top = await db.crm_orders.aggregate(pipeline).to_list(50)
    customers = [{"phone": t["_id"], "name": t["name"], "total_spent": t["total"], "orders": t["orders"]} for t in top]
    avg_clv = round(sum(c['total_spent'] for c in customers) / len(customers), 2) if customers else 0
    return {"top_customers": customers, "avg_clv": avg_clv}

app.include_router(api_router)
app.add_middleware(CORSMiddleware, allow_credentials=True, allow_origins=os.environ.get('CORS_ORIGINS','*').split(','), allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
async def startup():
    logger.info("Starting Celesta Glow CRM v3...")
    await seed_database()
    await write_test_credentials()
    init_storage()
    # Performance: Create indexes
    await db.orders.create_index("status")
    await db.orders.create_index("created_by")
    await db.orders.create_index("created_at")
    await db.leads.create_index("assigned_to")
    await db.leads.create_index("status")
    await db.leads.create_index("next_follow_up_date")
    await db.leads.create_index("next_repeat_order_date")
    await db.leads.create_index("next_relationship_date")
    await db.commissions.create_index("user_id")
    await db.commissions.create_index("created_at")
    await db.finance_ledger.create_index("created_at")
    await db.expenses.create_index("status")
    await db.payroll.create_index([("month", 1), ("year", 1)])
    await db.notifications.create_index("user_id")
    await db.notifications.create_index("role")
    await db.notifications.create_index("read")
    await db.shoot_plans.create_index("assigned_to")
    await db.shoot_plans.create_index("shoot_date")
    await db.targets.create_index("user_id")
    await db.gst_entries.create_index("date")
    await db.vendor_transactions.create_index("vendor_id")
    await db.content_calendar.create_index("scheduled_date")
    await db.purchase_orders.create_index("status")
    await db.returns_rto.create_index("status")
    await db.activity_log.create_index("created_at")
    await db.hr_call_logs.create_index("call_date")
    await db.hr_call_logs.create_index("linked_candidate_id")
    await db.hiring_candidates.create_index("forwarded_to")
    await db.content_assignments.create_index("assigned_to")
    await db.content_assignments.create_index("assigned_by")
    await db.content_assignments.create_index("status")
    await db.campaign_daily_metrics.create_index([("campaign_id", 1), ("date", -1)])
    await db.attendance.create_index([("user_id", 1), ("date", 1)])
    await db.employee_tasks.create_index([("user_id", 1), ("date", 1)])
    await db.fund_requests.create_index("status")
    await db.hiring_candidates.create_index("status")
    await db.campaigns.create_index("status")
    await db.content_scripts.create_index("pillar_id")
    await db.content_scripts.create_index("assigned_to")
    # CRITICAL: id + email indexes on every role collection (auth + lookups)
    for _coll_name in ROLE_COLLECTIONS.values():
        try:
            await db[_coll_name].create_index("id", unique=True)
            await db[_coll_name].create_index("email")
        except Exception as _e:
            logger.warning(f"Index on {_coll_name}: {_e}")
    # Common query fields
    await db.orders.create_index("agent_id")
    await db.orders.create_index("telecaller_id")
    await db.orders.create_index("manager_id")
    await db.leads.create_index("created_at")
    await db.payroll.create_index("user_id")
    await db.advances.create_index("user_id")
    await db.advances.create_index("status")
    await db.attendance.create_index("date")
    await db.audit_log.create_index("created_at")
    logger.info("Celesta Glow CRM ready!")

@app.on_event("shutdown")
async def shutdown():
    client.close()
