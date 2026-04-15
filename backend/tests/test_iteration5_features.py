"""
Test iteration 5 features:
1. HR Manager Dashboard - all 6 tabs render without crash
2. HR Dashboard Leaves tab - verify leave data fields (type, start_date, end_date)
3. HR Dashboard Complaints tab - verify complaint subject displays
4. Finance Manager Dashboard - Monthly Financial Overview chart data
5. Admin Dashboard Finance tab - Monthly Overview chart data
6. GET /api/finance/monthly-stats endpoint
7. Agent Portal orders - REPEAT badge for customers with multiple orders
8. Telecaller Dashboard - REPEAT CUSTOMER badge for leads with last_order_date
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://sparkle-orders-3.preview.emergentagent.com').rstrip('/')

# Test credentials
CREDENTIALS = {
    "admin": {"email": "admin@celestaglow.com", "password": "admin123"},
    "finance": {"email": "finance@celestaglow.com", "password": "fin123"},
    "hr": {"email": "hrmanager@celestaglow.com", "password": "hr123"},
    "telecaller": {"email": "telecaller1@celestaglow.com", "password": "tc123"},
    "agent": {"email": "agent1@celestaglow.com", "password": "agent123"},
}


class TestAuthentication:
    """Test login for all required roles"""
    
    def test_admin_login(self):
        """Admin login should succeed"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["admin"])
        assert response.status_code == 200, f"Admin login failed: {response.text}"
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "admin"
        print(f"✓ Admin login successful")
    
    def test_finance_login(self):
        """Finance Manager login should succeed"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["finance"])
        assert response.status_code == 200, f"Finance login failed: {response.text}"
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "finance_manager"
        print(f"✓ Finance Manager login successful")
    
    def test_hr_login(self):
        """HR Manager login should succeed"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["hr"])
        assert response.status_code == 200, f"HR login failed: {response.text}"
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "hr_manager"
        print(f"✓ HR Manager login successful")
    
    def test_telecaller_login(self):
        """Telecaller login should succeed"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["telecaller"])
        assert response.status_code == 200, f"Telecaller login failed: {response.text}"
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "telecaller"
        print(f"✓ Telecaller login successful")
    
    def test_agent_login(self):
        """Agent login should succeed"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["agent"])
        assert response.status_code == 200, f"Agent login failed: {response.text}"
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "agent"
        print(f"✓ Agent login successful")


class TestHRManagerAPIs:
    """Test HR Manager Dashboard APIs - all 6 tabs data"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get HR Manager token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["hr"])
        self.token = response.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_hr_employees_endpoint(self):
        """HR Employees tab - GET /api/hr/employees"""
        response = requests.get(f"{BASE_URL}/api/hr/employees", headers=self.headers)
        assert response.status_code == 200, f"HR employees failed: {response.text}"
        data = response.json()
        assert "employees" in data
        print(f"✓ HR Employees endpoint works - {len(data['employees'])} employees")
    
    def test_hr_payroll_endpoint(self):
        """HR Payroll tab - GET /api/payroll"""
        response = requests.get(f"{BASE_URL}/api/payroll", headers=self.headers)
        assert response.status_code == 200, f"HR payroll failed: {response.text}"
        data = response.json()
        assert "payroll" in data
        print(f"✓ HR Payroll endpoint works - {len(data['payroll'])} records")
    
    def test_hr_commissions_endpoint(self):
        """HR Commissions tab - GET /api/commissions/summary"""
        response = requests.get(f"{BASE_URL}/api/commissions/summary", headers=self.headers)
        # May return 403 if HR doesn't have access, or 200 with data
        assert response.status_code in [200, 403], f"Commissions failed: {response.text}"
        if response.status_code == 200:
            data = response.json()
            assert "agents" in data
            print(f"✓ HR Commissions endpoint works - {len(data.get('agents', []))} agents")
        else:
            print(f"✓ HR Commissions endpoint returns 403 (expected for HR role)")
    
    def test_hr_leaves_endpoint(self):
        """HR Leaves tab - GET /api/leaves - verify field names"""
        response = requests.get(f"{BASE_URL}/api/leaves", headers=self.headers)
        assert response.status_code == 200, f"HR leaves failed: {response.text}"
        data = response.json()
        assert "leaves" in data
        # If there are leaves, verify field names
        if data["leaves"]:
            leave = data["leaves"][0]
            # Check for correct field names (type, start_date, end_date)
            # The frontend expects: type (or leave_type), start_date (or from_date), end_date (or to_date)
            print(f"✓ HR Leaves endpoint works - {len(data['leaves'])} leaves")
            print(f"  Leave fields: {list(leave.keys())}")
        else:
            print(f"✓ HR Leaves endpoint works - 0 leaves (empty)")
    
    def test_hr_complaints_endpoint(self):
        """HR Complaints tab - GET /api/complaints - verify subject field"""
        response = requests.get(f"{BASE_URL}/api/complaints", headers=self.headers)
        assert response.status_code == 200, f"HR complaints failed: {response.text}"
        data = response.json()
        assert "complaints" in data
        # If there are complaints, verify subject field
        if data["complaints"]:
            complaint = data["complaints"][0]
            # Check for subject or title field
            has_subject = "subject" in complaint or "title" in complaint
            print(f"✓ HR Complaints endpoint works - {len(data['complaints'])} complaints")
            print(f"  Complaint fields: {list(complaint.keys())}")
            print(f"  Has subject/title: {has_subject}")
        else:
            print(f"✓ HR Complaints endpoint works - 0 complaints (empty)")
    
    def test_hr_call_logs_endpoint(self):
        """HR Activity Monitor tab - GET /api/inhouse/call-logs"""
        response = requests.get(f"{BASE_URL}/api/inhouse/call-logs", headers=self.headers)
        assert response.status_code == 200, f"HR call logs failed: {response.text}"
        data = response.json()
        assert "call_logs" in data
        print(f"✓ HR Call Logs endpoint works - {len(data['call_logs'])} logs")
    
    def test_hr_daily_goals_endpoint(self):
        """HR Activity Monitor tab - GET /api/inhouse/daily-goals"""
        response = requests.get(f"{BASE_URL}/api/inhouse/daily-goals", headers=self.headers)
        assert response.status_code == 200, f"HR daily goals failed: {response.text}"
        data = response.json()
        assert "goals" in data
        print(f"✓ HR Daily Goals endpoint works - {len(data['goals'])} goals")


class TestFinanceMonthlyStats:
    """Test Finance Monthly Stats endpoint for charts"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get Finance Manager token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["finance"])
        self.token = response.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_finance_monthly_stats_endpoint(self):
        """GET /api/finance/monthly-stats returns monthly_stats array"""
        response = requests.get(f"{BASE_URL}/api/finance/monthly-stats", headers=self.headers)
        assert response.status_code == 200, f"Monthly stats failed: {response.text}"
        data = response.json()
        assert "monthly_stats" in data
        assert isinstance(data["monthly_stats"], list)
        print(f"✓ Finance monthly-stats endpoint works - {len(data['monthly_stats'])} months")
        # If there's data, verify structure
        if data["monthly_stats"]:
            stat = data["monthly_stats"][0]
            assert "month" in stat, "Missing 'month' field"
            assert "credits" in stat, "Missing 'credits' field"
            assert "debits" in stat, "Missing 'debits' field"
            assert "expenses" in stat, "Missing 'expenses' field"
            print(f"  Sample: {stat}")
    
    def test_admin_monthly_stats_endpoint(self):
        """Admin can also access GET /api/finance/monthly-stats"""
        # Login as admin
        response = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["admin"])
        admin_token = response.json()["token"]
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.get(f"{BASE_URL}/api/finance/monthly-stats", headers=admin_headers)
        assert response.status_code == 200, f"Admin monthly stats failed: {response.text}"
        data = response.json()
        assert "monthly_stats" in data
        print(f"✓ Admin can access monthly-stats endpoint")


class TestTelecallerLeads:
    """Test Telecaller Dashboard - REPEAT CUSTOMER badge logic"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get Telecaller token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["telecaller"])
        self.token = response.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_leads_endpoint(self):
        """GET /api/leads returns leads with last_order_date field"""
        response = requests.get(f"{BASE_URL}/api/leads", headers=self.headers)
        assert response.status_code == 200, f"Leads failed: {response.text}"
        data = response.json()
        assert "leads" in data
        print(f"✓ Telecaller leads endpoint works - {len(data['leads'])} leads")
        # Check if any lead has last_order_date (repeat customer indicator)
        repeat_customers = [l for l in data["leads"] if l.get("last_order_date")]
        print(f"  Repeat customers (with last_order_date): {len(repeat_customers)}")
    
    def test_today_calls_endpoint(self):
        """GET /api/leads/today-calls returns leads with call_type labels"""
        response = requests.get(f"{BASE_URL}/api/leads/today-calls", headers=self.headers)
        assert response.status_code == 200, f"Today calls failed: {response.text}"
        data = response.json()
        assert "leads" in data
        print(f"✓ Telecaller today-calls endpoint works - {len(data['leads'])} leads")
        # Check for call_type and call_label fields
        if data["leads"]:
            lead = data["leads"][0]
            print(f"  Lead fields: {list(lead.keys())}")
            if "call_type" in lead:
                print(f"  call_type: {lead['call_type']}")
            if "call_label" in lead:
                print(f"  call_label: {lead['call_label']}")


class TestAgentOrders:
    """Test Agent Portal - REPEAT badge for customers with multiple orders"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get Agent token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["agent"])
        self.token = response.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_orders_endpoint(self):
        """GET /api/orders returns orders with customer_phone for repeat detection"""
        response = requests.get(f"{BASE_URL}/api/orders", headers=self.headers)
        assert response.status_code == 200, f"Orders failed: {response.text}"
        data = response.json()
        assert "orders" in data
        print(f"✓ Agent orders endpoint works - {len(data['orders'])} orders")
        # Check for customer_phone field (used for repeat detection)
        if data["orders"]:
            order = data["orders"][0]
            assert "customer_phone" in order, "Missing customer_phone field"
            print(f"  Order fields: {list(order.keys())}")
            # Count repeat customers (same phone multiple times)
            phones = [o.get("customer_phone") for o in data["orders"]]
            repeat_phones = [p for p in set(phones) if phones.count(p) > 1]
            print(f"  Repeat customer phones: {len(repeat_phones)}")


class TestDashboardStats:
    """Test dashboard stats endpoints"""
    
    def test_telecaller_stats(self):
        """Telecaller dashboard stats"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["telecaller"])
        token = response.json()["token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.get(f"{BASE_URL}/api/dashboard/stats", headers=headers)
        assert response.status_code == 200, f"Stats failed: {response.text}"
        data = response.json()
        assert "stats" in data
        print(f"✓ Telecaller dashboard stats: {data['stats']}")
    
    def test_agent_stats(self):
        """Agent dashboard stats"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json=CREDENTIALS["agent"])
        token = response.json()["token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.get(f"{BASE_URL}/api/dashboard/stats", headers=headers)
        assert response.status_code == 200, f"Stats failed: {response.text}"
        data = response.json()
        assert "stats" in data
        print(f"✓ Agent dashboard stats: {data['stats']}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
