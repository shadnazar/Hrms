"""Iteration 12 backend tests:
1. SMM <-> CD content-assignments end-to-end (create, list scoping, status updates, revisions, deletion, RBAC).
2. Content-developers list endpoint scoping.
3. Digital Marketing per-campaign daily metrics upsert + roll-up + GET totals (CTR/CPL).
4. /api/campaigns/by-platform Meta vs Google grouping with totals.
"""
import os
import pytest
import requests
from datetime import date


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
    'smm':   ('socialmedia@celestaglow.com', 'social123'),
    'cd':    ('contentdev@celestaglow.com', 'cd123'),
    'cs':    ('contentstrat@celestaglow.com', 'cs123'),
    'dmm':   ('digitalmarketing@celestaglow.com', 'dm123'),
    'tc':    ('telecaller1@celestaglow.com', 'tc123'),
}


def login(key):
    email, pwd = CREDS[key]
    r = requests.post(f"{API}/auth/login", json={"email": email, "password": pwd}, timeout=15)
    assert r.status_code == 200, f"Login {key} failed: {r.status_code} {r.text}"
    j = r.json()
    return j['token'], j.get('user', {})


def H(tok):
    return {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}


# ---------- session-scoped fixtures ----------
@pytest.fixture(scope='module')
def admin_tok():
    t, _ = login('admin'); return t


@pytest.fixture(scope='module')
def smm_ctx():
    t, u = login('smm'); return t, u


@pytest.fixture(scope='module')
def cd_ctx():
    t, u = login('cd'); return t, u


@pytest.fixture(scope='module')
def dmm_tok():
    t, _ = login('dmm'); return t


@pytest.fixture(scope='module')
def tc_tok():
    t, _ = login('tc'); return t


# =========================================================================
# 1. /api/content-developers
# =========================================================================
class TestContentDevelopersList:
    def test_smm_can_list_cds(self, smm_ctx):
        tok, _ = smm_ctx
        r = requests.get(f"{API}/content-developers", headers=H(tok))
        assert r.status_code == 200, r.text
        data = r.json()
        assert 'content_developers' in data
        assert isinstance(data['content_developers'], list)
        assert len(data['content_developers']) >= 1
        assert all('id' in c and 'name' in c for c in data['content_developers'])

    def test_admin_can_list_cds(self, admin_tok):
        r = requests.get(f"{API}/content-developers", headers=H(admin_tok))
        assert r.status_code == 200

    def test_telecaller_forbidden(self, tc_tok):
        r = requests.get(f"{API}/content-developers", headers=H(tc_tok))
        assert r.status_code == 403


# =========================================================================
# 2. /api/content-assignments end-to-end
# =========================================================================
class TestContentAssignmentsFlow:
    created_id = None

    def test_smm_creates_assignment(self, smm_ctx, cd_ctx):
        smm_tok, _ = smm_ctx
        _, cd_user = cd_ctx
        cd_id = cd_user.get('id')
        assert cd_id, "CD user id missing in login response"
        payload = {
            "title": "TEST_Reel for Diwali",
            "description": "Festive launch reel",
            "content_type": "reel",
            "platform": "instagram",
            "script": "Scene 1: hook ... Scene 2: product showcase",
            "brief": "Highlight 3 SKUs in 15s",
            "reference_links": "https://drive.example/abc",
            "assigned_to": cd_id,
            "assigned_to_name": cd_user.get('name', ''),
            "priority": "high",
            "deadline": date.today().isoformat(),
        }
        r = requests.post(f"{API}/content-assignments", headers=H(smm_tok), json=payload)
        assert r.status_code == 200, r.text
        asn = r.json()['assignment']
        assert asn['status'] == 'assigned'
        assert asn['assigned_to'] == cd_id
        assert asn['content_type'] == 'reel'
        assert asn['revision_count'] == 0
        assert '_id' not in asn
        TestContentAssignmentsFlow.created_id = asn['id']

    def test_cd_sees_own_assignment(self, cd_ctx):
        tok, _ = cd_ctx
        r = requests.get(f"{API}/content-assignments", headers=H(tok))
        assert r.status_code == 200
        data = r.json()
        ids = [a['id'] for a in data['assignments']]
        assert TestContentAssignmentsFlow.created_id in ids
        assert 'stats' in data and 'assigned' in data['stats']

    def test_smm_sees_own_created(self, smm_ctx):
        tok, _ = smm_ctx
        r = requests.get(f"{API}/content-assignments", headers=H(tok))
        assert r.status_code == 200
        ids = [a['id'] for a in r.json()['assignments']]
        assert TestContentAssignmentsFlow.created_id in ids

    def test_admin_sees_all(self, admin_tok):
        r = requests.get(f"{API}/content-assignments", headers=H(admin_tok))
        assert r.status_code == 200
        ids = [a['id'] for a in r.json()['assignments']]
        assert TestContentAssignmentsFlow.created_id in ids

    def test_unauthorized_role_forbidden(self, tc_tok):
        r = requests.get(f"{API}/content-assignments", headers=H(tc_tok))
        assert r.status_code == 403

    def test_cd_updates_status_submitted(self, cd_ctx, smm_ctx):
        cd_tok, _ = cd_ctx
        smm_tok, smm_user = smm_ctx
        aid = TestContentAssignmentsFlow.created_id
        upd = {"status": "submitted",
               "completion_link": "https://drive.example/final.mp4",
               "completion_notes": "Final cut uploaded"}
        r = requests.put(f"{API}/content-assignments/{aid}", headers=H(cd_tok), json=upd)
        assert r.status_code == 200, r.text

        # Verify persistence
        r2 = requests.get(f"{API}/content-assignments", headers=H(cd_tok))
        item = next(a for a in r2.json()['assignments'] if a['id'] == aid)
        assert item['status'] == 'submitted'
        assert item['completion_link'] == upd['completion_link']
        assert item['completion_notes'] == upd['completion_notes']

        # SMM should have received a notification (cross-notify)
        nr = requests.get(f"{API}/notifications", headers=H(smm_tok))
        assert nr.status_code == 200
        notifs = nr.json().get('notifications', nr.json())
        if isinstance(notifs, dict):
            notifs = notifs.get('notifications', [])
        assert any(aid[:8] in (n.get('message') or '') or 'submitted' in (n.get('title','').lower())
                   for n in notifs), "Expected SMM notification for submitted content"

    def test_smm_requests_revision_increments_count(self, smm_ctx):
        tok, _ = smm_ctx
        aid = TestContentAssignmentsFlow.created_id
        upd = {"status": "revision", "feedback": "Please retake intro shot"}
        r = requests.put(f"{API}/content-assignments/{aid}", headers=H(tok), json=upd)
        assert r.status_code == 200, r.text

        # Verify revision_count incremented
        r2 = requests.get(f"{API}/content-assignments", headers=H(tok))
        item = next(a for a in r2.json()['assignments'] if a['id'] == aid)
        assert item['status'] == 'revision'
        assert item['revision_count'] == 1
        assert item['feedback'] == "Please retake intro shot"

    def test_smm_approves_and_completes(self, smm_ctx, cd_ctx):
        smm_tok, _ = smm_ctx
        cd_tok, _ = cd_ctx
        aid = TestContentAssignmentsFlow.created_id
        r = requests.put(f"{API}/content-assignments/{aid}",
                         headers=H(smm_tok),
                         json={"status": "completed", "feedback": "Looks great"})
        assert r.status_code == 200

        r2 = requests.get(f"{API}/content-assignments", headers=H(smm_tok))
        item = next(a for a in r2.json()['assignments'] if a['id'] == aid)
        assert item['status'] == 'completed'

        # CD should be notified (best effort)
        nr = requests.get(f"{API}/notifications", headers=H(cd_tok))
        assert nr.status_code == 200

    def test_delete_by_assigner_works(self, smm_ctx, cd_ctx):
        smm_tok, _ = smm_ctx
        cd_tok, cd_user = cd_ctx
        # Create a fresh assignment for delete test
        payload = {"title": "TEST_to_delete", "content_type": "post",
                   "platform": "instagram", "assigned_to": cd_user['id']}
        cr = requests.post(f"{API}/content-assignments", headers=H(smm_tok), json=payload)
        assert cr.status_code == 200
        aid = cr.json()['assignment']['id']

        # CD cannot delete
        dr_cd = requests.delete(f"{API}/content-assignments/{aid}", headers=H(cd_tok))
        assert dr_cd.status_code == 403

        # Assigner can delete
        dr = requests.delete(f"{API}/content-assignments/{aid}", headers=H(smm_tok))
        assert dr.status_code == 200

        # Verify gone (admin view)
        r2 = requests.get(f"{API}/content-assignments", headers=H(smm_tok))
        ids = [a['id'] for a in r2.json()['assignments']]
        assert aid not in ids

    def test_update_nonexistent_returns_404(self, smm_ctx):
        tok, _ = smm_ctx
        r = requests.put(f"{API}/content-assignments/nonexistent-id",
                         headers=H(tok), json={"status": "approved"})
        assert r.status_code == 404


# =========================================================================
# 3. Daily metrics + roll-up
# =========================================================================
@pytest.fixture(scope='module')
def test_campaign(dmm_tok):
    """Create one Meta and one Google campaign for grouping tests."""
    meta = requests.post(f"{API}/campaigns", headers=H(dmm_tok),
                         json={"name": "TEST_Meta_Camp", "platform": "facebook",
                               "objective": "leads", "budget": 5000}).json()['campaign']
    goog = requests.post(f"{API}/campaigns", headers=H(dmm_tok),
                         json={"name": "TEST_Google_Camp", "platform": "google",
                               "objective": "conversions", "budget": 4000}).json()['campaign']
    return meta, goog


class TestDailyMetricsAndPlatformGrouping:
    def test_log_metric_day1(self, dmm_tok, test_campaign):
        meta, _ = test_campaign
        r = requests.post(f"{API}/campaigns/{meta['id']}/daily-metrics",
                          headers=H(dmm_tok),
                          json={"date": "2026-01-10", "leads": 10, "impressions": 1000,
                                "messages": 5, "clicks": 50, "spend": 200.0,
                                "conversions": 3, "reach": 800, "engagement": 40})
        assert r.status_code == 200, r.text
        m = r.json()['metric']
        assert m['leads'] == 10 and m['spend'] == 200.0

    def test_log_metric_day2_upsert_same_day(self, dmm_tok, test_campaign):
        meta, _ = test_campaign
        # First log day-2
        requests.post(f"{API}/campaigns/{meta['id']}/daily-metrics",
                      headers=H(dmm_tok),
                      json={"date": "2026-01-11", "leads": 5, "impressions": 500,
                            "clicks": 20, "spend": 100.0, "conversions": 1})
        # Upsert same date with different values
        r = requests.post(f"{API}/campaigns/{meta['id']}/daily-metrics",
                          headers=H(dmm_tok),
                          json={"date": "2026-01-11", "leads": 7, "impressions": 700,
                                "clicks": 30, "spend": 120.0, "conversions": 2})
        assert r.status_code == 200

        # GET should return only 2 rows (upsert, not duplicate)
        gr = requests.get(f"{API}/campaigns/{meta['id']}/daily-metrics", headers=H(dmm_tok))
        assert gr.status_code == 200
        body = gr.json()
        assert 'metrics' in body and 'totals' in body
        rows = body['metrics']
        assert len(rows) == 2, f"Expected 2 rows after upsert, got {len(rows)}: {rows}"
        # Totals: leads = 10 + 7 = 17, impressions = 1000+700 = 1700
        t = body['totals']
        assert t['leads'] == 17
        assert t['impressions'] == 1700
        assert t['spend'] == 320.0
        assert t['conversions'] == 5
        # CTR = clicks/impressions*100 = (50+30)/1700*100 ≈ 4.71
        assert abs(t['ctr'] - round(80/1700*100, 2)) < 0.01
        # CPL = spend/leads = 320/17
        assert abs(t['cpl'] - round(320/17, 2)) < 0.01

    def test_rollup_on_campaign(self, dmm_tok, test_campaign):
        meta, _ = test_campaign
        r = requests.get(f"{API}/campaigns", headers=H(dmm_tok))
        camps = r.json()['campaigns']
        c = next(x for x in camps if x['id'] == meta['id'])
        assert c.get('leads_count', 0) == 17
        assert c.get('impressions', 0) == 1700
        assert c.get('spend', 0) == 320.0

    def test_daily_metrics_rbac(self, tc_tok, test_campaign):
        meta, _ = test_campaign
        r = requests.get(f"{API}/campaigns/{meta['id']}/daily-metrics", headers=H(tc_tok))
        assert r.status_code == 403

    def test_by_platform_grouping(self, dmm_tok, test_campaign):
        meta, goog = test_campaign
        # Add some metric to Google campaign
        requests.post(f"{API}/campaigns/{goog['id']}/daily-metrics",
                      headers=H(dmm_tok),
                      json={"date": "2026-01-10", "leads": 4, "impressions": 400,
                            "clicks": 20, "spend": 80.0, "conversions": 1})
        r = requests.get(f"{API}/campaigns/by-platform", headers=H(dmm_tok))
        assert r.status_code == 200
        groups = r.json()['groups']
        platforms = {g['platform']: g for g in groups}
        assert 'meta' in platforms, f"meta group missing: {platforms.keys()}"
        assert 'google' in platforms, f"google group missing: {platforms.keys()}"
        m = platforms['meta']
        # Meta totals must include our test campaign rolled-up totals
        assert m['total_leads'] >= 17
        assert m['total_spend'] >= 320.0
        # Google group totals
        g = platforms['google']
        assert g['total_leads'] >= 4
        # campaigns lists are present
        assert any(c['id'] == meta['id'] for c in m['campaigns'])
        assert any(c['id'] == goog['id'] for c in g['campaigns'])

    def test_by_platform_rbac(self, tc_tok):
        r = requests.get(f"{API}/campaigns/by-platform", headers=H(tc_tok))
        assert r.status_code == 403


# Cleanup test campaigns and assignments
@pytest.fixture(scope='module', autouse=True)
def _cleanup(dmm_tok, admin_tok):
    yield
    try:
        camps = requests.get(f"{API}/campaigns", headers=H(dmm_tok)).json().get('campaigns', [])
        for c in camps:
            if (c.get('name') or '').startswith('TEST_'):
                requests.delete(f"{API}/campaigns/{c['id']}", headers=H(dmm_tok))
    except Exception:
        pass
    try:
        asns = requests.get(f"{API}/content-assignments", headers=H(admin_tok)).json().get('assignments', [])
        for a in asns:
            if (a.get('title') or '').startswith('TEST_'):
                requests.delete(f"{API}/content-assignments/{a['id']}", headers=H(admin_tok))
    except Exception:
        pass
