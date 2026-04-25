"""
Iteration 9 - Batch 1 regression tests:
- Auth (esp. contentdev seed fix)
- Attendance check-in / check-out / today
- Hiring candidates filtered by role (SM/DM)
- Unified call-logs
- Campaigns PUT/DELETE, Campaign-Leads PUT
- Hiring approval -> creates user in correct collection
"""
import os
import requests
import pytest
import uuid

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
API = f"{BASE_URL}/api"

CREDS = {
    "admin":     ("admin@celestaglow.com",        "admin123"),
    "sm":        ("salesmanager@celestaglow.com", "sm123"),
    "dm":        ("manager1@celestaglow.com",     "mgr123"),
    "hr":        ("hrmanager@celestaglow.com",    "hr123"),
    "finance":   ("finance@celestaglow.com",      "fin123"),
    "tc":        ("telecaller1@celestaglow.com",  "tc123"),
    "agent":     ("agent1@celestaglow.com",       "agent123"),
    "cd":        ("contentdev@celestaglow.com",   "cd123"),
    "dmm":       ("digitalmarketing@celestaglow.com", "dm123"),
    "social":    ("socialmedia@celestaglow.com",  "social123"),
    "inv":       ("inventory@celestaglow.com",    "inv123"),
    "ih":        ("inhouse1@celestaglow.com",     "ih123"),
    "cs":        ("contentstrat@celestaglow.com", "cs123"),
}


def _login(email, pw):
    r = requests.post(f"{API}/auth/login", json={"email": email, "password": pw}, timeout=20)
    return r


def _headers(token):
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


@pytest.fixture(scope="module")
def tokens():
    out = {}
    for k, (em, pw) in CREDS.items():
        r = _login(em, pw)
        if r.status_code == 200:
            out[k] = r.json().get("access_token") or r.json().get("token")
        else:
            print(f"[WARN] login failed for {k} ({em}): {r.status_code} {r.text[:200]}")
    return out


# --------- AUTH ----------
class TestAuth:
    def test_contentdev_login_works(self):
        r = _login(*CREDS["cd"])
        assert r.status_code == 200, r.text
        d = r.json()
        assert "access_token" in d or "token" in d
        assert d["user"]["role"] == "content_developer"

    @pytest.mark.parametrize("k", list(CREDS.keys()))
    def test_all_seeded_logins(self, k):
        em, pw = CREDS[k]
        r = _login(em, pw)
        assert r.status_code == 200, f"{em} login failed: {r.status_code} {r.text[:200]}"


# --------- ATTENDANCE ----------
class TestAttendance:
    def test_check_in_then_already_checked_in(self, tokens):
        tok = tokens.get("tc")
        assert tok
        # First call
        r1 = requests.post(f"{API}/attendance/check-in", headers=_headers(tok), timeout=15)
        assert r1.status_code == 200, r1.text
        d1 = r1.json()
        assert "attendance" in d1
        assert d1["attendance"]["login_time"]
        # Second call
        r2 = requests.post(f"{API}/attendance/check-in", headers=_headers(tok), timeout=15)
        assert r2.status_code == 200
        assert r2.json().get("message") == "Already checked in"

    def test_check_out_computes_hours(self, tokens):
        tok = tokens.get("agent")
        assert tok
        # Ensure checked in first
        requests.post(f"{API}/attendance/check-in", headers=_headers(tok), timeout=15)
        r = requests.post(f"{API}/attendance/check-out", headers=_headers(tok), timeout=15)
        assert r.status_code == 200, r.text
        d = r.json()
        assert "attendance" in d
        assert d["attendance"]["logout_time"]
        assert "hours_worked" in d["attendance"]

    def test_attendance_today(self, tokens):
        tok = tokens.get("hr")
        assert tok
        # check in to ensure record exists
        requests.post(f"{API}/attendance/check-in", headers=_headers(tok), timeout=15)
        r = requests.get(f"{API}/attendance/today", headers=_headers(tok), timeout=15)
        assert r.status_code == 200
        d = r.json()
        assert "attendance" in d
        assert "date" in d
        assert d["attendance"] is not None


# --------- HIRING FILTERED BY ROLE ----------
class TestHiringFiltered:
    @pytest.fixture(scope="class", autouse=True)
    def seed_candidates(self, tokens):
        tok = tokens.get("ih")
        if not tok:
            pytest.skip("no inhouse_telecaller token")
        # create one telecaller candidate, one agent candidate
        for pos, name in [("telecaller", f"TEST_TC_{uuid.uuid4().hex[:4]}"),
                          ("agent",       f"TEST_AG_{uuid.uuid4().hex[:4]}")]:
            requests.post(f"{API}/hiring/candidates",
                          headers=_headers(tok),
                          json={"name": name, "phone": "9999000000",
                                "position": pos, "status": "interviewed"},
                          timeout=15)
        yield

    def test_sm_only_sees_telecaller_candidates(self, tokens):
        tok = tokens.get("sm")
        assert tok
        r = requests.get(f"{API}/hiring/candidates", headers=_headers(tok), timeout=15)
        assert r.status_code == 200, r.text
        ents = r.json().get("entries", [])
        assert len(ents) > 0, "No candidates returned to SM"
        for e in ents:
            assert e["position"] in ("telecaller", "telesales"), e
            assert e["status"] not in ("hired", "rejected"), e

    def test_dm_only_sees_agent_candidates(self, tokens):
        tok = tokens.get("dm")
        assert tok
        r = requests.get(f"{API}/hiring/candidates", headers=_headers(tok), timeout=15)
        assert r.status_code == 200, r.text
        ents = r.json().get("entries", [])
        assert len(ents) > 0, "No candidates returned to DM"
        for e in ents:
            assert e["position"] == "agent", e
            assert e["status"] not in ("hired", "rejected"), e

    def test_hire_creates_user_in_telecallers(self, tokens):
        # create a telecaller candidate then hire as SM
        ih_tok = tokens.get("ih")
        sm_tok = tokens.get("sm")
        unique = uuid.uuid4().hex[:6]
        c = requests.post(f"{API}/hiring/candidates",
                          headers=_headers(ih_tok),
                          json={"name": f"TEST_HIRE_TC_{unique}", "phone": f"7{unique}",
                                "position": "telecaller", "status": "selected"},
                          timeout=15)
        assert c.status_code == 200
        cid = c.json()["entry"]["id"]
        r = requests.post(f"{API}/hiring/approve/{cid}",
                          headers=_headers(sm_tok),
                          json={"action": "hire"}, timeout=15)
        assert r.status_code == 200, r.text
        d = r.json()
        assert "user" in d
        assert d["user"]["id"].startswith("tc-")

    def test_hire_creates_user_in_agents(self, tokens):
        ih_tok = tokens.get("ih")
        dm_tok = tokens.get("dm")
        unique = uuid.uuid4().hex[:6]
        c = requests.post(f"{API}/hiring/candidates",
                          headers=_headers(ih_tok),
                          json={"name": f"TEST_HIRE_AG_{unique}", "phone": f"8{unique}",
                                "position": "agent", "status": "selected"},
                          timeout=15)
        assert c.status_code == 200
        cid = c.json()["entry"]["id"]
        r = requests.post(f"{API}/hiring/approve/{cid}",
                          headers=_headers(dm_tok),
                          json={"action": "hire"}, timeout=15)
        assert r.status_code == 200, r.text
        d = r.json()
        assert d["user"]["id"].startswith("agent-")


# --------- CALL LOGS UNIFIED ----------
class TestCallLogsAll:
    @pytest.mark.parametrize("role", ["hr", "sm", "dm"])
    def test_call_logs_all_returns_200(self, tokens, role):
        tok = tokens.get(role)
        assert tok
        r = requests.get(f"{API}/call-logs/all", headers=_headers(tok), timeout=20)
        assert r.status_code == 200, r.text
        d = r.json()
        assert "call_logs" in d
        assert isinstance(d["call_logs"], list)
        # validate source field if any logs present
        for l in d["call_logs"][:5]:
            assert l.get("source") in ("agent_call", "inhouse_call", "telecaller_call")

    def test_call_logs_all_forbidden_for_telecaller(self, tokens):
        tok = tokens.get("tc")
        assert tok
        r = requests.get(f"{API}/call-logs/all", headers=_headers(tok), timeout=15)
        assert r.status_code in (401, 403)


# --------- CAMPAIGNS / CAMPAIGN-LEADS ----------
class TestCampaigns:
    def test_campaign_lifecycle_and_lead_conversion(self, tokens):
        dmm = tokens.get("dmm")
        assert dmm, "digital marketing token missing"
        # Create campaign
        cr = requests.post(f"{API}/campaigns", headers=_headers(dmm),
                           json={"name": f"TEST_CAMP_{uuid.uuid4().hex[:4]}",
                                 "objective": "leads", "budget": 1000,
                                 "status": "running"}, timeout=15)
        assert cr.status_code == 200, cr.text
        cid = cr.json()["campaign"]["id"]

        # Update status
        ur = requests.put(f"{API}/campaigns/{cid}", headers=_headers(dmm),
                          json={"status": "paused"}, timeout=15)
        assert ur.status_code == 200, ur.text

        # Create campaign lead
        lr = requests.post(f"{API}/campaign-leads", headers=_headers(dmm),
                           json={"campaign_id": cid, "name": "TEST_lead",
                                 "phone": "9000000000", "status": "new"}, timeout=15)
        assert lr.status_code == 200, lr.text
        lead = lr.json().get("lead") or lr.json().get("campaign_lead") or lr.json()
        # try to extract id
        lid = (lead.get("id") if isinstance(lead, dict) and "id" in lead
               else lead.get("lead", {}).get("id") if isinstance(lead, dict) else None)
        assert lid, f"could not find lead id in {lr.json()}"

        # Update lead → converted (should bump campaign conversions)
        ulr = requests.put(f"{API}/campaign-leads/{lid}", headers=_headers(dmm),
                           json={"status": "converted"}, timeout=15)
        assert ulr.status_code == 200, ulr.text

        # Verify campaign conversions incremented
        gc = requests.get(f"{API}/campaigns", headers=_headers(dmm), timeout=15)
        assert gc.status_code == 200
        camps = gc.json()["campaigns"]
        camp = next((c for c in camps if c["id"] == cid), None)
        assert camp is not None
        assert camp["status"] == "paused"
        assert camp["conversions"] >= 1

        # DELETE campaign
        dr = requests.delete(f"{API}/campaigns/{cid}", headers=_headers(dmm), timeout=15)
        assert dr.status_code == 200
        # confirm gone
        gc2 = requests.get(f"{API}/campaigns", headers=_headers(dmm), timeout=15)
        assert all(c["id"] != cid for c in gc2.json()["campaigns"])

    def test_dm_can_update_campaign_lead_status(self, tokens):
        dmm = tokens.get("dmm")
        dm = tokens.get("dm")
        assert dmm and dm
        cr = requests.post(f"{API}/campaigns", headers=_headers(dmm),
                           json={"name": f"TEST_CAMP_{uuid.uuid4().hex[:4]}",
                                 "status": "running"}, timeout=15)
        cid = cr.json()["campaign"]["id"]
        lr = requests.post(f"{API}/campaign-leads", headers=_headers(dmm),
                           json={"campaign_id": cid, "name": "TEST_dm_lead",
                                 "phone": "8000000000", "status": "new"}, timeout=15)
        body = lr.json()
        lid = (body.get("lead") or {}).get("id") or body.get("id")
        assert lid
        # DM updates the lead status (allowed per backend)
        ur = requests.put(f"{API}/campaign-leads/{lid}", headers=_headers(dm),
                          json={"status": "contacted"}, timeout=15)
        assert ur.status_code == 200, ur.text

        # cleanup
        requests.delete(f"{API}/campaigns/{cid}", headers=_headers(dmm), timeout=15)
