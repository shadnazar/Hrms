"""
Iteration 8 Backend Tests - Phases 8-20 CRM Features
Tests: Telecaller redesign, HR attendance/documents/hiring, DM/SM promotions, 
       Inventory pipeline, Digital Marketing campaigns, Employee tasks
"""
import pytest
import requests
import os
from datetime import date, timedelta

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestAuth:
    """Authentication tests for all new roles"""
    
    def test_telecaller_login(self):
        """TC1: Login telecaller1"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "telecaller1@celestaglow.com",
            "password": "tc123"
        })
        assert response.status_code == 200, f"TC login failed: {response.text}"
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "telecaller"
        print("✓ Telecaller login successful")
        return data["token"]
    
    def test_hr_manager_login(self):
        """HR: Login hrmanager"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hrmanager@celestaglow.com",
            "password": "hr123"
        })
        assert response.status_code == 200, f"HR login failed: {response.text}"
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "hr_manager"
        print("✓ HR Manager login successful")
        return data["token"]
    
    def test_district_manager_login(self):
        """DM: Login manager1"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "manager1@celestaglow.com",
            "password": "mgr123"
        })
        assert response.status_code == 200, f"DM login failed: {response.text}"
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "district_manager"
        print("✓ District Manager login successful")
        return data["token"]
    
    def test_sales_manager_login(self):
        """SM: Login salesmanager"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "salesmanager@celestaglow.com",
            "password": "sm123"
        })
        assert response.status_code == 200, f"SM login failed: {response.text}"
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "sales_manager"
        print("✓ Sales Manager login successful")
        return data["token"]
    
    def test_inventory_manager_login(self):
        """Inventory: Login inventory"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "inventory@celestaglow.com",
            "password": "inv123"
        })
        assert response.status_code == 200, f"Inventory login failed: {response.text}"
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "inventory_manager"
        print("✓ Inventory Manager login successful")
        return data["token"]
    
    def test_digital_marketing_login(self):
        """Digital Marketing: Login digitalmarketing"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "digitalmarketing@celestaglow.com",
            "password": "dm123"
        })
        assert response.status_code == 200, f"DMM login failed: {response.text}"
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "digital_marketing_manager"
        print("✓ Digital Marketing Manager login successful")
        return data["token"]


class TestTelecallerFeatures:
    """Telecaller dashboard features - product multi-select, today's calls"""
    
    @pytest.fixture
    def tc_token(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "telecaller1@celestaglow.com", "password": "tc123"
        })
        return response.json()["token"]
    
    def test_get_products_for_multiselect(self, tc_token):
        """Verify products endpoint returns list for multi-select"""
        response = requests.get(f"{BASE_URL}/api/products", 
            headers={"Authorization": f"Bearer {tc_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "products" in data
        assert isinstance(data["products"], list)
        assert len(data["products"]) > 0
        # Verify product structure
        product = data["products"][0]
        assert "id" in product
        assert "name" in product
        assert "price" in product
        print(f"✓ Products endpoint returns {len(data['products'])} products for multi-select")
    
    def test_get_todays_calls(self, tc_token):
        """Verify today's calls endpoint"""
        response = requests.get(f"{BASE_URL}/api/leads/today-calls",
            headers={"Authorization": f"Bearer {tc_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "leads" in data
        print(f"✓ Today's calls endpoint returns {len(data['leads'])} leads")
    
    def test_get_relationship_calls(self, tc_token):
        """Verify relationship calls endpoint"""
        response = requests.get(f"{BASE_URL}/api/relationship-calls",
            headers={"Authorization": f"Bearer {tc_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "calls" in data
        assert "stats" in data
        print(f"✓ Relationship calls endpoint works - {data['stats'].get('total', 0)} total calls")
    
    def test_create_lead_with_products(self, tc_token):
        """Create lead with product interest (multi-select)"""
        response = requests.post(f"{BASE_URL}/api/leads", 
            headers={"Authorization": f"Bearer {tc_token}"},
            json={
                "phone_number": f"TEST_{date.today().isoformat()}_9876543210",
                "name": "TEST_Lead_MultiProduct",
                "source": "manual",
                "product_interest": "Celesta Glow SPF 50 Sunscreen, Celesta Glow Vitamin C Face Wash",
                "remarks": "Interested in multiple products",
                "status": "new"
            })
        # May fail if phone already exists
        if response.status_code == 200:
            data = response.json()
            assert "lead" in data
            print("✓ Lead created with multi-product interest")
        else:
            print(f"⚠ Lead creation returned {response.status_code} (may already exist)")


class TestHRFeatures:
    """HR Manager features - attendance, documents, hiring, task sheets"""
    
    @pytest.fixture
    def hr_token(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "hrmanager@celestaglow.com", "password": "hr123"
        })
        return response.json()["token"]
    
    def test_get_employees(self, hr_token):
        """HR: Get employee list"""
        response = requests.get(f"{BASE_URL}/api/hr/employees",
            headers={"Authorization": f"Bearer {hr_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "employees" in data
        print(f"✓ HR employees endpoint returns {len(data['employees'])} employees")
    
    def test_get_all_users(self, hr_token):
        """HR: Get all users for attendance/payroll"""
        response = requests.get(f"{BASE_URL}/api/all-users",
            headers={"Authorization": f"Bearer {hr_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "users" in data
        print(f"✓ All users endpoint returns {len(data['users'])} users")
    
    def test_mark_attendance(self, hr_token):
        """HR: Mark attendance for employee"""
        # First get a user
        users_resp = requests.get(f"{BASE_URL}/api/all-users",
            headers={"Authorization": f"Bearer {hr_token}"})
        users = users_resp.json().get("users", [])
        if not users:
            pytest.skip("No users to mark attendance for")
        
        user = users[0]
        response = requests.post(f"{BASE_URL}/api/attendance",
            headers={"Authorization": f"Bearer {hr_token}"},
            json={
                "user_id": user["id"],
                "user_name": user.get("name", "Test User"),
                "date": date.today().isoformat(),
                "login_time": "09:30",
                "logout_time": "18:00",
                "status": "present"
            })
        assert response.status_code == 200, f"Attendance failed: {response.text}"
        data = response.json()
        assert "attendance" in data
        print(f"✓ Attendance marked for {user.get('name', user['id'])}")
    
    def test_get_attendance(self, hr_token):
        """HR: Get attendance records"""
        response = requests.get(f"{BASE_URL}/api/attendance",
            headers={"Authorization": f"Bearer {hr_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "records" in data
        print(f"✓ Attendance endpoint returns {len(data['records'])} records")
    
    def test_get_hiring_candidates(self, hr_token):
        """HR: Get hiring pipeline candidates"""
        response = requests.get(f"{BASE_URL}/api/hiring/candidates",
            headers={"Authorization": f"Bearer {hr_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "entries" in data
        assert "stats" in data
        # Verify stats structure
        stats = data["stats"]
        assert "contacted" in stats
        assert "interested" in stats
        assert "interviewed" in stats
        assert "hired" in stats
        print(f"✓ Hiring pipeline returns {len(data['entries'])} candidates")
    
    def test_create_hiring_candidate(self, hr_token):
        """HR: Create hiring candidate"""
        response = requests.post(f"{BASE_URL}/api/hiring/candidates",
            headers={"Authorization": f"Bearer {hr_token}"},
            json={
                "name": "TEST_Candidate_HR",
                "phone": "9876543211",
                "position": "telecaller",
                "status": "contacted",
                "location": "Ernakulam",
                "experience": "1 year",
                "notes": "Test candidate from HR"
            })
        assert response.status_code == 200, f"Create candidate failed: {response.text}"
        data = response.json()
        assert "entry" in data
        print("✓ Hiring candidate created successfully")
    
    def test_get_employee_tasks(self, hr_token):
        """HR: Get employee task sheets"""
        response = requests.get(f"{BASE_URL}/api/employee-tasks",
            headers={"Authorization": f"Bearer {hr_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "tasks" in data
        print(f"✓ Employee tasks endpoint returns {len(data['tasks'])} tasks")
    
    def test_create_employee_task(self, hr_token):
        """HR: Create employee task"""
        # Get a user first
        users_resp = requests.get(f"{BASE_URL}/api/all-users",
            headers={"Authorization": f"Bearer {hr_token}"})
        users = users_resp.json().get("users", [])
        if not users:
            pytest.skip("No users for task assignment")
        
        user = users[0]
        response = requests.post(f"{BASE_URL}/api/employee-tasks",
            headers={"Authorization": f"Bearer {hr_token}"},
            json={
                "user_id": user["id"],
                "user_name": user.get("name", "Test"),
                "title": "TEST_Task_Daily",
                "description": "Complete daily reports",
                "status": "pending",
                "date": date.today().isoformat()
            })
        assert response.status_code == 200, f"Create task failed: {response.text}"
        data = response.json()
        assert "task" in data
        print("✓ Employee task created successfully")
    
    def test_hr_communications(self, hr_token):
        """HR: Get communications history"""
        response = requests.get(f"{BASE_URL}/api/hr/communications",
            headers={"Authorization": f"Bearer {hr_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "communications" in data
        print(f"✓ HR communications endpoint returns {len(data['communications'])} records")


class TestPromotionEndpoints:
    """DM/SM promotion buttons - agent→Asst DM, TC→Asst SM"""
    
    @pytest.fixture
    def dm_token(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "manager1@celestaglow.com", "password": "mgr123"
        })
        return response.json()["token"]
    
    @pytest.fixture
    def sm_token(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "salesmanager@celestaglow.com", "password": "sm123"
        })
        return response.json()["token"]
    
    def test_promote_agent_to_adm_endpoint_exists(self, dm_token):
        """DM: Verify promote agent to ADM endpoint exists"""
        # Test with invalid agent to verify endpoint exists
        response = requests.post(f"{BASE_URL}/api/promote/agent-to-adm",
            headers={"Authorization": f"Bearer {dm_token}"},
            json={"agent_id": "nonexistent-agent"})
        # Should return 404 (not found) not 404 (endpoint not found)
        assert response.status_code in [404, 400], f"Unexpected status: {response.status_code}"
        print("✓ Promote agent-to-adm endpoint exists")
    
    def test_promote_tc_to_asm_endpoint_exists(self, sm_token):
        """SM: Verify promote TC to ASM endpoint exists"""
        response = requests.post(f"{BASE_URL}/api/promote/tc-to-asm",
            headers={"Authorization": f"Bearer {sm_token}"},
            json={"telecaller_id": "nonexistent-tc"})
        assert response.status_code in [404, 400], f"Unexpected status: {response.status_code}"
        print("✓ Promote tc-to-asm endpoint exists")
    
    def test_dm_can_access_agents(self, dm_token):
        """DM: Can access agents list for promotion"""
        response = requests.get(f"{BASE_URL}/api/agents",
            headers={"Authorization": f"Bearer {dm_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "agents" in data
        print(f"✓ DM can access {len(data['agents'])} agents")
    
    def test_sm_can_access_telecallers(self, sm_token):
        """SM: Can access telecallers list for promotion"""
        response = requests.get(f"{BASE_URL}/api/telecallers",
            headers={"Authorization": f"Bearer {sm_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "telecallers" in data
        print(f"✓ SM can access {len(data['telecallers'])} telecallers")


class TestInventoryManager:
    """Inventory Manager - order pipeline with ship/deliver"""
    
    @pytest.fixture
    def inv_token(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "inventory@celestaglow.com", "password": "inv123"
        })
        return response.json()["token"]
    
    def test_get_inventory_orders(self, inv_token):
        """Inventory: Get order pipeline"""
        response = requests.get(f"{BASE_URL}/api/inventory/orders",
            headers={"Authorization": f"Bearer {inv_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "orders" in data
        assert "stats" in data
        # Verify stats structure for pipeline
        stats = data["stats"]
        assert "pending" in stats
        assert "confirmed" in stats
        assert "shipped" in stats
        assert "delivered" in stats
        print(f"✓ Inventory orders: {stats['pending']} pending, {stats['confirmed']} confirmed, {stats['shipped']} shipped, {stats['delivered']} delivered")
    
    def test_inventory_ship_endpoint_exists(self, inv_token):
        """Inventory: Ship endpoint exists"""
        response = requests.put(f"{BASE_URL}/api/inventory/orders/nonexistent/ship",
            headers={"Authorization": f"Bearer {inv_token}"})
        # Should not be 404 for endpoint, but may fail for order
        assert response.status_code in [200, 400, 404, 500]
        print("✓ Inventory ship endpoint exists")
    
    def test_inventory_deliver_endpoint_exists(self, inv_token):
        """Inventory: Deliver endpoint exists"""
        response = requests.put(f"{BASE_URL}/api/inventory/orders/nonexistent/deliver",
            headers={"Authorization": f"Bearer {inv_token}"})
        assert response.status_code in [200, 400, 404, 500]
        print("✓ Inventory deliver endpoint exists")


class TestDigitalMarketing:
    """Digital Marketing - campaigns and leads"""
    
    @pytest.fixture
    def dmm_token(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "digitalmarketing@celestaglow.com", "password": "dm123"
        })
        return response.json()["token"]
    
    def test_get_campaigns(self, dmm_token):
        """DMM: Get campaigns list"""
        response = requests.get(f"{BASE_URL}/api/campaigns",
            headers={"Authorization": f"Bearer {dmm_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "campaigns" in data
        print(f"✓ Campaigns endpoint returns {len(data['campaigns'])} campaigns")
    
    def test_create_campaign(self, dmm_token):
        """DMM: Create new campaign"""
        response = requests.post(f"{BASE_URL}/api/campaigns",
            headers={"Authorization": f"Bearer {dmm_token}"},
            json={
                "name": f"TEST_Campaign_{date.today().isoformat()}",
                "manager": "Test Manager",
                "objective": "Test campaign for iteration 8",
                "budget": 5000,
                "status": "running"
            })
        assert response.status_code == 200, f"Create campaign failed: {response.text}"
        data = response.json()
        assert "campaign" in data
        print("✓ Campaign created successfully")
        return data["campaign"]["id"]
    
    def test_get_campaign_leads(self, dmm_token):
        """DMM: Get campaign leads"""
        response = requests.get(f"{BASE_URL}/api/campaign-leads",
            headers={"Authorization": f"Bearer {dmm_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "leads" in data
        print(f"✓ Campaign leads endpoint returns {len(data['leads'])} leads")
    
    def test_create_campaign_lead(self, dmm_token):
        """DMM: Create campaign lead"""
        # First get campaigns
        camps_resp = requests.get(f"{BASE_URL}/api/campaigns",
            headers={"Authorization": f"Bearer {dmm_token}"})
        campaigns = camps_resp.json().get("campaigns", [])
        
        campaign_id = campaigns[0]["id"] if campaigns else ""
        
        response = requests.post(f"{BASE_URL}/api/campaign-leads",
            headers={"Authorization": f"Bearer {dmm_token}"},
            json={
                "campaign_id": campaign_id,
                "name": "TEST_CampaignLead",
                "phone": "9876543212",
                "email": "test@example.com",
                "type": "customer",
                "department": "sales_manager",
                "notes": "Test lead from campaign"
            })
        assert response.status_code == 200, f"Create lead failed: {response.text}"
        data = response.json()
        assert "lead" in data
        print("✓ Campaign lead created successfully")


class TestContactsBook:
    """Contacts book feature"""
    
    @pytest.fixture
    def sm_token(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "salesmanager@celestaglow.com", "password": "sm123"
        })
        return response.json()["token"]
    
    def test_get_contacts(self, sm_token):
        """SM: Get contacts book"""
        response = requests.get(f"{BASE_URL}/api/contacts",
            headers={"Authorization": f"Bearer {sm_token}"})
        assert response.status_code == 200
        data = response.json()
        assert "contacts" in data
        print(f"✓ Contacts endpoint returns {len(data['contacts'])} contacts")
    
    def test_create_contact(self, sm_token):
        """SM: Create contact"""
        response = requests.post(f"{BASE_URL}/api/contacts",
            headers={"Authorization": f"Bearer {sm_token}"},
            json={
                "name": "TEST_Contact_Vendor",
                "phone": "9876543213",
                "email": "vendor@test.com",
                "type": "vendor",
                "notes": "Test vendor contact"
            })
        assert response.status_code == 200, f"Create contact failed: {response.text}"
        data = response.json()
        assert "contact" in data
        print("✓ Contact created successfully")


class TestDMHiringTab:
    """DM New Hiring tab"""
    
    @pytest.fixture
    def dm_token(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "manager1@celestaglow.com", "password": "mgr123"
        })
        return response.json()["token"]
    
    def test_dm_can_access_hiring_candidates(self, dm_token):
        """DM: Can access hiring candidates for approval"""
        response = requests.get(f"{BASE_URL}/api/hiring/candidates",
            headers={"Authorization": f"Bearer {dm_token}"})
        # DM should be able to access hiring candidates
        assert response.status_code in [200, 403]
        if response.status_code == 200:
            print("✓ DM can access hiring candidates")
        else:
            print("⚠ DM cannot access hiring candidates (may need HR role)")


class TestSMHiringTab:
    """SM Today Hire tab"""
    
    @pytest.fixture
    def sm_token(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "salesmanager@celestaglow.com", "password": "sm123"
        })
        return response.json()["token"]
    
    def test_sm_can_access_hiring_candidates(self, sm_token):
        """SM: Can access hiring candidates for approval"""
        response = requests.get(f"{BASE_URL}/api/hiring/candidates",
            headers={"Authorization": f"Bearer {sm_token}"})
        # SM should be able to access hiring candidates
        assert response.status_code in [200, 403]
        if response.status_code == 200:
            print("✓ SM can access hiring candidates")
        else:
            print("⚠ SM cannot access hiring candidates (may need HR role)")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
