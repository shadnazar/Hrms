import requests
import sys
import json
from datetime import datetime

class NewFeaturesAPITester:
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

    def test_get_all_users(self):
        """Test GET /api/all-users endpoint"""
        success, response = self.run_test(
            "Get All Users (Admin)",
            "GET",
            "all-users",
            200,
            token=self.tokens.get('admin')
        )
        if success and 'users' in response:
            users = response['users']
            print(f"   Found {len(users)} total users")
            
            # Group by role to verify structure
            roles = {}
            for user in users:
                role = user.get('role', 'unknown')
                if role not in roles:
                    roles[role] = 0
                roles[role] += 1
            
            print(f"   Users by role: {roles}")
            
            # Check if we have all expected roles
            expected_roles = ['admin', 'sales_manager', 'district_manager', 'telecaller', 'agent', 
                            'finance_manager', 'hr_manager', 'social_media_manager', 
                            'inhouse_telecaller', 'content_strategist']
            
            found_roles = set(roles.keys())
            missing_roles = set(expected_roles) - found_roles
            
            if missing_roles:
                print(f"   ❌ Missing roles: {missing_roles}")
                return False
            else:
                print(f"   ✅ All expected roles found")
                return True
        return False

    def test_create_state(self):
        """Test POST /api/states endpoint"""
        state_data = {
            "name": "Tamil Nadu",
            "districts": ["Chennai", "Coimbatore", "Madurai", "Salem", "Tiruchirappalli"]
        }
        success, response = self.run_test(
            "Create State",
            "POST",
            "states",
            200,
            data=state_data,
            token=self.tokens.get('admin')
        )
        if success and 'state' in response:
            self.test_state_id = response['state']['id']
            print(f"   Created state: {self.test_state_id}")
            return True
        return False

    def test_get_states(self):
        """Test GET /api/states endpoint"""
        success, response = self.run_test(
            "Get States",
            "GET",
            "states",
            200,
            token=self.tokens.get('admin')
        )
        if success and 'states' in response:
            states = response['states']
            print(f"   Found {len(states)} states")
            return True
        return False

    def test_create_hr_manager(self):
        """Test POST /api/hr-managers endpoint"""
        hr_data = {
            "name": "Test HR Manager",
            "email": f"testhr{datetime.now().strftime('%H%M%S')}@celestaglow.com",
            "password": "hr123"
        }
        success, response = self.run_test(
            "Create HR Manager",
            "POST",
            "hr-managers",
            200,
            data=hr_data,
            token=self.tokens.get('admin')
        )
        if success and 'user' in response:
            print(f"   Created HR Manager: {response['user']['id']}")
            return True
        return False

    def test_create_social_media_manager(self):
        """Test POST /api/social-media-managers endpoint"""
        smm_data = {
            "name": "Test Social Media Manager",
            "email": f"testsmm{datetime.now().strftime('%H%M%S')}@celestaglow.com",
            "password": "social123"
        }
        success, response = self.run_test(
            "Create Social Media Manager",
            "POST",
            "social-media-managers",
            200,
            data=smm_data,
            token=self.tokens.get('admin')
        )
        if success and 'user' in response:
            print(f"   Created Social Media Manager: {response['user']['id']}")
            return True
        return False

    def test_create_inhouse_telecaller(self):
        """Test POST /api/inhouse-telecallers endpoint"""
        iht_data = {
            "name": "Test In-House Telecaller",
            "email": f"testiht{datetime.now().strftime('%H%M%S')}@celestaglow.com",
            "password": "ih123"
        }
        success, response = self.run_test(
            "Create In-House Telecaller",
            "POST",
            "inhouse-telecallers",
            200,
            data=iht_data,
            token=self.tokens.get('admin')
        )
        if success and 'user' in response:
            print(f"   Created In-House Telecaller: {response['user']['id']}")
            return True
        return False

    def test_create_content_strategist(self):
        """Test POST /api/content-strategists endpoint"""
        cs_data = {
            "name": "Test Content Strategist",
            "email": f"testcs{datetime.now().strftime('%H%M%S')}@celestaglow.com",
            "password": "cs123"
        }
        success, response = self.run_test(
            "Create Content Strategist",
            "POST",
            "content-strategists",
            200,
            data=cs_data,
            token=self.tokens.get('admin')
        )
        if success and 'user' in response:
            print(f"   Created Content Strategist: {response['user']['id']}")
            return True
        return False

    def test_telecaller_with_language(self):
        """Test creating telecaller with language field"""
        tc_data = {
            "name": "Test Telecaller with Language",
            "email": f"testlang{datetime.now().strftime('%H%M%S')}@celestaglow.com",
            "password": "tc123",
            "language": "Malayalam, Hindi, English"
        }
        success, response = self.run_test(
            "Create Telecaller with Language",
            "POST",
            "telecallers",
            200,
            data=tc_data,
            token=self.tokens.get('sales_manager')
        )
        if success and 'user' in response:
            user = response['user']
            print(f"   Created Telecaller: {user['id']}")
            if 'language' in user:
                print(f"   Language field: {user['language']}")
                return True
            else:
                print("   ❌ Language field missing in response")
                return False
        return False

    def test_user_update_with_password(self):
        """Test updating user with password change"""
        # First create a test user
        test_user_data = {
            "name": "Test Update User",
            "email": f"testupdate{datetime.now().strftime('%H%M%S')}@celestaglow.com",
            "password": "test123"
        }
        create_success, create_response = self.run_test(
            "Create Test User for Update",
            "POST",
            "telecallers",
            200,
            data=test_user_data,
            token=self.tokens.get('admin')
        )
        
        if create_success and 'user' in create_response:
            user_id = create_response['user']['id']
            
            # Now update the user with new password
            update_data = {
                "name": "Updated Test User",
                "password": "newpassword123",
                "language": "Tamil, English"
            }
            success, response = self.run_test(
                "Update User with Password",
                "PUT",
                f"users/{user_id}/update",
                200,
                data=update_data,
                token=self.tokens.get('admin')
            )
            return success
        return False

    def test_audit_logs(self):
        """Test GET /api/audit-logs endpoint"""
        success, response = self.run_test(
            "Get Audit Logs",
            "GET",
            "audit-logs",
            200,
            token=self.tokens.get('admin')
        )
        if success and 'audit_logs' in response:
            logs = response['audit_logs']
            print(f"   Found {len(logs)} audit log entries")
            if logs:
                latest_log = logs[0]
                print(f"   Latest log: {latest_log.get('action', 'N/A')} by {latest_log.get('changed_by_name', 'N/A')}")
            return True
        return False

    def test_leaves_workflow(self):
        """Test leave request workflow"""
        # Create leave request
        leave_data = {
            "type": "casual",
            "start_date": "2025-01-20",
            "end_date": "2025-01-22",
            "reason": "Personal work"
        }
        success, response = self.run_test(
            "Create Leave Request",
            "POST",
            "leaves",
            200,
            data=leave_data,
            token=self.tokens.get('telecaller')
        )
        
        if success and 'leave' in response:
            leave_id = response['leave']['id']
            print(f"   Created leave request: {leave_id}")
            
            # Approve leave as HR manager
            approve_success, _ = self.run_test(
                "Approve Leave Request",
                "PUT",
                f"leaves/{leave_id}/approve",
                200,
                data={"status": "approved"},
                token=self.tokens.get('hr_manager')
            )
            return approve_success
        return False

    def test_complaints_workflow(self):
        """Test complaint workflow"""
        # Create complaint
        complaint_data = {
            "subject": "System Access Issue",
            "description": "Unable to access the CRM dashboard properly",
            "category": "technical"
        }
        success, response = self.run_test(
            "Create Complaint",
            "POST",
            "complaints",
            200,
            data=complaint_data,
            token=self.tokens.get('telecaller')
        )
        
        if success and 'complaint' in response:
            complaint_id = response['complaint']['id']
            print(f"   Created complaint: {complaint_id}")
            
            # Resolve complaint as HR manager
            resolve_success, _ = self.run_test(
                "Resolve Complaint",
                "PUT",
                f"complaints/{complaint_id}",
                200,
                data={"status": "resolved", "resolution": "System access has been restored"},
                token=self.tokens.get('hr_manager')
            )
            return resolve_success
        return False

    def test_influencer_workflow(self):
        """Test influencer management workflow"""
        # Create influencer
        influencer_data = {
            "name": "Test Influencer",
            "platform": "instagram",
            "followers": 25000,
            "phone": "9876543210",
            "email": "testinfluencer@example.com",
            "remuneration": 5000
        }
        success, response = self.run_test(
            "Create Influencer",
            "POST",
            "influencers",
            200,
            data=influencer_data,
            token=self.tokens.get('social_media_manager')
        )
        
        if success and 'influencer' in response:
            influencer_id = response['influencer']['id']
            print(f"   Created influencer: {influencer_id}")
            
            # Update influencer with contact log
            update_data = {
                "status": "contacted",
                "contact_log": {
                    "type": "initial_contact",
                    "notes": "Reached out via Instagram DM",
                    "response": "Interested in collaboration"
                }
            }
            update_success, _ = self.run_test(
                "Update Influencer with Contact Log",
                "PUT",
                f"influencers/{influencer_id}",
                200,
                data=update_data,
                token=self.tokens.get('inhouse_telecaller')
            )
            return update_success
        return False

    def test_content_pillar_workflow(self):
        """Test content pillar and brief workflow"""
        # Create content pillar
        pillar_data = {
            "name": "Skincare Education",
            "description": "Educational content about skincare routines and product benefits",
            "target_audience": "Women 25-40",
            "content_types": ["reels", "posts", "stories"]
        }
        success, response = self.run_test(
            "Create Content Pillar",
            "POST",
            "content-pillars",
            200,
            data=pillar_data,
            token=self.tokens.get('social_media_manager')
        )
        
        if success and 'pillar' in response:
            pillar_id = response['pillar']['id']
            print(f"   Created content pillar: {pillar_id}")
            
            # Create content brief
            brief_data = {
                "title": "SPF Benefits Reel",
                "pillar_id": pillar_id,
                "content_type": "reel",
                "platform": "instagram",
                "brief": "Create a 30-second reel explaining the benefits of SPF 50 sunscreen",
                "assigned_to": self.users.get('content_strategist', {}).get('id', 'cs-001'),
                "deadline": "2025-01-25"
            }
            brief_success, brief_response = self.run_test(
                "Create Content Brief",
                "POST",
                "content-briefs",
                200,
                data=brief_data,
                token=self.tokens.get('social_media_manager')
            )
            
            if brief_success and 'brief' in brief_response:
                brief_id = brief_response['brief']['id']
                print(f"   Created content brief: {brief_id}")
                
                # Content strategist writes script
                script_data = {
                    "script": "Hook: Did you know SPF 50 blocks 98% of UV rays?\nBody: Our Celesta Glow SPF 50 provides...\nCTA: Try it today!",
                    "status": "script_ready"
                }
                script_success, _ = self.run_test(
                    "Write Script for Brief",
                    "PUT",
                    f"content-briefs/{brief_id}",
                    200,
                    data=script_data,
                    token=self.tokens.get('content_strategist')
                )
                return script_success
            return brief_success
        return False

def main():
    print("🚀 Starting New Features API Tests")
    print("=" * 50)
    
    tester = NewFeaturesAPITester()
    
    # Test credentials for all 10 roles
    test_accounts = [
        ("admin@celestaglow.com", "admin123", "admin"),
        ("salesmanager@celestaglow.com", "sm123", "sales_manager"),
        ("manager1@celestaglow.com", "mgr123", "district_manager"),
        ("telecaller1@celestaglow.com", "tc123", "telecaller"),
        ("agent1@celestaglow.com", "agent123", "agent"),
        ("finance@celestaglow.com", "fin123", "finance_manager"),
        ("hrmanager@celestaglow.com", "hr123", "hr_manager"),
        ("socialmedia@celestaglow.com", "social123", "social_media_manager"),
        ("inhouse1@celestaglow.com", "ih123", "inhouse_telecaller"),
        ("contentstrat@celestaglow.com", "cs123", "content_strategist")
    ]
    
    # Test authentication for all 10 roles
    print("\n📋 AUTHENTICATION TESTS (10 ROLES)")
    print("-" * 40)
    for email, password, role in test_accounts:
        if not tester.test_login(email, password, role):
            print(f"❌ Login failed for {role}, continuing with other tests")
    
    # Test new admin features
    print("\n📋 ADMIN NEW FEATURES")
    print("-" * 30)
    tester.test_get_all_users()
    tester.test_create_state()
    tester.test_get_states()
    tester.test_audit_logs()
    
    # Test user creation endpoints for all roles
    print("\n📋 USER CREATION ENDPOINTS")
    print("-" * 30)
    tester.test_create_hr_manager()
    tester.test_create_social_media_manager()
    tester.test_create_inhouse_telecaller()
    tester.test_create_content_strategist()
    tester.test_telecaller_with_language()
    tester.test_user_update_with_password()
    
    # Test HR workflows
    print("\n📋 HR WORKFLOWS")
    print("-" * 30)
    tester.test_leaves_workflow()
    tester.test_complaints_workflow()
    
    # Test social media and content workflows
    print("\n📋 SOCIAL MEDIA & CONTENT WORKFLOWS")
    print("-" * 40)
    tester.test_influencer_workflow()
    tester.test_content_pillar_workflow()
    
    # Print results
    print("\n" + "=" * 50)
    print(f"📊 NEW FEATURES TEST RESULTS")
    print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.failed_tests:
        print(f"\n❌ Failed tests:")
        for failure in tester.failed_tests:
            print(f"   - {failure}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())