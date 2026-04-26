"""Iteration 11: P0 verification - HR Employee Library, SMM->CD content workflow, master password delete."""
import os
import time
import pytest
import requests
from pathlib import Path

# Load REACT_APP_BACKEND_URL from frontend/.env
ENV_FILE = Path("/app/frontend/.env")
BASE_URL = None
if ENV_FILE.exists():
    for line in ENV_FILE.read_text().splitlines():
        if line.startswith("REACT_APP_BACKEND_URL="):
            BASE_URL = line.split("=", 1)[1].strip().rstrip("/")
            break
assert BASE_URL, "REACT_APP_BACKEND_URL not found"

CREDS = {
    "admin": ("admin@celestaglow.com", "admin123"),
    "hr": ("hrmanager@celestaglow.com", "hr123"),
    "smm": ("socialmedia@celestaglow.com", "social123"),
    "cd": None,  # will discover after creating one or find existing
}
MASTER_PW = "XYCDF6F@123"

@pytest.fixture(scope="module")
def hr_token():
    r = requests.post(f"{BASE_URL}/api/auth/login", json={"email": CREDS["hr"][0], "password": CREDS["hr"][1]}, timeout=10)
    assert r.status_code == 200, r.text
    return r.json()["token"]

@pytest.fixture(scope="module")
def smm_token():
    r = requests.post(f"{BASE_URL}/api/auth/login", json={"email": CREDS["smm"][0], "password": CREDS["smm"][1]}, timeout=10)
    assert r.status_code == 200, r.text
    return r.json()["token"]

@pytest.fixture(scope="module")
def admin_token():
    r = requests.post(f"{BASE_URL}/api/auth/login", json={"email": CREDS["admin"][0], "password": CREDS["admin"][1]}, timeout=10)
    assert r.status_code == 200, r.text
    return r.json()["token"]


# -------- Login speed (after MongoDB indexes) --------
def test_login_fast():
    t0 = time.time()
    for _ in range(3):
        r = requests.post(f"{BASE_URL}/api/auth/login", json={"email": CREDS["hr"][0], "password": CREDS["hr"][1]}, timeout=10)
        assert r.status_code == 200
    avg = (time.time() - t0) / 3
    print(f"avg login latency: {avg:.2f}s")
    assert avg < 5.0, f"Login too slow ({avg:.2f}s)"


# -------- HR Employee Library: Add / Edit / Delete --------
class TestHREmployeeLibrary:
    created_id = None
    created_email = f"TEST_emp_{int(time.time())}@celestaglow.com"

    def test_hr_create_telecaller(self, hr_token):
        h = {"Authorization": f"Bearer {hr_token}"}
        payload = {
            "name": "TEST_HR Employee",
            "email": TestHREmployeeLibrary.created_email,
            "password": "tc123",
            "salary": 25000, "incentive": 0,
            "phone": "9999999999", "district": "TestDist", "area": "TestArea"
        }
        r = requests.post(f"{BASE_URL}/api/telecallers", json=payload, headers=h, timeout=10)
        assert r.status_code in (200, 201), r.text
        data = r.json()
        # API may return id under various keys
        TestHREmployeeLibrary.created_id = (data.get("id") or data.get("user_id")
            or (data.get("user") or {}).get("id") or (data.get("telecaller") or {}).get("id"))
        assert TestHREmployeeLibrary.created_id, f"No id in response: {data}"

    def test_hr_edit_employee_salary(self, hr_token):
        assert TestHREmployeeLibrary.created_id
        h = {"Authorization": f"Bearer {hr_token}"}
        r = requests.put(f"{BASE_URL}/api/users/{TestHREmployeeLibrary.created_id}/update",
                         json={"salary": 30000, "incentive": 5000, "phone": "8888888888"},
                         headers=h, timeout=10)
        assert r.status_code == 200, r.text

    def test_hr_delete_without_password_rejected(self, hr_token):
        assert TestHREmployeeLibrary.created_id
        h = {"Authorization": f"Bearer {hr_token}"}
        # No body
        r = requests.delete(f"{BASE_URL}/api/users/{TestHREmployeeLibrary.created_id}", headers=h, timeout=10)
        assert r.status_code in (400, 401, 403, 422), f"Expected reject without master pw, got {r.status_code}: {r.text}"
        # Wrong password
        r2 = requests.delete(f"{BASE_URL}/api/users/{TestHREmployeeLibrary.created_id}",
                             json={"password": "wrong"}, headers=h, timeout=10)
        assert r2.status_code in (401, 403), f"Expected reject with wrong pw, got {r2.status_code}: {r2.text}"

    def test_hr_delete_with_master_password(self, hr_token):
        assert TestHREmployeeLibrary.created_id
        h = {"Authorization": f"Bearer {hr_token}"}
        r = requests.delete(f"{BASE_URL}/api/users/{TestHREmployeeLibrary.created_id}",
                            json={"password": MASTER_PW}, headers=h, timeout=10)
        assert r.status_code == 200, f"Expected success with master pw, got {r.status_code}: {r.text}"


# -------- SMM -> CD Content Assignment Workflow --------
class TestSMMtoCDWorkflow:
    cd_user = None
    asn_id = None

    def test_find_or_create_cd(self, hr_token, admin_token):
        # Try to find an existing content_developer
        h = {"Authorization": f"Bearer {admin_token}"}
        r = requests.get(f"{BASE_URL}/api/users", headers=h, timeout=10)
        if r.status_code == 200:
            users = r.json() if isinstance(r.json(), list) else r.json().get("users", [])
            cds = [u for u in users if u.get("role") == "content_developer"]
            if cds:
                TestSMMtoCDWorkflow.cd_user = cds[0]
                return
        # Else create one via HR
        hh = {"Authorization": f"Bearer {hr_token}"}
        email = f"TEST_cd_{int(time.time())}@celestaglow.com"
        r = requests.post(f"{BASE_URL}/api/content-developers",
                          json={"name": "TEST_CD", "email": email, "password": "cd123",
                                "salary": 20000, "incentive": 0, "phone": "7777777777"},
                          headers=hh, timeout=10)
        assert r.status_code in (200, 201), r.text
        data = r.json()
        cd_id = data.get("id") or data.get("user_id") or (data.get("user") or {}).get("id")
        TestSMMtoCDWorkflow.cd_user = {"id": cd_id, "email": email, "name": "TEST_CD"}

    def test_smm_create_assignment(self, smm_token):
        assert TestSMMtoCDWorkflow.cd_user, "No CD found/created"
        h = {"Authorization": f"Bearer {smm_token}"}
        payload = {
            "title": "TEST_Asn Iteration11",
            "description": "Test assignment from SMM to CD",
            "content_type": "reel",
            "platform": "instagram",
            "priority": "high",
            "assigned_to": TestSMMtoCDWorkflow.cd_user["id"],
            "assigned_to_name": TestSMMtoCDWorkflow.cd_user.get("name", ""),
            "deadline": "2026-12-31",
            "script": "test script",
            "reference_links": ""
        }
        r = requests.post(f"{BASE_URL}/api/content-assignments", json=payload, headers=h, timeout=10)
        assert r.status_code in (200, 201), r.text
        data = r.json()
        TestSMMtoCDWorkflow.asn_id = data.get("id") or data.get("assignment", {}).get("id")
        assert TestSMMtoCDWorkflow.asn_id, f"No assignment id: {data}"

    def test_cd_can_see_assignment(self, smm_token):
        # Login as the CD created/found and list assignments
        cd = TestSMMtoCDWorkflow.cd_user
        # try login with cd123 since hr-created have a default
        r = requests.post(f"{BASE_URL}/api/auth/login", json={"email": cd["email"], "password": "cd123"}, timeout=10)
        if r.status_code != 200:
            pytest.skip(f"CD login failed (password unknown for existing CD): {r.text}")
        token = r.json()["token"]
        h = {"Authorization": f"Bearer {token}"}
        r2 = requests.get(f"{BASE_URL}/api/content-assignments", headers=h, timeout=10)
        assert r2.status_code == 200, r2.text
        asns = r2.json().get("assignments", []) if isinstance(r2.json(), dict) else r2.json()
        ids = [a.get("id") for a in asns]
        assert TestSMMtoCDWorkflow.asn_id in ids, f"CD does not see assignment {TestSMMtoCDWorkflow.asn_id}; saw {ids}"

        # Update status -> submitted with completion_link
        r3 = requests.put(f"{BASE_URL}/api/content-assignments/{TestSMMtoCDWorkflow.asn_id}",
                          json={"status": "submitted", "completion_link": "https://drive.google.com/test",
                                "completion_notes": "test submission"},
                          headers=h, timeout=10)
        assert r3.status_code == 200, r3.text

    def test_smm_approve_assignment(self, smm_token):
        if not TestSMMtoCDWorkflow.asn_id:
            pytest.skip("no asn id")
        h = {"Authorization": f"Bearer {smm_token}"}
        # Try approve endpoint variants
        r = requests.put(f"{BASE_URL}/api/content-assignments/{TestSMMtoCDWorkflow.asn_id}",
                        json={"status": "approved"}, headers=h, timeout=10)
        assert r.status_code == 200, r.text
