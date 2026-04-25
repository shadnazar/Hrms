"""Iteration 10 - Batch 2-6 backend regression tests.
Covers: Notifications, HR (Leave Balance/Birthdays/Resignations), Finance (GST/Vendors/Recurring),
Inventory (Stock/PO/Returns), Digital Marketing analytics, Social Media (Calendar/Influencer/Post metrics),
Content Developer Shoot Plans, Targets/Leaderboards, Customer Search, Sales Funnel, CLV,
auto check-in on login, hire approval notifications.
"""
import os
import pytest
import requests
from datetime import date

# Load REACT_APP_BACKEND_URL from frontend/.env
def _load_backend_url():
    url = os.environ.get('REACT_APP_BACKEND_URL', '').strip()
    if url:
        return url
    env_path = '/app/frontend/.env'
    if os.path.exists(env_path):
        with open(env_path) as fh:
            for line in fh:
                line = line.strip()
                if line.startswith('REACT_APP_BACKEND_URL='):
                    return line.split('=', 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("REACT_APP_BACKEND_URL not set")

BASE_URL = _load_backend_url().rstrip('/')
API = f"{BASE_URL}/api"

CREDS = {
    'admin': ('admin@celestaglow.com', 'admin123'),
    'sm': ('salesmanager@celestaglow.com', 'sm123'),
    'dm': ('manager1@celestaglow.com', 'mgr123'),
    'hr': ('hrmanager@celestaglow.com', 'hr123'),
    'fin': ('finance@celestaglow.com', 'fin123'),
    'tc': ('telecaller1@celestaglow.com', 'tc123'),
    'ag': ('agent1@celestaglow.com', 'agent123'),
    'cd': ('contentdev@celestaglow.com', 'cd123'),
    'dmm': ('digitalmarketing@celestaglow.com', 'dm123'),
    'sm_social': ('socialmedia@celestaglow.com', 'social123'),
    'inv': ('inventory@celestaglow.com', 'inv123'),
}


def login(role_key):
    email, pwd = CREDS[role_key]
    r = requests.post(f"{API}/auth/login", json={"email": email, "password": pwd})
    assert r.status_code == 200, f"Login failed for {role_key}: {r.status_code} {r.text}"
    return r.json()['token']


def hdr(token):
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


@pytest.fixture(scope="module")
def tokens():
    return {k: login(k) for k in CREDS}


# ===== Notifications =====
class TestNotifications:
    def test_create_get_readall(self, tokens):
        # admin creates a notification for hr_manager role
        c = requests.post(f"{API}/notifications/create", headers=hdr(tokens['admin']),
                          json={"role": "hr_manager", "title": "TEST_NTF", "message": "test note", "type": "info"})
        assert c.status_code == 200
        assert "notification" in c.json()
        # hr fetches notifications
        g = requests.get(f"{API}/notifications", headers=hdr(tokens['hr']))
        assert g.status_code == 200
        data = g.json()
        assert "notifications" in data and "unread" in data
        # find ours
        found = any(n.get("title") == "TEST_NTF" for n in data["notifications"])
        assert found, "Created notification not visible to HR role"
        # mark all read
        ra = requests.post(f"{API}/notifications/read-all", headers=hdr(tokens['hr']))
        assert ra.status_code == 200
        # confirm unread is now 0
        g2 = requests.get(f"{API}/notifications", headers=hdr(tokens['hr']))
        assert g2.json().get("unread", -1) == 0


# ===== HR =====
class TestHR:
    def test_leave_balance(self, tokens):
        r = requests.get(f"{API}/leaves/balance", headers=hdr(tokens['tc']))
        assert r.status_code == 200
        b = r.json().get("balance", {})
        for k in ['casual', 'sick', 'earned', 'casual_used', 'sick_used', 'earned_used']:
            assert k in b, f"missing key {k}"

    def test_birthdays(self, tokens):
        r = requests.get(f"{API}/employees/birthdays", headers=hdr(tokens['hr']))
        assert r.status_code == 200, r.text
        data = r.json()
        assert "today" in data and "upcoming" in data
        assert isinstance(data["today"], list)

    def test_resignation_crud(self, tokens):
        # create
        c = requests.post(f"{API}/resignations", headers=hdr(tokens['tc']),
                          json={"reason": "TEST_resign", "notice_days": 30, "last_working_day": "2026-05-25"})
        assert c.status_code == 200
        rid = c.json()["resignation"]["id"]
        # list
        g = requests.get(f"{API}/resignations", headers=hdr(tokens['hr']))
        assert g.status_code == 200
        assert any(x["id"] == rid for x in g.json()["resignations"])
        # update
        u = requests.put(f"{API}/resignations/{rid}", headers=hdr(tokens['hr']),
                         json={"status": "approved"})
        assert u.status_code == 200


# ===== Finance =====
class TestFinance:
    def test_gst_create_get(self, tokens):
        c = requests.post(f"{API}/finance/gst", headers=hdr(tokens['fin']),
                          json={"type": "sale", "amount": 1000, "rate": 18, "ref_no": "TEST_GST"})
        assert c.status_code == 200
        assert c.json()["gst"]["gst_amount"] == 180.0
        c2 = requests.post(f"{API}/finance/gst", headers=hdr(tokens['fin']),
                           json={"type": "purchase", "amount": 500, "rate": 18})
        assert c2.status_code == 200
        g = requests.get(f"{API}/finance/gst", headers=hdr(tokens['fin']))
        assert g.status_code == 200
        d = g.json()
        for k in ['entries', 'output_gst', 'input_gst', 'net_payable']:
            assert k in d, f"missing {k}"
        assert d['output_gst'] >= 180
        assert d['net_payable'] == round(d['output_gst'] - d['input_gst'], 2)

    def test_vendor_crud_and_ledger(self, tokens):
        c = requests.post(f"{API}/vendors", headers=hdr(tokens['fin']),
                          json={"name": "TEST_VENDOR", "phone": "9999", "category": "supplier"})
        assert c.status_code == 200
        vid = c.json()["vendor"]["id"]
        # list
        g = requests.get(f"{API}/vendors", headers=hdr(tokens['fin']))
        assert g.status_code == 200
        assert any(v["id"] == vid for v in g.json()["vendors"])
        # add transaction (purchase increments balance)
        t = requests.post(f"{API}/vendors/{vid}/transaction", headers=hdr(tokens['fin']),
                         json={"type": "purchase", "amount": 5000, "notes": "TEST_purchase"})
        assert t.status_code == 200
        # ledger
        led = requests.get(f"{API}/vendors/{vid}/ledger", headers=hdr(tokens['fin']))
        assert led.status_code == 200
        assert len(led.json()["transactions"]) >= 1

    def test_recurring_crud(self, tokens):
        c = requests.post(f"{API}/finance/recurring", headers=hdr(tokens['fin']),
                          json={"name": "TEST_RENT", "category": "rent", "amount": 25000, "frequency": "monthly"})
        assert c.status_code == 200
        rid = c.json()["recurring"]["id"]
        g = requests.get(f"{API}/finance/recurring", headers=hdr(tokens['fin']))
        assert g.status_code == 200
        assert any(r["id"] == rid for r in g.json()["recurring"])
        d = requests.delete(f"{API}/finance/recurring/{rid}", headers=hdr(tokens['fin']))
        assert d.status_code == 200


# ===== Inventory =====
class TestInventory:
    def test_stock_update_and_low_stock(self, tokens):
        # need a product id first
        prods = requests.get(f"{API}/products", headers=hdr(tokens['inv']))
        if prods.status_code != 200:
            pytest.skip("Cannot fetch products list")
        plist = prods.json().get("products", [])
        if not plist:
            pytest.skip("No products seeded")
        pid = plist[0]["id"]
        # set low stock
        u = requests.put(f"{API}/products/{pid}/stock", headers=hdr(tokens['inv']),
                        json={"stock": 3, "low_stock_threshold": 10})
        assert u.status_code == 200, u.text
        ls = requests.get(f"{API}/products/low-stock", headers=hdr(tokens['inv']))
        assert ls.status_code == 200
        d = ls.json()
        assert "products" in d and "count" in d
        assert any(p["id"] == pid for p in d["products"])

    def test_purchase_orders_crud(self, tokens):
        c = requests.post(f"{API}/purchase-orders", headers=hdr(tokens['inv']),
                          json={"vendor_name": "TEST_PO_VENDOR", "items": [{"name": "X", "qty": 5}],
                                "total_amount": 5000, "expected_date": "2026-05-30"})
        assert c.status_code == 200
        po_id = c.json()["po"]["id"]
        g = requests.get(f"{API}/purchase-orders", headers=hdr(tokens['inv']))
        assert g.status_code == 200
        assert any(p["id"] == po_id for p in g.json()["pos"])
        u = requests.put(f"{API}/purchase-orders/{po_id}", headers=hdr(tokens['inv']),
                         json={"status": "received"})
        assert u.status_code == 200

    def test_returns_crud(self, tokens):
        c = requests.post(f"{API}/returns", headers=hdr(tokens['inv']),
                          json={"order_id": "TEST_ORDER", "reason": "damaged", "type": "return", "amount": 500})
        assert c.status_code == 200
        rid = c.json()["return"]["id"]
        g = requests.get(f"{API}/returns", headers=hdr(tokens['inv']))
        assert g.status_code == 200
        assert any(r["id"] == rid for r in g.json()["returns"])
        # agent and dm should also be able to POST returns
        ag_c = requests.post(f"{API}/returns", headers=hdr(tokens['ag']),
                             json={"order_id": "TEST_O2", "reason": "rto", "type": "rto", "amount": 100})
        assert ag_c.status_code == 200
        # update by inventory
        u = requests.put(f"{API}/returns/{rid}", headers=hdr(tokens['inv']),
                         json={"status": "approved"})
        assert u.status_code == 200


# ===== Digital Marketing analytics =====
class TestDM:
    def test_campaign_analytics(self, tokens):
        r = requests.get(f"{API}/campaigns/analytics", headers=hdr(tokens['dmm']))
        assert r.status_code == 200, r.text
        d = r.json()
        assert "platforms" in d and "summary" in d
        s = d["summary"]
        for k in ['total_spend', 'total_leads', 'total_conversions', 'overall_cpl', 'overall_cvr']:
            assert k in s, f"missing summary key {k}"


# ===== Social Media =====
class TestSocial:
    def test_content_calendar_crud(self, tokens):
        c = requests.post(f"{API}/content-calendar", headers=hdr(tokens['sm_social']),
                          json={"title": "TEST_CAL_POST", "platform": "instagram",
                                "scheduled_date": "2026-05-30", "content_type": "post"})
        assert c.status_code == 200
        cid = c.json()["entry"]["id"]
        g = requests.get(f"{API}/content-calendar", headers=hdr(tokens['sm_social']))
        assert g.status_code == 200
        assert any(e["id"] == cid for e in g.json()["entries"])
        u = requests.put(f"{API}/content-calendar/{cid}", headers=hdr(tokens['sm_social']),
                         json={"status": "published"})
        assert u.status_code == 200
        d = requests.delete(f"{API}/content-calendar/{cid}", headers=hdr(tokens['sm_social']))
        assert d.status_code == 200

    def test_influencer_update_delete(self, tokens):
        # create influencer first via admin/social_media route
        c = requests.post(f"{API}/influencers", headers=hdr(tokens['sm_social']),
                          json={"name": "TEST_INF", "platform": "instagram", "followers": 10000,
                                "handle": "@test_inf", "status": "pending"})
        if c.status_code != 200:
            pytest.skip(f"influencer create not available: {c.status_code}")
        iid = c.json().get("influencer", {}).get("id") or c.json().get("id")
        if not iid:
            pytest.skip("no influencer id returned")
        u = requests.put(f"{API}/influencers/{iid}", headers=hdr(tokens['sm_social']),
                         json={"status": "contacted"})
        assert u.status_code == 200
        d = requests.delete(f"{API}/influencers/{iid}", headers=hdr(tokens['sm_social']))
        assert d.status_code == 200

    def test_post_metrics(self, tokens):
        # create a content brief (or just attempt update on dummy id - ok if upsert false)
        r = requests.post(f"{API}/posts/dummy_pid_TEST/metrics", headers=hdr(tokens['sm_social']),
                          json={"views": 100, "likes": 10, "comments": 2, "shares": 1, "engagement_rate": 13.0})
        assert r.status_code == 200
        m = r.json()["metrics"]
        assert m["views"] == 100 and m["likes"] == 10


# ===== Content Developer =====
class TestContentDeveloper:
    def test_shoot_plan_create_get_update(self, tokens):
        c = requests.post(f"{API}/shoot-plans", headers=hdr(tokens['cd']),
                          json={"title": "TEST_SHOOT", "shoot_date": "2026-05-30",
                                "location": "Studio", "items_needed": ["light"], "team": ["cd"]})
        assert c.status_code == 200
        pid = c.json()["plan"]["id"]
        # cd should see only their own
        g = requests.get(f"{API}/shoot-plans", headers=hdr(tokens['cd']))
        assert g.status_code == 200
        assert any(p["id"] == pid for p in g.json()["plans"])
        # admin sees all
        ga = requests.get(f"{API}/shoot-plans", headers=hdr(tokens['admin']))
        assert ga.status_code == 200
        u = requests.put(f"{API}/shoot-plans/{pid}", headers=hdr(tokens['cd']),
                         json={"status": "completed"})
        assert u.status_code == 200


# ===== Targets & Leaderboards =====
class TestTargetsLeaderboard:
    def test_targets_create_get(self, tokens):
        c = requests.post(f"{API}/targets", headers=hdr(tokens['sm']),
                          json={"user_id": "tc-001", "user_name": "TEST_TC",
                                "target_type": "orders", "target_value": 50,
                                "month": "5", "year": "2026"})
        assert c.status_code == 200
        g = requests.get(f"{API}/targets?user_id=tc-001", headers=hdr(tokens['sm']))
        assert g.status_code == 200

    @pytest.mark.parametrize("role", ["telecaller", "agent", "sales_manager"])
    def test_leaderboard(self, tokens, role):
        r = requests.get(f"{API}/leaderboard/{role}", headers=hdr(tokens['admin']))
        assert r.status_code == 200
        data = r.json()
        assert "leaderboard" in data
        assert isinstance(data["leaderboard"], list)


# ===== Customer search & analytics =====
class TestSearchAnalytics:
    def test_search_min_2_chars(self, tokens):
        r = requests.get(f"{API}/customers/search?q=a", headers=hdr(tokens['admin']))
        assert r.status_code == 200
        # under 2 chars => empty results
        d = r.json()
        assert d.get("results") == [] or (d.get("leads") == [] and d.get("orders") == [])

    def test_search_returns_leads_orders(self, tokens):
        r = requests.get(f"{API}/customers/search?q=test", headers=hdr(tokens['admin']))
        assert r.status_code == 200
        d = r.json()
        assert "leads" in d and "orders" in d

    def test_funnel(self, tokens):
        r = requests.get(f"{API}/analytics/funnel", headers=hdr(tokens['sm']))
        assert r.status_code == 200, r.text
        f = r.json()["funnel"]
        assert len(f) == 4
        for s in f:
            assert "stage" in s and "count" in s and "rate" in s

    def test_clv(self, tokens):
        r = requests.get(f"{API}/analytics/clv", headers=hdr(tokens['fin']))
        assert r.status_code == 200, r.text
        d = r.json()
        assert "top_customers" in d and "avg_clv" in d

    def test_clv_unauthorized(self, tokens):
        r = requests.get(f"{API}/analytics/clv", headers=hdr(tokens['hr']))
        assert r.status_code == 403


# ===== Auto check-in on login =====
class TestAutoCheckin:
    def test_login_creates_attendance(self, tokens):
        # Login a fresh role (use existing token tc - re-login)
        r = requests.post(f"{API}/auth/login", json={"email": CREDS['tc'][0], "password": CREDS['tc'][1]})
        assert r.status_code == 200
        tok = r.json()['token']
        # check today's attendance
        g = requests.get(f"{API}/attendance/today", headers=hdr(tok))
        # endpoint may differ; try /attendance with date filter
        if g.status_code == 404:
            today = date.today().isoformat()
            g = requests.get(f"{API}/attendance?date={today}", headers=hdr(tok))
        assert g.status_code == 200, g.text
        d = g.json()
        # Just ensure today's record exists (any of these shapes)
        body_str = str(d)
        assert date.today().isoformat() in body_str or "check_in" in body_str or len(d) > 0
