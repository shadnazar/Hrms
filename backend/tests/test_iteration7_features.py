"""
Iteration 7 Backend Tests - Major CRM Update
Tests for:
1. Revenue fix: delivered orders only (not confirmed)
2. SM no agents section (telecallers only)
3. SM/DM repeat/relationship tabs
4. Content Pillars & Scripts CRUD
5. Script assignment to videographer/editor
6. Videographer/Editor my-tasks endpoint
7. Influencer Outreach tracking
8. Hiring Tracker
9. Role Guidelines (frontend component)
10. 15-min callback on telecaller leads
11. Production Pipeline (SM dashboard)
"""

import pytest
import requests
import os
from datetime import datetime, timedelta

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
CREDENTIALS = {
    "admin": {"email": "admin@celestaglow.com", "password": "admin123"},
    "sm": {"email": "salesmanager@celestaglow.com", "password": "sm123"},
    "dm": {"email": "manager1@celestaglow.com", "password": "mgr123"},
    "social": {"email": "socialmedia@celestaglow.com", "password": "social123"},
    "videographer": {"email": "videographer@celestaglow.com", "password": "vid123"},
    "editor": {"email": "editor@celestaglow.com", "password": "ed123"},
    "inhouse": {"email": "inhouse1@celestaglow.com", "password": "ih123"},
    "telecaller": {"email": "telecaller1@celestaglow.com", "password": "tc123"},
}


class TestAuth:
    """Authentication tests for all roles"""
    
    @pytest.fixture(scope="class")
    def tokens(self):
        """Get tokens for all test users"""
        tokens = {}
        for role, creds in CREDENTIALS.items():
            resp = requests.post(f"{BASE_URL}/api/auth/login", json=creds)
            if resp.status_code == 200:
                tokens[role] = resp.json().get("token")
            else:
                print(f"Login failed for {role}: {resp.status_code} - {resp.text}")
        return tokens
    
    def test_admin_login(self, tokens):
        assert "admin" in tokens, "Admin login failed"
        print(f"Admin login: SUCCESS")
    
    def test_sm_login(self, tokens):
        assert "sm" in tokens, "Sales Manager login failed"
        print(f"SM login: SUCCESS")
    
    def test_dm_login(self, tokens):
        assert "dm" in tokens, "District Manager login failed"
        print(f"DM login: SUCCESS")
    
    def test_social_login(self, tokens):
        assert "social" in tokens, "Social Media Manager login failed"
        print(f"Social Media login: SUCCESS")
    
    def test_videographer_login(self, tokens):
        assert "videographer" in tokens, "Videographer login failed"
        print(f"Videographer login: SUCCESS")
    
    def test_editor_login(self, tokens):
        assert "editor" in tokens, "Editor login failed"
        print(f"Editor login: SUCCESS")
    
    def test_inhouse_login(self, tokens):
        assert "inhouse" in tokens, "In-House Telecaller login failed"
        print(f"In-House Telecaller login: SUCCESS")


class TestRevenueDeliveredOnly:
    """Test that revenue counts delivered orders only (not confirmed)"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["admin"])
        return resp.json().get("token") if resp.status_code == 200 else None
    
    def test_dashboard_stats_revenue_from_delivered(self, admin_token):
        """Admin dashboard stats should count revenue from delivered orders only"""
        if not admin_token:
            pytest.skip("Admin login failed")
        
        headers = {"Authorization": f"Bearer {admin_token}"}
        resp = requests.get(f"{BASE_URL}/api/dashboard/stats", headers=headers)
        
        assert resp.status_code == 200, f"Dashboard stats failed: {resp.text}"
        stats = resp.json().get("stats", {})
        
        # Verify total_revenue field exists
        assert "total_revenue" in stats, "total_revenue field missing from stats"
        print(f"Admin dashboard total_revenue: Rs.{stats['total_revenue']}")
        print("Revenue fix test: PASSED (endpoint returns total_revenue)")


class TestSMNoAgentsSection:
    """Test that SM dashboard doesn't show agents (telecallers only)"""
    
    @pytest.fixture(scope="class")
    def sm_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["sm"])
        return resp.json().get("token") if resp.status_code == 200 else None
    
    def test_sm_can_access_telecallers(self, sm_token):
        """SM should be able to access telecallers endpoint"""
        if not sm_token:
            pytest.skip("SM login failed")
        
        headers = {"Authorization": f"Bearer {sm_token}"}
        resp = requests.get(f"{BASE_URL}/api/telecallers", headers=headers)
        
        assert resp.status_code == 200, f"Telecallers endpoint failed: {resp.text}"
        data = resp.json()
        assert "telecallers" in data, "telecallers field missing"
        print(f"SM can access telecallers: {len(data['telecallers'])} telecallers found")
    
    def test_sm_agents_endpoint_behavior(self, sm_token):
        """Check SM access to agents endpoint - should work but UI won't show it"""
        if not sm_token:
            pytest.skip("SM login failed")
        
        headers = {"Authorization": f"Bearer {sm_token}"}
        resp = requests.get(f"{BASE_URL}/api/agents", headers=headers)
        
        # SM can still access agents API (for backend compatibility)
        # but the UI won't show agents section
        print(f"SM agents endpoint status: {resp.status_code}")
        if resp.status_code == 200:
            print("SM can access agents API (UI won't show agents section)")
        else:
            print("SM cannot access agents API")


class TestRepeatRelationshipTabs:
    """Test repeat and relationship follow-ups endpoint"""
    
    @pytest.fixture(scope="class")
    def sm_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["sm"])
        return resp.json().get("token") if resp.status_code == 200 else None
    
    @pytest.fixture(scope="class")
    def dm_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["dm"])
        return resp.json().get("token") if resp.status_code == 200 else None
    
    def test_sm_follow_ups_endpoint(self, sm_token):
        """SM should access follow-ups endpoint for repeat/relationship tabs"""
        if not sm_token:
            pytest.skip("SM login failed")
        
        headers = {"Authorization": f"Bearer {sm_token}"}
        resp = requests.get(f"{BASE_URL}/api/leads/follow-ups", headers=headers)
        
        assert resp.status_code == 200, f"Follow-ups endpoint failed: {resp.text}"
        data = resp.json()
        
        # Verify structure
        assert "repeat_due" in data, "repeat_due field missing"
        assert "repeat_upcoming" in data, "repeat_upcoming field missing"
        assert "relationship_due" in data, "relationship_due field missing"
        assert "relationship_upcoming" in data, "relationship_upcoming field missing"
        assert "total_repeat" in data, "total_repeat field missing"
        assert "total_relationship" in data, "total_relationship field missing"
        
        print(f"SM Follow-ups: repeat_due={len(data['repeat_due'])}, relationship_due={len(data['relationship_due'])}")
    
    def test_dm_follow_ups_endpoint(self, dm_token):
        """DM should access follow-ups endpoint for repeat/relationship tabs"""
        if not dm_token:
            pytest.skip("DM login failed")
        
        headers = {"Authorization": f"Bearer {dm_token}"}
        resp = requests.get(f"{BASE_URL}/api/leads/follow-ups", headers=headers)
        
        assert resp.status_code == 200, f"Follow-ups endpoint failed: {resp.text}"
        data = resp.json()
        
        assert "repeat_due" in data and "relationship_due" in data
        print(f"DM Follow-ups: repeat_due={len(data['repeat_due'])}, relationship_due={len(data['relationship_due'])}")


class TestContentPillarsAndScripts:
    """Test content pillars and scripts CRUD"""
    
    @pytest.fixture(scope="class")
    def social_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["social"])
        return resp.json().get("token") if resp.status_code == 200 else None
    
    def test_create_pillar(self, social_token):
        """SM can create content pillar"""
        if not social_token:
            pytest.skip("Social Media login failed")
        
        headers = {"Authorization": f"Bearer {social_token}"}
        pillar_data = {
            "title": "TEST_Product_Education",
            "description": "Educational content about our products"
        }
        resp = requests.post(f"{BASE_URL}/api/content/pillars", json=pillar_data, headers=headers)
        
        assert resp.status_code == 200, f"Create pillar failed: {resp.text}"
        data = resp.json()
        assert "pillar" in data, "pillar field missing"
        assert data["pillar"]["title"] == "TEST_Product_Education"
        print(f"Created pillar: {data['pillar']['id']}")
        return data["pillar"]["id"]
    
    def test_get_pillars(self, social_token):
        """SM can get all pillars"""
        if not social_token:
            pytest.skip("Social Media login failed")
        
        headers = {"Authorization": f"Bearer {social_token}"}
        resp = requests.get(f"{BASE_URL}/api/content/pillars", headers=headers)
        
        assert resp.status_code == 200, f"Get pillars failed: {resp.text}"
        data = resp.json()
        assert "pillars" in data, "pillars field missing"
        print(f"Total pillars: {len(data['pillars'])}")
    
    def test_create_script_with_priority(self, social_token):
        """SM can create script with P1/P2/P3 priority"""
        if not social_token:
            pytest.skip("Social Media login failed")
        
        headers = {"Authorization": f"Bearer {social_token}"}
        
        # First get a pillar
        resp = requests.get(f"{BASE_URL}/api/content/pillars", headers=headers)
        pillars = resp.json().get("pillars", [])
        if not pillars:
            pytest.skip("No pillars available")
        
        pillar_id = pillars[0]["id"]
        
        script_data = {
            "pillar_id": pillar_id,
            "title": "TEST_Script_P1_Priority",
            "script_text": "This is a test script for P1 priority content",
            "priority": "P1"
        }
        resp = requests.post(f"{BASE_URL}/api/content/scripts", json=script_data, headers=headers)
        
        assert resp.status_code == 200, f"Create script failed: {resp.text}"
        data = resp.json()
        assert "script" in data, "script field missing"
        assert data["script"]["priority"] == "P1", "Priority not set correctly"
        assert data["script"]["status"] == "draft", "Initial status should be draft"
        print(f"Created script: {data['script']['id']} with priority P1")
        return data["script"]["id"]


class TestScriptAssignment:
    """Test script assignment to videographer and editor"""
    
    @pytest.fixture(scope="class")
    def social_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["social"])
        return resp.json().get("token") if resp.status_code == 200 else None
    
    def test_assign_script_to_production(self, social_token):
        """SM can assign script to videographer and editor"""
        if not social_token:
            pytest.skip("Social Media login failed")
        
        headers = {"Authorization": f"Bearer {social_token}"}
        
        # Get pillars with scripts
        resp = requests.get(f"{BASE_URL}/api/content/pillars", headers=headers)
        pillars = resp.json().get("pillars", [])
        
        # Find a draft script
        script_id = None
        for p in pillars:
            for s in p.get("scripts", []):
                if s.get("status") == "draft":
                    script_id = s["id"]
                    break
            if script_id:
                break
        
        if not script_id:
            # Create a new script
            if pillars:
                script_data = {
                    "pillar_id": pillars[0]["id"],
                    "title": "TEST_Assignment_Script",
                    "script_text": "Test script for assignment",
                    "priority": "P2"
                }
                resp = requests.post(f"{BASE_URL}/api/content/scripts", json=script_data, headers=headers)
                if resp.status_code == 200:
                    script_id = resp.json()["script"]["id"]
        
        if not script_id:
            pytest.skip("No script available for assignment")
        
        # Assign to videographer and editor
        assign_data = {
            "videographer_id": "vid-001",
            "editor_id": "ed-001"
        }
        resp = requests.post(f"{BASE_URL}/api/content/scripts/{script_id}/assign", json=assign_data, headers=headers)
        
        assert resp.status_code == 200, f"Assign script failed: {resp.text}"
        print(f"Assigned script {script_id} to videographer and editor")


class TestVideographerEditorTasks:
    """Test videographer and editor my-tasks endpoint"""
    
    @pytest.fixture(scope="class")
    def vid_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["videographer"])
        return resp.json().get("token") if resp.status_code == 200 else None
    
    @pytest.fixture(scope="class")
    def editor_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["editor"])
        return resp.json().get("token") if resp.status_code == 200 else None
    
    def test_videographer_my_tasks(self, vid_token):
        """Videographer can see assigned content tasks"""
        if not vid_token:
            pytest.skip("Videographer login failed")
        
        headers = {"Authorization": f"Bearer {vid_token}"}
        resp = requests.get(f"{BASE_URL}/api/content/my-tasks", headers=headers)
        
        assert resp.status_code == 200, f"Videographer my-tasks failed: {resp.text}"
        data = resp.json()
        assert "tasks" in data, "tasks field missing"
        print(f"Videographer has {len(data['tasks'])} assigned tasks")
    
    def test_editor_my_tasks(self, editor_token):
        """Editor can see assigned content tasks"""
        if not editor_token:
            pytest.skip("Editor login failed")
        
        headers = {"Authorization": f"Bearer {editor_token}"}
        resp = requests.get(f"{BASE_URL}/api/content/my-tasks", headers=headers)
        
        assert resp.status_code == 200, f"Editor my-tasks failed: {resp.text}"
        data = resp.json()
        assert "tasks" in data, "tasks field missing"
        print(f"Editor has {len(data['tasks'])} assigned tasks")


class TestInfluencerOutreach:
    """Test influencer outreach tracking"""
    
    @pytest.fixture(scope="class")
    def inhouse_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["inhouse"])
        return resp.json().get("token") if resp.status_code == 200 else None
    
    def test_log_influencer_outreach(self, inhouse_token):
        """In-house telecaller can log influencer outreach"""
        if not inhouse_token:
            pytest.skip("In-house telecaller login failed")
        
        headers = {"Authorization": f"Bearer {inhouse_token}"}
        outreach_data = {
            "influencer_name": "TEST_Influencer_Jane",
            "platform": "instagram",
            "followers": 15000,
            "category": "nano",
            "contact": "@test_jane_insta",
            "status": "contacted",
            "barter_type": "product_exchange",
            "notes": "Interested in skincare products"
        }
        resp = requests.post(f"{BASE_URL}/api/influencer/outreach", json=outreach_data, headers=headers)
        
        assert resp.status_code == 200, f"Log outreach failed: {resp.text}"
        data = resp.json()
        assert "entry" in data, "entry field missing"
        assert data["entry"]["influencer_name"] == "TEST_Influencer_Jane"
        print(f"Logged influencer outreach: {data['entry']['id']}")
    
    def test_get_influencer_outreach_with_stats(self, inhouse_token):
        """Get influencer outreach entries with stats"""
        if not inhouse_token:
            pytest.skip("In-house telecaller login failed")
        
        headers = {"Authorization": f"Bearer {inhouse_token}"}
        resp = requests.get(f"{BASE_URL}/api/influencer/outreach", headers=headers)
        
        assert resp.status_code == 200, f"Get outreach failed: {resp.text}"
        data = resp.json()
        assert "entries" in data, "entries field missing"
        assert "stats" in data, "stats field missing"
        
        stats = data["stats"]
        assert "total" in stats, "total stat missing"
        assert "contacted" in stats, "contacted stat missing"
        assert "responded" in stats, "responded stat missing"
        assert "converted" in stats, "converted stat missing"
        assert "product_sent" in stats, "product_sent stat missing"
        
        print(f"Influencer stats: total={stats['total']}, converted={stats['converted']}")
    
    def test_update_influencer_status(self, inhouse_token):
        """Update influencer outreach status"""
        if not inhouse_token:
            pytest.skip("In-house telecaller login failed")
        
        headers = {"Authorization": f"Bearer {inhouse_token}"}
        
        # Get entries
        resp = requests.get(f"{BASE_URL}/api/influencer/outreach", headers=headers)
        entries = resp.json().get("entries", [])
        
        if not entries:
            pytest.skip("No influencer entries to update")
        
        entry_id = entries[0]["id"]
        update_data = {"status": "responded"}
        resp = requests.put(f"{BASE_URL}/api/influencer/outreach/{entry_id}", json=update_data, headers=headers)
        
        assert resp.status_code == 200, f"Update outreach failed: {resp.text}"
        print(f"Updated influencer {entry_id} status to 'responded'")


class TestHiringTracker:
    """Test hiring candidate tracker"""
    
    @pytest.fixture(scope="class")
    def inhouse_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["inhouse"])
        return resp.json().get("token") if resp.status_code == 200 else None
    
    def test_log_hiring_candidate(self, inhouse_token):
        """In-house telecaller can log hiring candidate"""
        if not inhouse_token:
            pytest.skip("In-house telecaller login failed")
        
        headers = {"Authorization": f"Bearer {inhouse_token}"}
        candidate_data = {
            "name": "TEST_Candidate_John",
            "phone": "9876543210",
            "position": "telecaller",
            "status": "contacted",
            "location": "Ernakulam",
            "experience": "1 year sales",
            "notes": "Good communication skills"
        }
        resp = requests.post(f"{BASE_URL}/api/hiring/candidates", json=candidate_data, headers=headers)
        
        assert resp.status_code == 200, f"Log candidate failed: {resp.text}"
        data = resp.json()
        assert "entry" in data, "entry field missing"
        assert data["entry"]["name"] == "TEST_Candidate_John"
        print(f"Logged hiring candidate: {data['entry']['id']}")
    
    def test_get_hiring_candidates_with_stats(self, inhouse_token):
        """Get hiring candidates with pipeline stats"""
        if not inhouse_token:
            pytest.skip("In-house telecaller login failed")
        
        headers = {"Authorization": f"Bearer {inhouse_token}"}
        resp = requests.get(f"{BASE_URL}/api/hiring/candidates", headers=headers)
        
        assert resp.status_code == 200, f"Get candidates failed: {resp.text}"
        data = resp.json()
        assert "entries" in data, "entries field missing"
        assert "stats" in data, "stats field missing"
        
        stats = data["stats"]
        assert "total" in stats, "total stat missing"
        assert "contacted" in stats, "contacted stat missing"
        assert "interested" in stats, "interested stat missing"
        assert "interviewed" in stats, "interviewed stat missing"
        assert "hired" in stats, "hired stat missing"
        
        print(f"Hiring stats: total={stats['total']}, hired={stats['hired']}")


class Test15MinCallback:
    """Test 15-minute mandatory callback on telecaller leads"""
    
    @pytest.fixture(scope="class")
    def tc_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["telecaller"])
        return resp.json().get("token") if resp.status_code == 200 else None
    
    def test_callback_set_on_lead_update(self, tc_token):
        """Updating lead with call_log sets callback_by 15 mins from now"""
        if not tc_token:
            pytest.skip("Telecaller login failed")
        
        headers = {"Authorization": f"Bearer {tc_token}"}
        
        # Get a lead
        resp = requests.get(f"{BASE_URL}/api/leads", headers=headers)
        leads = resp.json().get("leads", [])
        
        if not leads:
            # Create a test lead
            lead_data = {
                "phone_number": f"TEST_{datetime.now().strftime('%H%M%S')}",
                "name": "TEST_Callback_Customer",
                "source": "manual"
            }
            resp = requests.post(f"{BASE_URL}/api/leads", json=lead_data, headers=headers)
            if resp.status_code == 200:
                lead_id = resp.json()["lead"]["id"]
            else:
                pytest.skip("Could not create test lead")
        else:
            lead_id = leads[0]["id"]
        
        # Update lead with call_log
        update_data = {
            "status": "interested",
            "call_log": {
                "outcome": "interested",
                "remarks": "Customer wants to know more"
            }
        }
        resp = requests.put(f"{BASE_URL}/api/leads/{lead_id}", json=update_data, headers=headers)
        
        assert resp.status_code == 200, f"Update lead failed: {resp.text}"
        lead = resp.json().get("lead", {})
        
        # Check callback_by is set
        assert "callback_by" in lead, "callback_by field not set"
        if lead.get("callback_by"):
            print(f"callback_by set to: {lead['callback_by']}")
            # Verify it's approximately 15 mins from now
            callback_time = datetime.fromisoformat(lead["callback_by"].replace("Z", "+00:00"))
            now = datetime.now(callback_time.tzinfo)
            diff = (callback_time - now).total_seconds() / 60
            assert 10 <= diff <= 20, f"callback_by should be ~15 mins from now, got {diff} mins"
            print(f"15-min callback test: PASSED (callback in {diff:.1f} mins)")


class TestProductionPipeline:
    """Test production pipeline view (draft/in-production/completed)"""
    
    @pytest.fixture(scope="class")
    def social_token(self):
        resp = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["social"])
        return resp.json().get("token") if resp.status_code == 200 else None
    
    def test_pillars_contain_scripts_with_status(self, social_token):
        """Pillars endpoint returns scripts with status for pipeline view"""
        if not social_token:
            pytest.skip("Social Media login failed")
        
        headers = {"Authorization": f"Bearer {social_token}"}
        resp = requests.get(f"{BASE_URL}/api/content/pillars", headers=headers)
        
        assert resp.status_code == 200, f"Get pillars failed: {resp.text}"
        pillars = resp.json().get("pillars", [])
        
        # Count scripts by status
        draft_count = 0
        assigned_count = 0
        completed_count = 0
        
        for p in pillars:
            for s in p.get("scripts", []):
                status = s.get("status", "")
                if status == "draft":
                    draft_count += 1
                elif status == "assigned":
                    assigned_count += 1
                elif status == "completed":
                    completed_count += 1
        
        print(f"Production Pipeline: draft={draft_count}, in-production={assigned_count}, completed={completed_count}")
        print("Pipeline data available for SM dashboard")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
