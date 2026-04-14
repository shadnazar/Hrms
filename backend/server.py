from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

from fastapi import FastAPI, APIRouter, HTTPException, Depends, UploadFile, File, Request, Response, BackgroundTasks
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import uuid
import json
import bcrypt
import jwt
import requests
import smtplib
import asyncio
from datetime import datetime, timezone, timedelta, date
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# MongoDB
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Config
JWT_SECRET = os.environ.get('JWT_SECRET', 'default_jwt_secret')
JWT_ALGORITHM = "HS256"
SMTP_EMAIL = os.environ.get('SMTP_EMAIL', '')
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY', '')

# Object Storage
STORAGE_URL = "https://integrations.emergentagent.com/objstore/api/v1/storage"
APP_NAME = "celesta-glow"
storage_key = None

app = FastAPI(title="Celesta Glow CRM", version="2.0")
api_router = APIRouter(prefix="/api")

# ==================== OBJECT STORAGE ====================

def init_storage():
    global storage_key
    if storage_key:
        return storage_key
    if not EMERGENT_LLM_KEY:
        logger.warning("EMERGENT_LLM_KEY not set, object storage disabled")
        return None
    try:
        resp = requests.post(f"{STORAGE_URL}/init", json={"emergent_key": EMERGENT_LLM_KEY}, timeout=30)
        resp.raise_for_status()
        storage_key = resp.json()["storage_key"]
        logger.info("Object storage initialized")
        return storage_key
    except Exception as e:
        logger.error(f"Storage init failed: {e}")
        return None

def put_object(path, data, content_type):
    key = init_storage()
    if not key:
        raise Exception("Storage not initialized")
    resp = requests.put(
        f"{STORAGE_URL}/objects/{path}",
        headers={"X-Storage-Key": key, "Content-Type": content_type},
        data=data, timeout=120
    )
    resp.raise_for_status()
    return resp.json()

def get_object(path):
    key = init_storage()
    if not key:
        raise Exception("Storage not initialized")
    resp = requests.get(
        f"{STORAGE_URL}/objects/{path}",
        headers={"X-Storage-Key": key}, timeout=60
    )
    resp.raise_for_status()
    return resp.content, resp.headers.get("Content-Type", "application/octet-stream")

# ==================== EMAIL SERVICE ====================

async def send_email_async(to_email, subject, html_body):
    if not SMTP_EMAIL or not SMTP_PASSWORD:
        logger.warning("SMTP not configured, skipping email")
        return False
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
            logger.info(f"Email sent to {to_email}")
            return True
        except Exception as e:
            logger.error(f"Email error: {e}")
            return False
    return await asyncio.to_thread(_send)

def email_lead_assigned(tc_name, lead):
    return f"""<html><body style="font-family:Arial,sans-serif;"><div style="max-width:600px;margin:0 auto;padding:20px;">
    <h2 style="color:#3B5249;">New Lead Assigned</h2><p>Hi {tc_name},</p>
    <div style="background:#f0fdf4;padding:15px;border-radius:8px;margin:20px 0;">
    <p><b>Customer:</b> {lead.get('name','N/A')}</p><p><b>Phone:</b> {lead.get('phone_number','N/A')}</p>
    <p><b>Source:</b> {lead.get('source','').upper()}</p></div>
    <p style="color:#666;font-size:12px;">- Team Celesta Glow</p></div></body></html>"""

def email_order_pending(mgr_name, order):
    return f"""<html><body style="font-family:Arial,sans-serif;"><div style="max-width:600px;margin:0 auto;padding:20px;">
    <h2 style="color:#D4A373;">Order Pending Approval</h2><p>Hi {mgr_name},</p>
    <div style="background:#fffbeb;padding:15px;border-radius:8px;margin:20px 0;">
    <p><b>Order:</b> {order['id']}</p><p><b>Customer:</b> {order['customer_name']}</p>
    <p><b>Total:</b> Rs.{order['total_amount']}</p></div>
    <p style="color:#666;font-size:12px;">- Team Celesta Glow</p></div></body></html>"""

def email_order_confirmed(user_name, order, commission):
    return f"""<html><body style="font-family:Arial,sans-serif;"><div style="max-width:600px;margin:0 auto;padding:20px;">
    <h2 style="color:#3B5249;">Order Confirmed!</h2><p>Hi {user_name},</p>
    <div style="background:#f0fdf4;padding:15px;border-radius:8px;margin:20px 0;">
    <p><b>Order:</b> {order['id']}</p><p><b>Total:</b> Rs.{order['total_amount']}</p>
    <p><b>Commission:</b> Rs.{commission['commission_amount']} ({commission['commission_percentage']}%)</p></div>
    <p style="color:#666;font-size:12px;">- Team Celesta Glow</p></div></body></html>"""

# ==================== AUTH HELPERS ====================

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain, hashed):
    try:
        return bcrypt.checkpw(plain.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False

def create_token(user_id, email, role):
    return jwt.encode(
        {"sub": user_id, "email": email, "role": role, "exp": datetime.now(timezone.utc) + timedelta(days=7)},
        JWT_SECRET, algorithm=JWT_ALGORITHM
    )

async def get_current_user(request: Request):
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    token = auth[7:]
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        coll_map = {"admin": "admins", "telecaller": "telecallers", "manager": "managers", "agent": "agents"}
        role = payload.get("role")
        coll = coll_map.get(role)
        if not coll:
            raise HTTPException(status_code=401, detail="Invalid role")
        user = await db[coll].find_one({"id": payload["sub"]}, {"_id": 0})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        user['role'] = role
        user.pop('password_hash', None)
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ==================== SEED DATA ====================

COMMISSION_RATES = {"telecaller": 2, "agent": 5, "manager": 1}

SEED_PRODUCTS = [
    {"id": "prod-001", "name": "Celesta Glow SPF 50 Sunscreen", "category": "sunscreen", "price": 599, "description": "Premium SPF 50 with natural ingredients", "stock": 100},
    {"id": "prod-002", "name": "Celesta Glow SPF 30 Sunscreen Lite", "category": "sunscreen", "price": 399, "description": "Lightweight SPF 30 daily protection", "stock": 150},
    {"id": "prod-003", "name": "Celesta Glow Vitamin C Face Wash", "category": "facewash", "price": 299, "description": "Brightening Vitamin C face wash", "stock": 200},
    {"id": "prod-004", "name": "Celesta Glow Neem Face Wash", "category": "facewash", "price": 249, "description": "Neem face wash for clear skin", "stock": 180},
    {"id": "prod-005", "name": "Celesta Glow Coconut Body Lotion", "category": "bodylotion", "price": 449, "description": "Deep moisturizing coconut lotion", "stock": 120},
    {"id": "prod-006", "name": "Celesta Glow Aloe Vera Body Lotion", "category": "bodylotion", "price": 349, "description": "Soothing aloe vera body lotion", "stock": 130},
]

SEED_REGIONS = [
    {"id": "reg-001", "name": "Ernakulam", "district": "Ernakulam", "state": "Kerala", "pincode": "682001", "areas": ["Kakkanad", "Edappally", "Vyttila", "Aluva"]},
    {"id": "reg-002", "name": "Thiruvananthapuram", "district": "Thiruvananthapuram", "state": "Kerala", "pincode": "695001", "areas": ["Pattom", "Kowdiar", "Thampanoor", "Kazhakkoottam"]},
]

SEED_USERS = {
    "admins": [
        {"id": "admin-001", "email": "admin@celestaglow.com", "name": "Admin User", "password": "admin123"}
    ],
    "managers": [
        {"id": "mgr-001", "email": "manager1@celestaglow.com", "name": "Rajesh Kumar", "password": "mgr123", "region_id": "reg-001", "commission_earned": 0}
    ],
    "telecallers": [
        {"id": "tc-001", "email": "telecaller1@celestaglow.com", "name": "Priya Nair", "password": "tc123", "status": "active", "commission_earned": 0, "total_calls": 0, "conversions": 0},
        {"id": "tc-002", "email": "telecaller2@celestaglow.com", "name": "Anjali Menon", "password": "tc123", "status": "active", "commission_earned": 0, "total_calls": 0, "conversions": 0}
    ],
    "agents": [
        {"id": "agent-001", "email": "agent1@celestaglow.com", "name": "Suresh Pillai", "password": "agent123", "district": "Ernakulam", "area": "Kakkanad", "region_id": "reg-001", "status": "active", "inventory": {}, "commission_earned": 0, "total_sales": 0},
        {"id": "agent-002", "email": "agent2@celestaglow.com", "name": "Deepa Krishnan", "password": "agent123", "district": "Thiruvananthapuram", "area": "Pattom", "region_id": "reg-002", "status": "active", "inventory": {}, "commission_earned": 0, "total_sales": 0}
    ]
}

async def seed_database():
    logger.info("Seeding database...")
    for product in SEED_PRODUCTS:
        if not await db.products.find_one({"id": product["id"]}):
            await db.products.insert_one({**product, "created_at": datetime.now(timezone.utc).isoformat()})
    for region in SEED_REGIONS:
        if not await db.regions.find_one({"id": region["id"]}):
            await db.regions.insert_one({**region, "created_at": datetime.now(timezone.utc).isoformat()})
    for coll_name, users in SEED_USERS.items():
        for user_data in users:
            user = {**user_data}
            if not await db[coll_name].find_one({"email": user["email"]}):
                pw = user.pop("password")
                user["password_hash"] = hash_password(pw)
                user["created_at"] = datetime.now(timezone.utc).isoformat()
                await db[coll_name].insert_one(user)
                logger.info(f"Seeded {coll_name}: {user['email']}")
            else:
                pw = user.get("password")
                if pw:
                    existing = await db[coll_name].find_one({"email": user["email"]})
                    if existing and not verify_password(pw, existing.get("password_hash", "")):
                        await db[coll_name].update_one({"email": user["email"]}, {"$set": {"password_hash": hash_password(pw)}})
    await db.leads.create_index("assigned_to")
    await db.leads.create_index("status")
    await db.leads.create_index("phone_number")
    await db.orders.create_index("created_by")
    await db.orders.create_index("status")
    await db.commissions.create_index("user_id")
    logger.info("Database seeded")

async def write_test_credentials():
    os.makedirs("/app/memory", exist_ok=True)
    with open("/app/memory/test_credentials.md", "w") as f:
        f.write("# Test Credentials\n\n")
        f.write("## Admin\n- Email: admin@celestaglow.com\n- Password: admin123\n- Role: admin\n\n")
        f.write("## Manager\n- Email: manager1@celestaglow.com\n- Password: mgr123\n- Role: manager\n\n")
        f.write("## Telecaller 1\n- Email: telecaller1@celestaglow.com\n- Password: tc123\n- Role: telecaller\n\n")
        f.write("## Telecaller 2\n- Email: telecaller2@celestaglow.com\n- Password: tc123\n- Role: telecaller\n\n")
        f.write("## Agent 1\n- Email: agent1@celestaglow.com\n- Password: agent123\n- Role: agent\n- Location: Ernakulam - Kakkanad\n\n")
        f.write("## Agent 2\n- Email: agent2@celestaglow.com\n- Password: agent123\n- Role: agent\n- Location: Thiruvananthapuram - Pattom\n\n")
        f.write("## Endpoints\n- POST /api/auth/login\n- POST /api/auth/reset-password\n- GET /api/auth/me\n")

# ==================== AUTH ROUTES ====================

@api_router.post("/auth/login")
async def login(data: dict):
    email = data.get("email", "").lower().strip()
    password = data.get("password", "")
    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password required")
    collections = {"admins": "admin", "telecallers": "telecaller", "managers": "manager", "agents": "agent"}
    for coll_name, role in collections.items():
        user = await db[coll_name].find_one({"email": email}, {"_id": 0})
        if user and verify_password(password, user.get("password_hash", "")):
            token = create_token(user["id"], email, role)
            user_data = {k: v for k, v in user.items() if k != "password_hash"}
            user_data["role"] = role
            return {"token": token, "user": user_data}
    raise HTTPException(status_code=401, detail="Invalid email or password")

@api_router.post("/auth/reset-password")
async def reset_password(data: dict):
    email = data.get("email", "").lower().strip()
    new_password = data.get("new_password", "")
    if not email or not new_password:
        raise HTTPException(status_code=400, detail="Email and new password required")
    for coll in ["admins", "telecallers", "managers", "agents"]:
        user = await db[coll].find_one({"email": email})
        if user:
            await db[coll].update_one({"email": email}, {"$set": {"password_hash": hash_password(new_password)}})
            return {"message": "Password reset successful"}
    raise HTTPException(status_code=404, detail="User not found")

@api_router.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return {"user": current_user}

# ==================== LEAD ROUTES ====================

@api_router.get("/leads")
async def get_leads(status: Optional[str] = None, assigned_to: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    query = {}
    if current_user['role'] == 'telecaller':
        query['assigned_to'] = current_user['id']
    elif assigned_to:
        query['assigned_to'] = assigned_to
    if status:
        query['status'] = status
    leads = await db.leads.find(query, {"_id": 0}).sort("created_at", -1).to_list(500)
    return {"leads": leads}

@api_router.get("/leads/today-calls")
async def get_todays_calls(current_user: dict = Depends(get_current_user)):
    today = date.today().isoformat()
    query = {
        "assigned_to": current_user['id'],
        "$or": [
            {"next_follow_up_date": today},
            {"status": "new"}
        ]
    }
    leads = await db.leads.find(query, {"_id": 0}).sort("created_at", -1).to_list(100)
    return {"leads": leads}

@api_router.post("/leads")
async def create_lead(data: dict, background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
    phone = data.get("phone_number", "")
    existing = await db.leads.find_one({"phone_number": phone}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Lead with this phone number already exists")
    lead = {
        "id": f"lead-{uuid.uuid4().hex[:8]}",
        "phone_number": phone,
        "name": data.get("name", "Customer"),
        "source": data.get("source", "manual"),
        "status": "new",
        "assigned_to": data.get("assigned_to", current_user['id']),
        "product_interest": data.get("product_interest", "general"),
        "remarks": data.get("remarks", ""),
        "customer_remarks": "",
        "urgency": data.get("urgency", "medium"),
        "next_follow_up_date": data.get("next_follow_up_date", ""),
        "call_logs": [],
        "created_by": current_user['id'],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    await db.leads.insert_one(lead)
    lead.pop("_id", None)
    if lead['assigned_to'] != current_user['id']:
        tc = await db.telecallers.find_one({"id": lead['assigned_to']}, {"_id": 0})
        if tc:
            background_tasks.add_task(send_email_async, tc['email'], f"New Lead: {lead['name']}", email_lead_assigned(tc['name'], lead))
    return {"lead": lead, "message": "Lead created successfully"}

@api_router.get("/leads/{lead_id}")
async def get_lead(lead_id: str, current_user: dict = Depends(get_current_user)):
    lead = await db.leads.find_one({"id": lead_id}, {"_id": 0})
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return {"lead": lead}

@api_router.put("/leads/{lead_id}")
async def update_lead(lead_id: str, data: dict, current_user: dict = Depends(get_current_user)):
    update_data = {k: v for k, v in data.items() if k not in ["id", "_id", "call_log"]}
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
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
    lead = await db.leads.find_one({"id": lead_id}, {"_id": 0})
    return {"lead": lead, "message": "Lead updated"}

# ==================== ORDER ROUTES ====================

@api_router.get("/orders")
async def get_orders(status: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    query = {}
    if current_user['role'] in ['telecaller', 'agent']:
        query['created_by'] = current_user['id']
    if status:
        query['status'] = status
    orders = await db.orders.find(query, {"_id": 0}).sort("created_at", -1).to_list(500)
    return {"orders": orders}

@api_router.get("/orders/pending")
async def get_pending_orders(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Access denied")
    orders = await db.orders.find({"status": "pending"}, {"_id": 0}).sort("created_at", -1).to_list(100)
    return {"orders": orders}

@api_router.post("/orders")
async def create_order(data: dict, background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
    order_id = f"ORD-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    order = {
        "id": order_id,
        "customer_name": data.get("customer_name", ""),
        "customer_phone": data.get("customer_phone", ""),
        "customer_address": data.get("customer_address", ""),
        "items": data.get("items", []),
        "total_amount": data.get("total_amount", 0),
        "payment_type": data.get("payment_type", "cod"),
        "payment_proof_url": data.get("payment_proof_url", ""),
        "payment_proof_path": data.get("payment_proof_path", ""),
        "status": "pending",
        "lead_id": data.get("lead_id", ""),
        "created_by": current_user['id'],
        "created_by_role": current_user['role'],
        "created_by_name": current_user.get('name', ''),
        "approved_by": None,
        "approved_at": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    await db.orders.insert_one(order)
    order.pop("_id", None)
    if order['lead_id']:
        await db.leads.update_one({"id": order['lead_id']}, {"$set": {"status": "order_created", "updated_at": datetime.now(timezone.utc).isoformat()}})
    managers = await db.managers.find({}, {"_id": 0}).to_list(10)
    for mgr in managers:
        background_tasks.add_task(send_email_async, mgr['email'], f"New Order: {order_id}", email_order_pending(mgr['name'], order))
    return {"order": order, "message": "Order created successfully"}

@api_router.put("/orders/{order_id}/approve")
async def approve_order(order_id: str, background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Only managers can approve")
    order = await db.orders.find_one({"id": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order['status'] != 'pending':
        raise HTTPException(status_code=400, detail="Order not pending")
    await db.orders.update_one({"id": order_id}, {"$set": {"status": "confirmed", "approved_by": current_user['id'], "approved_at": datetime.now(timezone.utc).isoformat(), "updated_at": datetime.now(timezone.utc).isoformat()}})
    creator_role = order['created_by_role']
    comm_pct = COMMISSION_RATES.get(creator_role, 0)
    comm_amt = round(order['total_amount'] * (comm_pct / 100), 2)
    commission = {
        "id": f"comm-{uuid.uuid4().hex[:8]}",
        "user_id": order['created_by'],
        "user_role": creator_role,
        "user_name": order.get('created_by_name', ''),
        "order_id": order_id,
        "order_amount": order['total_amount'],
        "commission_percentage": comm_pct,
        "commission_amount": comm_amt,
        "status": "pending",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "paid_at": None, "paid_via": None, "notes": ""
    }
    await db.commissions.insert_one(commission)
    commission.pop("_id", None)
    coll_map = {"telecaller": "telecallers", "agent": "agents", "manager": "managers"}
    coll = coll_map.get(creator_role)
    if coll:
        await db[coll].update_one({"id": order['created_by']}, {"$inc": {"commission_earned": comm_amt}})
    if current_user['role'] == 'manager':
        mgr_amt = round(order['total_amount'] * 0.01, 2)
        mgr_comm = {
            "id": f"comm-{uuid.uuid4().hex[:8]}",
            "user_id": current_user['id'], "user_role": "manager",
            "user_name": current_user.get('name', ''),
            "order_id": order_id, "order_amount": order['total_amount'],
            "commission_percentage": 1, "commission_amount": mgr_amt,
            "status": "pending", "created_at": datetime.now(timezone.utc).isoformat(),
            "paid_at": None, "paid_via": None, "notes": "Manager approval commission"
        }
        await db.commissions.insert_one(mgr_comm)
        await db.managers.update_one({"id": current_user['id']}, {"$inc": {"commission_earned": mgr_amt}})
    if coll:
        creator = await db[coll].find_one({"id": order['created_by']}, {"_id": 0})
        if creator:
            background_tasks.add_task(send_email_async, creator['email'], f"Order Confirmed: {order_id}", email_order_confirmed(creator['name'], order, commission))
    if order.get('lead_id'):
        await db.leads.update_one({"id": order['lead_id']}, {"$set": {"status": "converted", "updated_at": datetime.now(timezone.utc).isoformat()}})
    return {"message": "Order approved", "commission": commission}

@api_router.put("/orders/{order_id}/reject")
async def reject_order(order_id: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Only managers can reject")
    await db.orders.update_one({"id": order_id}, {"$set": {"status": "rejected", "rejected_reason": data.get("reason", ""), "updated_at": datetime.now(timezone.utc).isoformat()}})
    return {"message": "Order rejected"}

# ==================== PRODUCT ROUTES ====================

@api_router.get("/products")
async def get_products(current_user: dict = Depends(get_current_user)):
    products = await db.products.find({}, {"_id": 0}).to_list(100)
    return {"products": products}

@api_router.post("/products")
async def create_product(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Access denied")
    product = {
        "id": f"prod-{uuid.uuid4().hex[:6]}", "name": data.get("name", ""),
        "category": data.get("category", "general"), "price": data.get("price", 0),
        "description": data.get("description", ""), "stock": data.get("stock", 0),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.products.insert_one(product)
    product.pop("_id", None)
    return {"product": product, "message": "Product created"}

@api_router.put("/products/{product_id}")
async def update_product(product_id: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Access denied")
    update = {k: v for k, v in data.items() if k not in ["id", "_id"]}
    await db.products.update_one({"id": product_id}, {"$set": update})
    product = await db.products.find_one({"id": product_id}, {"_id": 0})
    return {"product": product, "message": "Product updated"}

@api_router.delete("/products/{product_id}")
async def delete_product(product_id: str, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Access denied")
    await db.products.delete_one({"id": product_id})
    return {"message": "Product deleted"}

# ==================== REGION ROUTES ====================

@api_router.get("/regions")
async def get_regions(current_user: dict = Depends(get_current_user)):
    regions = await db.regions.find({}, {"_id": 0}).to_list(100)
    return {"regions": regions}

@api_router.post("/regions")
async def create_region(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Access denied")
    region = {
        "id": f"reg-{uuid.uuid4().hex[:6]}", "name": data.get("name", ""),
        "district": data.get("district", ""), "state": data.get("state", "Kerala"),
        "pincode": data.get("pincode", ""), "areas": data.get("areas", []),
        "manager_id": data.get("manager_id", ""),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.regions.insert_one(region)
    region.pop("_id", None)
    return {"region": region, "message": "Region created"}

@api_router.put("/regions/{region_id}")
async def update_region(region_id: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Access denied")
    update = {k: v for k, v in data.items() if k not in ["id", "_id"]}
    await db.regions.update_one({"id": region_id}, {"$set": update})
    region = await db.regions.find_one({"id": region_id}, {"_id": 0})
    return {"region": region, "message": "Region updated"}

# ==================== COMMISSION ROUTES ====================

@api_router.get("/commissions/my")
async def get_my_commissions(current_user: dict = Depends(get_current_user)):
    comms = await db.commissions.find({"user_id": current_user['id']}, {"_id": 0}).sort("created_at", -1).to_list(100)
    pending = sum(c['commission_amount'] for c in comms if c['status'] == 'pending')
    approved = sum(c['commission_amount'] for c in comms if c['status'] == 'approved')
    paid = sum(c['commission_amount'] for c in comms if c['status'] == 'paid')
    return {
        "commissions": comms,
        "summary": {"total_pending": round(pending, 2), "total_approved": round(approved, 2), "total_paid": round(paid, 2), "total_earned": round(pending + approved + paid, 2)}
    }

@api_router.get("/commissions/all")
async def get_all_commissions(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Access denied")
    comms = await db.commissions.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
    return {"commissions": comms}

@api_router.put("/commissions/{commission_id}/pay")
async def mark_commission_paid(commission_id: str, data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Access denied")
    await db.commissions.update_one({"id": commission_id}, {"$set": {"status": "paid", "paid_at": datetime.now(timezone.utc).isoformat(), "paid_via": data.get("paid_via", "bank_transfer"), "notes": data.get("notes", "")}})
    return {"message": "Commission marked as paid"}

# ==================== USER MANAGEMENT ====================

@api_router.get("/telecallers")
async def get_telecallers(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Access denied")
    return {"telecallers": await db.telecallers.find({}, {"_id": 0, "password_hash": 0}).to_list(100)}

@api_router.get("/managers")
async def get_managers(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Access denied")
    return {"managers": await db.managers.find({}, {"_id": 0, "password_hash": 0}).to_list(100)}

@api_router.get("/agents")
async def get_agents(current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Access denied")
    return {"agents": await db.agents.find({}, {"_id": 0, "password_hash": 0}).to_list(100)}

@api_router.post("/telecallers")
async def create_telecaller(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Access denied")
    if await db.telecallers.find_one({"email": data.get("email", "").lower()}):
        raise HTTPException(status_code=400, detail="Email already exists")
    tc = {
        "id": f"tc-{uuid.uuid4().hex[:6]}", "email": data.get("email", "").lower(),
        "name": data.get("name", ""), "password_hash": hash_password(data.get("password", "tc123")),
        "status": "active", "commission_earned": 0, "total_calls": 0, "conversions": 0,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.telecallers.insert_one(tc)
    tc.pop("_id", None)
    tc.pop("password_hash", None)
    return {"telecaller": tc, "message": "Telecaller created"}

@api_router.post("/agents")
async def create_agent(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['manager', 'admin']:
        raise HTTPException(status_code=403, detail="Access denied")
    if await db.agents.find_one({"email": data.get("email", "").lower()}):
        raise HTTPException(status_code=400, detail="Email already exists")
    agent = {
        "id": f"agent-{uuid.uuid4().hex[:6]}", "email": data.get("email", "").lower(),
        "name": data.get("name", ""), "password_hash": hash_password(data.get("password", "agent123")),
        "district": data.get("district", ""), "area": data.get("area", ""),
        "region_id": data.get("region_id", ""), "status": "active",
        "inventory": {}, "commission_earned": 0, "total_sales": 0,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.agents.insert_one(agent)
    agent.pop("_id", None)
    agent.pop("password_hash", None)
    return {"agent": agent, "message": "Agent created"}

@api_router.post("/managers")
async def create_manager(data: dict, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Access denied")
    if await db.managers.find_one({"email": data.get("email", "").lower()}):
        raise HTTPException(status_code=400, detail="Email already exists")
    mgr = {
        "id": f"mgr-{uuid.uuid4().hex[:6]}", "email": data.get("email", "").lower(),
        "name": data.get("name", ""), "password_hash": hash_password(data.get("password", "mgr123")),
        "region_id": data.get("region_id", ""), "commission_earned": 0,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.managers.insert_one(mgr)
    mgr.pop("_id", None)
    mgr.pop("password_hash", None)
    return {"manager": mgr, "message": "Manager created"}

# ==================== DASHBOARD STATS ====================

@api_router.get("/dashboard/stats")
async def get_dashboard_stats(current_user: dict = Depends(get_current_user)):
    role = current_user['role']
    stats = {}
    if role == 'telecaller':
        today = date.today().isoformat()
        uid = current_user['id']
        stats = {
            "today_calls": await db.leads.count_documents({"assigned_to": uid, "$or": [{"next_follow_up_date": today}, {"status": "new"}]}),
            "total_leads": await db.leads.count_documents({"assigned_to": uid}),
            "interested": await db.leads.count_documents({"assigned_to": uid, "status": "interested"}),
            "follow_ups": await db.leads.count_documents({"assigned_to": uid, "next_follow_up_date": today}),
            "my_orders": await db.orders.count_documents({"created_by": uid})
        }
    elif role == 'manager':
        confirmed = await db.orders.find({"status": "confirmed"}, {"_id": 0, "total_amount": 1}).to_list(1000)
        stats = {
            "total_orders": await db.orders.count_documents({}),
            "pending_orders": await db.orders.count_documents({"status": "pending"}),
            "active_agents": await db.agents.count_documents({"status": "active"}),
            "total_leads": await db.leads.count_documents({}),
            "total_revenue": round(sum(o.get("total_amount", 0) for o in confirmed), 2)
        }
    elif role == 'agent':
        uid = current_user['id']
        my_confirmed = await db.orders.find({"created_by": uid, "status": "confirmed"}, {"_id": 0, "total_amount": 1}).to_list(500)
        comms = await db.commissions.find({"user_id": uid}, {"_id": 0, "commission_amount": 1}).to_list(100)
        stats = {
            "total_sales": round(sum(o.get("total_amount", 0) for o in my_confirmed), 2),
            "total_commission": round(sum(c.get("commission_amount", 0) for c in comms), 2),
            "total_orders": await db.orders.count_documents({"created_by": uid})
        }
    elif role == 'admin':
        confirmed = await db.orders.find({"status": "confirmed"}, {"_id": 0, "total_amount": 1}).to_list(1000)
        stats = {
            "total_leads": await db.leads.count_documents({}),
            "total_orders": await db.orders.count_documents({}),
            "total_revenue": round(sum(o.get("total_amount", 0) for o in confirmed), 2),
            "telecaller_count": await db.telecallers.count_documents({}),
            "manager_count": await db.managers.count_documents({}),
            "agent_count": await db.agents.count_documents({}),
            "pending_orders": await db.orders.count_documents({"status": "pending"})
        }
    return {"stats": stats}

# ==================== FILE UPLOAD ====================

@api_router.post("/upload/payment-proof")
async def upload_payment_proof(file: UploadFile = File(...), current_user: dict = Depends(get_current_user)):
    allowed = ["image/jpeg", "image/png", "image/webp"]
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail="Invalid file type")
    contents = await file.read()
    if len(contents) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 5MB)")
    ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    path = f"{APP_NAME}/payment-proofs/{current_user['id']}/{uuid.uuid4()}.{ext}"
    try:
        result = put_object(path, contents, file.content_type)
        file_ref = {
            "id": str(uuid.uuid4()), "storage_path": result.get("path", path),
            "original_filename": file.filename, "content_type": file.content_type,
            "size": len(contents), "uploaded_by": current_user['id'],
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.files.insert_one(file_ref)
        return {"path": result.get("path", path), "filename": file.filename, "file_id": file_ref["id"]}
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@api_router.get("/files/{file_path:path}")
async def download_file(file_path: str, current_user: dict = Depends(get_current_user)):
    try:
        data, content_type = get_object(file_path)
        return Response(content=data, media_type=content_type)
    except Exception as e:
        raise HTTPException(status_code=404, detail="File not found")

# ==================== AI / GEMINI ====================

@api_router.post("/ai/parse-lead")
async def parse_lead_with_ai(data: dict, current_user: dict = Depends(get_current_user)):
    message = data.get("message", "")
    if not message:
        raise HTTPException(status_code=400, detail="Message required")
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"parse-{uuid.uuid4().hex[:8]}",
            system_message="You are an AI for Celesta Glow, a Kerala beauty company. Parse customer messages and return ONLY valid JSON: {\"customer_name\": \"name or Customer\", \"product_interest\": \"sunscreen|facewash|bodylotion|general\", \"inquiry_summary\": \"brief summary\", \"urgency\": \"high|medium|low\", \"suggested_response\": \"friendly reply max 160 chars\"}"
        ).with_model("gemini", "gemini-2.5-flash")
        response = await chat.send_message(UserMessage(text=f"Parse this customer message:\n\n{message}"))
        text = response.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        return {"parsed": json.loads(text.strip())}
    except Exception as e:
        logger.error(f"AI parse error: {e}")
        return {"parsed": {"customer_name": "Customer", "product_interest": "general", "inquiry_summary": message[:100], "urgency": "medium", "suggested_response": "Thank you for contacting Celesta Glow! We will get back to you shortly."}, "error": str(e)}

# ==================== APP SETUP ====================

@api_router.get("/")
async def api_root():
    return {"message": "Celesta Glow CRM API", "version": "2.0", "status": "online"}

@api_router.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

app.include_router(api_router)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    logger.info("Starting Celesta Glow CRM...")
    await seed_database()
    await write_test_credentials()
    init_storage()
    logger.info("Celesta Glow CRM ready!")

@app.on_event("shutdown")
async def shutdown():
    client.close()
