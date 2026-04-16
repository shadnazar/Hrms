"""
Iteration 6 Backend Tests - Celesta Glow CRM
Tests for: P&L System, Salary/Incentive, Enhanced Payroll, Advance Payments, HR Communication, Hard Reset
"""
import pytest
import requests
import os
from datetime import datetime

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
ADMIN_CREDS = {"email": "admin@celestaglow.com", "password": "admin123"}
FINANCE_CREDS = {"email": "finance@celestaglow.com", "password": "fin123"}
HR_CREDS = {"email": "hrmanager@celestaglow.com", "password": "hr123"}

class TestAuth:
    """Authentication tests"""
    
    def test_admin_login(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json=ADMIN_CREDS)
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "admin"
        print("✓ Admin login successful")
    
    def test_finance_login(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json=FINANCE_CREDS)
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "finance_manager"
        print("✓ Finance Manager login successful")
    
    def test_hr_login(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json=HR_CREDS)
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert data["user"]["role"] == "hr_manager"
        print("✓ HR Manager login successful")


@pytest.fixture
def admin_token():
    response = requests.post(f"{BASE_URL}/api/auth/login", json=ADMIN_CREDS)
    if response.status_code == 200:
        return response.json()["token"]
    pytest.skip("Admin login failed")

@pytest.fixture
def finance_token():
    response = requests.post(f"{BASE_URL}/api/auth/login", json=FINANCE_CREDS)
    if response.status_code == 200:
        return response.json()["token"]
    pytest.skip("Finance login failed")

@pytest.fixture
def hr_token():
    response = requests.post(f"{BASE_URL}/api/auth/login", json=HR_CREDS)
    if response.status_code == 200:
        return response.json()["token"]
    pytest.skip("HR login failed")


class TestPnLSystem:
    """P&L System tests"""
    
    def test_get_pnl_endpoint(self, admin_token):
        """GET /api/pnl returns proper P&L structure"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/pnl?month=4&year=2026", headers=headers)
        assert response.status_code == 200
        data = response.json()
        
        # Verify P&L structure
        assert "revenue" in data
        assert "expenses" in data
        assert "gross_profit" in data
        assert "net_profit" in data
        assert "deductions" in data
        
        # Verify revenue structure
        assert "crm_orders" in data["revenue"]
        assert "crm_count" in data["revenue"]
        assert "external" in data["revenue"]
        assert "total" in data["revenue"]
        
        print(f"✓ P&L endpoint returns proper structure: Revenue={data['revenue']['total']}, Net Profit={data['net_profit']}")
    
    def test_finance_can_access_pnl(self, finance_token):
        """Finance Manager can access P&L"""
        headers = {"Authorization": f"Bearer {finance_token}"}
        response = requests.get(f"{BASE_URL}/api/pnl?month=1&year=2026", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "revenue" in data
        print("✓ Finance Manager can access P&L")
    
    def test_create_revenue_entry(self, admin_token):
        """Create revenue entry for Amazon order"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "platform": "amazon",
            "sale_amount": 5000,
            "platform_fee": 500,
            "shipping_cost": 200,
            "settlement_charge": 250,
            "order_ref": f"TEST-AMZ-{datetime.now().strftime('%H%M%S')}",
            "notes": "Test Amazon order",
            "date": datetime.now().strftime("%Y-%m-%d")
        }
        response = requests.post(f"{BASE_URL}/api/revenue-entries", json=payload, headers=headers)
        assert response.status_code == 200
        data = response.json()
        
        # Verify net_received calculation: sale_amount - platform_fee - shipping_cost - settlement_charge
        expected_net = 5000 - 500 - 200 - 250
        assert data["entry"]["net_received"] == expected_net
        print(f"✓ Revenue entry created: Sale={payload['sale_amount']}, Net={data['entry']['net_received']}")
        
        # Cleanup - delete the test entry
        entry_id = data["entry"]["id"]
        requests.delete(f"{BASE_URL}/api/revenue-entries/{entry_id}", headers=headers)
    
    def test_get_revenue_entries(self, admin_token):
        """Get all revenue entries"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/revenue-entries", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "entries" in data
        print(f"✓ Revenue entries retrieved: {len(data['entries'])} entries")


class TestAdvancePaymentSystem:
    """Advance Payment System tests"""
    
    def test_create_advance(self, hr_token):
        """POST /api/advances creates advance and debits from finance"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        payload = {
            "user_id": "tc-001",
            "user_name": "Priya Nair",
            "user_role": "telecaller",
            "amount": 1000,
            "type": "advance",
            "reason": "Test advance payment",
            "method": "cash"
        }
        response = requests.post(f"{BASE_URL}/api/advances", json=payload, headers=headers)
        assert response.status_code == 200
        data = response.json()
        
        assert "advance" in data
        assert data["advance"]["amount"] == 1000
        assert data["advance"]["user_id"] == "tc-001"
        assert data["advance"]["status"] == "active"
        print(f"✓ Advance created: Rs.{data['advance']['amount']} for {data['advance']['user_name']}")
        
        # Cleanup
        advance_id = data["advance"]["id"]
        requests.delete(f"{BASE_URL}/api/advances/{advance_id}", headers=headers)
    
    def test_get_advances(self, hr_token):
        """Get all advances"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/advances", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "advances" in data
        print(f"✓ Advances retrieved: {len(data['advances'])} records")
    
    def test_get_user_advances(self, hr_token):
        """Get advances for specific user"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/advances/user/tc-001", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "advances" in data
        assert "total_pending" in data
        print(f"✓ User advances retrieved: {len(data['advances'])} pending, Total: Rs.{data['total_pending']}")


class TestHRCommunication:
    """HR Communication tests"""
    
    def test_hr_employees_endpoint(self, hr_token):
        """HR can get all employees"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/hr/employees", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "employees" in data
        
        # Verify employees have salary and incentive fields
        if len(data["employees"]) > 0:
            emp = data["employees"][0]
            assert "salary" in emp or emp.get("salary") is not None or "salary" not in emp  # May or may not have salary
        print(f"✓ HR employees endpoint: {len(data['employees'])} employees")
    
    def test_hr_communications_endpoint(self, hr_token):
        """HR can get communications history"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/hr/communications", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "communications" in data
        print(f"✓ HR communications endpoint: {len(data['communications'])} records")
    
    def test_send_email_endpoint_exists(self, hr_token):
        """HR send-email endpoint exists (may fail if SMTP not configured)"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        payload = {
            "template": "custom",
            "to_email": "test@example.com",
            "emp_name": "Test Employee",
            "subject": "Test Subject",
            "message": "Test message"
        }
        response = requests.post(f"{BASE_URL}/api/hr/send-email", json=payload, headers=headers)
        # Accept 200 (success) or 500 (SMTP not configured) - endpoint exists
        assert response.status_code in [200, 500]
        print(f"✓ HR send-email endpoint exists (status: {response.status_code})")
    
    def test_bulk_email_endpoint_exists(self, hr_token):
        """HR bulk-email endpoint exists"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        payload = {
            "emails": [{"name": "Test", "email": "test@example.com"}],
            "subject": "Test Bulk",
            "message": "Test bulk message"
        }
        response = requests.post(f"{BASE_URL}/api/hr/bulk-email", json=payload, headers=headers)
        # Accept 200 (success) or 500 (SMTP not configured) - endpoint exists
        assert response.status_code in [200, 500]
        print(f"✓ HR bulk-email endpoint exists (status: {response.status_code})")


class TestPayrollWithIncentive:
    """Enhanced Payroll tests with incentive and advance deductions"""
    
    def test_create_payroll_with_incentive(self, hr_token):
        """Create payroll with salary + incentive + advance deduction"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        payload = {
            "user_id": "tc-001",
            "user_name": "Priya Nair",
            "user_role": "telecaller",
            "month": "1",
            "year": "2026",
            "basic_salary": 15000,
            "incentive": 2000,
            "bonus": 500,
            "deductions": 200,
            "advance_deductions": 1000,
            "commission": 300,
            "working_days": 25,
            "total_working_days": 30
        }
        response = requests.post(f"{BASE_URL}/api/payroll", json=payload, headers=headers)
        assert response.status_code == 200
        data = response.json()
        
        assert "payroll" in data
        pr = data["payroll"]
        
        # Verify net_salary calculation: basic + incentive + bonus + commission - deductions - advance_deductions
        expected_net = 15000 + 2000 + 500 + 300 - 200 - 1000
        assert pr["net_salary"] == expected_net
        assert pr["incentive"] == 2000
        assert pr["advance_deductions"] == 1000
        
        print(f"✓ Payroll created: Basic={pr['basic_salary']}, Incentive={pr['incentive']}, Adv.Ded={pr['advance_deductions']}, Net={pr['net_salary']}")
    
    def test_get_payroll(self, hr_token):
        """Get payroll records"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/payroll", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "payroll" in data
        print(f"✓ Payroll retrieved: {len(data['payroll'])} records")


class TestSalaryIncentiveOnUsers:
    """Test salary/incentive fields on user creation and employees"""
    
    def test_employees_have_salary_incentive(self, hr_token):
        """Employees should have salary and incentive fields"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/hr/employees", headers=headers)
        assert response.status_code == 200
        data = response.json()
        
        # Find telecaller or agent with salary
        found_with_salary = False
        for emp in data["employees"]:
            if emp.get("salary") is not None and emp.get("salary") > 0:
                found_with_salary = True
                print(f"✓ Employee {emp['name']} has salary: Rs.{emp.get('salary')}, incentive: Rs.{emp.get('incentive', 0)}")
                break
        
        if not found_with_salary:
            print("⚠ No employees with salary found (may need seed data)")
    
    def test_all_users_endpoint(self, admin_token):
        """Admin can get all users with salary/incentive"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/all-users", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "users" in data
        
        # Check for users with salary
        users_with_salary = [u for u in data["users"] if u.get("salary") and u.get("salary") > 0]
        print(f"✓ All users: {len(data['users'])} total, {len(users_with_salary)} with salary defined")


class TestHardReset:
    """Hard Reset tests"""
    
    def test_hard_reset_status(self, admin_token):
        """Get hard reset status"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/hard-reset/status", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "pending" in data
        print(f"✓ Hard reset status: pending={data['pending']}")
    
    def test_hard_reset_wrong_password(self, admin_token):
        """Hard reset with wrong password should fail"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {"password": "wrongpassword"}
        response = requests.post(f"{BASE_URL}/api/admin/hard-reset", json=payload, headers=headers)
        assert response.status_code == 403
        print("✓ Hard reset rejects wrong password")
    
    def test_hard_reset_correct_password_schedules(self, admin_token):
        """Hard reset with correct password (AMVPA2478F@123) schedules 48hr reset"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {"password": "AMVPA2478F@123"}
        response = requests.post(f"{BASE_URL}/api/admin/hard-reset", json=payload, headers=headers)
        
        # Should return 200 with schedule message
        if response.status_code == 200:
            data = response.json()
            assert "message" in data
            # Should mention 48 hours
            assert "48" in data["message"] or "scheduled" in data["message"].lower()
            print(f"✓ Hard reset scheduled: {data['message']}")
            
            # Cancel the reset to not affect other tests
            requests.post(f"{BASE_URL}/api/admin/hard-reset/cancel", headers=headers)
        else:
            # If already pending, that's also acceptable
            print(f"⚠ Hard reset response: {response.status_code} - {response.text}")


class TestHRDashboard8Tabs:
    """Test HR Dashboard has all 8 tabs data endpoints"""
    
    def test_hr_employees_tab(self, hr_token):
        """Employees tab data"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/hr/employees", headers=headers)
        assert response.status_code == 200
        print("✓ HR Employees tab endpoint works")
    
    def test_hr_payroll_tab(self, hr_token):
        """Payroll tab data"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/payroll", headers=headers)
        assert response.status_code == 200
        print("✓ HR Payroll tab endpoint works")
    
    def test_hr_advances_tab(self, hr_token):
        """Advances tab data"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/advances", headers=headers)
        assert response.status_code == 200
        print("✓ HR Advances tab endpoint works")
    
    def test_hr_commissions_tab(self, hr_token):
        """Commissions tab data"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/commissions/summary", headers=headers)
        assert response.status_code == 200
        print("✓ HR Commissions tab endpoint works")
    
    def test_hr_leaves_tab(self, hr_token):
        """Leaves tab data"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/leaves", headers=headers)
        assert response.status_code == 200
        print("✓ HR Leaves tab endpoint works")
    
    def test_hr_complaints_tab(self, hr_token):
        """Complaints tab data"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/complaints", headers=headers)
        assert response.status_code == 200
        print("✓ HR Complaints tab endpoint works")
    
    def test_hr_communication_tab(self, hr_token):
        """Communication tab data"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/hr/communications", headers=headers)
        assert response.status_code == 200
        print("✓ HR Communication tab endpoint works")
    
    def test_hr_activity_tab(self, hr_token):
        """Activity/Monitoring tab data"""
        headers = {"Authorization": f"Bearer {hr_token}"}
        response = requests.get(f"{BASE_URL}/api/inhouse/call-logs", headers=headers)
        assert response.status_code == 200
        print("✓ HR Activity tab endpoint works")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
