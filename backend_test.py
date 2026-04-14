import requests
import sys
import json
from datetime import datetime

class CelestaGlowAPITester:
    def __init__(self, base_url="https://sparkle-orders-3.preview.emergentagent.com"):
        self.base_url = base_url
        self.tokens = {}
        self.users = {}
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status, data=None, token=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['Authorization'] = f'Bearer {token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    return True, response.json()
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                self.failed_tests.append(f"{name}: Expected {expected_status}, got {response.status_code}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append(f"{name}: {str(e)}")
            return False, {}

    def test_login(self, email, password, role):
        """Test login for different roles"""
        success, response = self.run_test(
            f"Login as {role}",
            "POST",
            "auth/login",
            200,
            data={"email": email, "password": password}
        )
        if success and 'token' in response:
            self.tokens[role] = response['token']
            self.users[role] = response['user']
            print(f"   Token stored for {role}")
            return True
        return False

    def test_password_reset(self):
        """Test password reset functionality"""
        success, _ = self.run_test(
            "Password Reset",
            "POST",
            "auth/reset-password",
            200,
            data={"email": "telecaller1@celestaglow.com", "new_password": "tc123"}
        )
        return success

    def test_get_products(self, role):
        """Test getting products"""
        success, response = self.run_test(
            f"Get Products ({role})",
            "GET",
            "products",
            200,
            token=self.tokens.get(role)
        )
        if success and 'products' in response:
            products = response['products']
            print(f"   Found {len(products)} products")
            if len(products) >= 6:
                print("   ✅ Expected 6 seeded products found")
                return True
            else:
                print(f"   ❌ Expected 6 products, found {len(products)}")
        return False

    def test_get_regions(self, role):
        """Test getting regions"""
        success, response = self.run_test(
            f"Get Regions ({role})",
            "GET",
            "regions",
            200,
            token=self.tokens.get(role)
        )
        if success and 'regions' in response:
            regions = response['regions']
            print(f"   Found {len(regions)} regions")
            if len(regions) >= 2:
                print("   ✅ Expected 2 seeded regions found")
                return True
            else:
                print(f"   ❌ Expected 2 regions, found {len(regions)}")
        return False

    def test_dashboard_stats(self, role):
        """Test dashboard stats for each role"""
        success, response = self.run_test(
            f"Dashboard Stats ({role})",
            "GET",
            "dashboard/stats",
            200,
            token=self.tokens.get(role)
        )
        if success and 'stats' in response:
            stats = response['stats']
            print(f"   Stats keys: {list(stats.keys())}")
            return True
        return False

    def test_create_lead(self):
        """Test creating a lead as telecaller"""
        lead_data = {
            "phone_number": f"9876543{datetime.now().strftime('%H%M')}",
            "name": "Test Customer",
            "source": "website",
            "product_interest": "sunscreen",
            "urgency": "medium"
        }
        success, response = self.run_test(
            "Create Lead",
            "POST",
            "leads",
            200,
            data=lead_data,
            token=self.tokens.get('telecaller')
        )
        if success and 'lead' in response:
            self.test_lead_id = response['lead']['id']
            print(f"   Created lead: {self.test_lead_id}")
            return True
        return False

    def test_update_lead(self):
        """Test updating a lead with call log"""
        if not hasattr(self, 'test_lead_id'):
            print("   ❌ No lead ID available for update test")
            return False
            
        update_data = {
            "status": "interested",
            "call_log": {
                "status": "interested",
                "remarks": "Customer interested in SPF 50 sunscreen",
                "next_follow_up_date": "2025-01-15"
            }
        }
        success, response = self.run_test(
            "Update Lead with Call Log",
            "PUT",
            f"leads/{self.test_lead_id}",
            200,
            data=update_data,
            token=self.tokens.get('telecaller')
        )
        return success

    def test_create_order(self):
        """Test creating an order"""
        if not hasattr(self, 'test_lead_id'):
            print("   ❌ No lead ID available for order test")
            return False
            
        order_data = {
            "customer_name": "Test Customer",
            "customer_phone": "9876543210",
            "customer_address": "Test Address, Kochi",
            "items": [
                {"product_id": "prod-001", "product_name": "Celesta Glow SPF 50 Sunscreen", "quantity": 2, "price": 599}
            ],
            "total_amount": 1198,
            "payment_type": "cod",
            "lead_id": self.test_lead_id
        }
        success, response = self.run_test(
            "Create Order",
            "POST",
            "orders",
            200,
            data=order_data,
            token=self.tokens.get('telecaller')
        )
        if success and 'order' in response:
            self.test_order_id = response['order']['id']
            print(f"   Created order: {self.test_order_id}")
            return True
        return False

    def test_approve_order(self):
        """Test approving an order as manager"""
        if not hasattr(self, 'test_order_id'):
            print("   ❌ No order ID available for approval test")
            return False
            
        success, response = self.run_test(
            "Approve Order",
            "PUT",
            f"orders/{self.test_order_id}/approve",
            200,
            token=self.tokens.get('manager')
        )
        if success and 'commission' in response:
            commission = response['commission']
            print(f"   Commission created: {commission['commission_amount']} ({commission['commission_percentage']}%)")
            return True
        return False

    def test_ai_parse_lead(self):
        """Test AI lead parsing"""
        message = "Hi, I'm interested in your sunscreen products. My name is Priya and I need SPF 50 for daily use."
        success, response = self.run_test(
            "AI Parse Lead",
            "POST",
            "ai/parse-lead",
            200,
            data={"message": message},
            token=self.tokens.get('telecaller')
        )
        if success and 'parsed' in response:
            parsed = response['parsed']
            print(f"   Parsed data: {json.dumps(parsed, indent=2)}")
            return True
        return False

    def test_get_pending_orders(self):
        """Test getting pending orders as manager"""
        success, response = self.run_test(
            "Get Pending Orders",
            "GET",
            "orders/pending",
            200,
            token=self.tokens.get('manager')
        )
        return success

    def test_get_commissions(self):
        """Test getting commissions"""
        success, response = self.run_test(
            "Get My Commissions",
            "GET",
            "commissions/my",
            200,
            token=self.tokens.get('telecaller')
        )
        return success

def main():
    print("🚀 Starting Celesta Glow CRM API Tests")
    print("=" * 50)
    
    tester = CelestaGlowAPITester()
    
    # Test credentials from the review request
    test_accounts = [
        ("admin@celestaglow.com", "admin123", "admin"),
        ("manager1@celestaglow.com", "mgr123", "manager"),
        ("telecaller1@celestaglow.com", "tc123", "telecaller"),
        ("agent1@celestaglow.com", "agent123", "agent")
    ]
    
    # Test authentication for all roles
    print("\n📋 AUTHENTICATION TESTS")
    print("-" * 30)
    for email, password, role in test_accounts:
        if not tester.test_login(email, password, role):
            print(f"❌ Login failed for {role}, stopping tests")
            return 1
    
    # Test password reset
    tester.test_password_reset()
    
    # Test basic data endpoints
    print("\n📋 DATA ENDPOINT TESTS")
    print("-" * 30)
    tester.test_get_products("telecaller")
    tester.test_get_regions("telecaller")
    
    # Test dashboard stats for each role
    print("\n📋 DASHBOARD STATS TESTS")
    print("-" * 30)
    for role in ["admin", "manager", "telecaller", "agent"]:
        tester.test_dashboard_stats(role)
    
    # Test lead and order workflow
    print("\n📋 WORKFLOW TESTS")
    print("-" * 30)
    if tester.test_create_lead():
        tester.test_update_lead()
        if tester.test_create_order():
            tester.test_approve_order()
    
    # Test additional endpoints
    print("\n📋 ADDITIONAL TESTS")
    print("-" * 30)
    tester.test_get_pending_orders()
    tester.test_get_commissions()
    tester.test_ai_parse_lead()
    
    # Print results
    print("\n" + "=" * 50)
    print(f"📊 FINAL RESULTS")
    print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.failed_tests:
        print(f"\n❌ Failed tests:")
        for failure in tester.failed_tests:
            print(f"   - {failure}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())