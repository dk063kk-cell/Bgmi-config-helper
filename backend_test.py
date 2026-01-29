#!/usr/bin/env python3
"""
BGMI Config Helper Backend API Test Suite
Tests all backend endpoints comprehensively
"""

import requests
import json
import time
from datetime import datetime

# Backend URL from frontend .env
BASE_URL = "https://config-buddy-1.preview.emergentagent.com/api"

class BGMIAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.user_token = None
        self.admin_token = None
        self.test_results = []
        
    def log_test(self, test_name, success, message, response_data=None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        if response_data:
            result["response"] = response_data
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        
    def make_request(self, method, endpoint, data=None, headers=None, token=None):
        """Make HTTP request with proper error handling"""
        url = f"{self.base_url}{endpoint}"
        
        if headers is None:
            headers = {"Content-Type": "application/json"}
            
        if token:
            headers["Authorization"] = f"Bearer {token}"
            
        try:
            if method == "GET":
                response = requests.get(url, headers=headers, timeout=30)
            elif method == "POST":
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == "PUT":
                response = requests.put(url, json=data, headers=headers, timeout=30)
            elif method == "DELETE":
                response = requests.delete(url, headers=headers, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")
                
            return response
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            return None

    def test_authentication(self):
        """Test all authentication endpoints"""
        print("\n=== TESTING AUTHENTICATION ===")
        
        # Test 1: Register regular user
        user_data = {
            "email": "test@example.com",
            "password": "testpass123"
        }
        
        response = self.make_request("POST", "/auth/register", user_data)
        if response and response.status_code == 200:
            data = response.json()
            self.user_token = data.get("access_token")
            self.log_test("User Registration", True, f"User registered successfully. Role: {data.get('role')}")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("User Registration", False, f"Failed: {error_msg}")
            
        # Test 2: Register admin user
        admin_data = {
            "email": "thinkytmr@gmail.com",
            "password": "adminpass123"
        }
        
        response = self.make_request("POST", "/auth/register", admin_data)
        if response and response.status_code == 200:
            data = response.json()
            self.admin_token = data.get("access_token")
            self.log_test("Admin Registration", True, f"Admin registered successfully. Role: {data.get('role')}")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Admin Registration", False, f"Failed: {error_msg}")
            
        # Test 3: Login with valid credentials
        login_data = {
            "email": "test@example.com",
            "password": "testpass123"
        }
        
        response = self.make_request("POST", "/auth/login", login_data)
        if response and response.status_code == 200:
            data = response.json()
            if not self.user_token:  # If registration failed, get token from login
                self.user_token = data.get("access_token")
            self.log_test("User Login", True, f"Login successful. Balance: {data.get('wallet_balance')}")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("User Login", False, f"Failed: {error_msg}")
            
        # Test 4: Login with invalid credentials
        invalid_login = {
            "email": "test@example.com",
            "password": "wrongpassword"
        }
        
        response = self.make_request("POST", "/auth/login", invalid_login)
        if response and response.status_code == 401:
            self.log_test("Invalid Login", True, "Correctly rejected invalid credentials")
        else:
            self.log_test("Invalid Login", False, "Should have rejected invalid credentials")
            
        # Test 5: Forgot password
        forgot_data = {"email": "test@example.com"}
        
        response = self.make_request("POST", "/auth/forgot-password", forgot_data)
        if response and response.status_code == 200:
            data = response.json()
            reset_code = data.get("reset_code")
            self.log_test("Forgot Password", True, f"Reset code generated: {reset_code}")
            
            # Test 6: Reset password with valid code
            if reset_code:
                reset_data = {
                    "email": "test@example.com",
                    "reset_code": reset_code,
                    "new_password": "newpass123"
                }
                
                response = self.make_request("POST", "/auth/reset-password", reset_data)
                if response and response.status_code == 200:
                    self.log_test("Reset Password", True, "Password reset successful")
                else:
                    error_msg = response.json().get("detail", "Unknown error") if response else "No response"
                    self.log_test("Reset Password", False, f"Failed: {error_msg}")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Forgot Password", False, f"Failed: {error_msg}")
            
        # Test 7: Get current user info
        if self.user_token:
            response = self.make_request("GET", "/auth/me", token=self.user_token)
            if response and response.status_code == 200:
                data = response.json()
                self.log_test("Get User Info", True, f"User info retrieved: {data.get('email')}")
            else:
                error_msg = response.json().get("detail", "Unknown error") if response else "No response"
                self.log_test("Get User Info", False, f"Failed: {error_msg}")

    def test_system_popup(self):
        """Test system popup endpoints"""
        print("\n=== TESTING SYSTEM POPUP ===")
        
        # Test 1: Get system popup (no auth required)
        response = self.make_request("GET", "/system-popup")
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("Get System Popup", True, f"Popup retrieved. Enabled: {data.get('enabled')}")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Get System Popup", False, f"Failed: {error_msg}")
            
        # Test 2: Update system popup (admin only)
        if self.admin_token:
            popup_data = {
                "enabled": True,
                "message": "Test popup message from API test"
            }
            
            response = self.make_request("PUT", "/admin/system-popup", popup_data, token=self.admin_token)
            if response and response.status_code == 200:
                self.log_test("Update System Popup (Admin)", True, "Popup updated successfully")
            else:
                error_msg = response.json().get("detail", "Unknown error") if response else "No response"
                self.log_test("Update System Popup (Admin)", False, f"Failed: {error_msg}")
                
        # Test 3: Try to update popup with regular user (should fail)
        if self.user_token:
            popup_data = {
                "enabled": False,
                "message": "Unauthorized attempt"
            }
            
            response = self.make_request("PUT", "/admin/system-popup", popup_data, token=self.user_token)
            if response and response.status_code == 403:
                self.log_test("Update System Popup (User)", True, "Correctly rejected non-admin user")
            else:
                self.log_test("Update System Popup (User)", False, "Should have rejected non-admin user")

    def test_configs(self):
        """Test config management endpoints"""
        print("\n=== TESTING CONFIG MANAGEMENT ===")
        
        if not self.user_token:
            self.log_test("Config Tests", False, "No user token available")
            return
            
        # Test 1: Get all configs
        response = self.make_request("GET", "/configs", token=self.user_token)
        if response and response.status_code == 200:
            configs = response.json()
            self.log_test("Get Configs", True, f"Retrieved {len(configs)} configs")
            
            # Test 2: Get single config (if configs exist)
            if configs:
                config_id = configs[0]["_id"]
                response = self.make_request("GET", f"/configs/{config_id}", token=self.user_token)
                if response and response.status_code == 200:
                    config = response.json()
                    self.log_test("Get Single Config", True, f"Config retrieved: {config.get('name')}")
                    
                    # Test 3: Try to purchase config (should fail - insufficient credits)
                    purchase_data = {"config_id": config_id}
                    response = self.make_request("POST", "/configs/purchase", purchase_data, token=self.user_token)
                    if response and response.status_code == 400:
                        error_msg = response.json().get("detail", "")
                        if "insufficient" in error_msg.lower():
                            self.log_test("Config Purchase (Insufficient Credits)", True, "Correctly rejected due to insufficient credits")
                        else:
                            self.log_test("Config Purchase (Insufficient Credits)", False, f"Unexpected error: {error_msg}")
                    else:
                        self.log_test("Config Purchase (Insufficient Credits)", False, "Should have failed due to insufficient credits")
                else:
                    error_msg = response.json().get("detail", "Unknown error") if response else "No response"
                    self.log_test("Get Single Config", False, f"Failed: {error_msg}")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Get Configs", False, f"Failed: {error_msg}")

    def test_wallet(self):
        """Test wallet endpoints"""
        print("\n=== TESTING WALLET SYSTEM ===")
        
        if not self.user_token:
            self.log_test("Wallet Tests", False, "No user token available")
            return
            
        # Test 1: Get wallet balance
        response = self.make_request("GET", "/wallet/balance", token=self.user_token)
        if response and response.status_code == 200:
            data = response.json()
            balance = data.get("balance", 0)
            self.log_test("Get Wallet Balance", True, f"Current balance: {balance} credits")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Get Wallet Balance", False, f"Failed: {error_msg}")
            
        # Test 2: Get transaction history
        response = self.make_request("GET", "/wallet/transactions", token=self.user_token)
        if response and response.status_code == 200:
            transactions = response.json()
            self.log_test("Get Transactions", True, f"Retrieved {len(transactions)} transactions")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Get Transactions", False, f"Failed: {error_msg}")
            
        # Test 3: Admin wallet adjustment
        if self.admin_token:
            adjustment_data = {
                "user_email": "test@example.com",
                "amount": 100,
                "description": "Test credit addition"
            }
            
            response = self.make_request("POST", "/admin/wallet/adjust", adjustment_data, token=self.admin_token)
            if response and response.status_code == 200:
                data = response.json()
                self.log_test("Admin Wallet Adjustment", True, f"Credits added. New balance: {data.get('new_balance')}")
            else:
                error_msg = response.json().get("detail", "Unknown error") if response else "No response"
                self.log_test("Admin Wallet Adjustment", False, f"Failed: {error_msg}")

    def test_coupons(self):
        """Test coupon system"""
        print("\n=== TESTING COUPON SYSTEM ===")
        
        if not self.user_token:
            self.log_test("Coupon Tests", False, "No user token available")
            return
            
        # Test 1: Redeem WELCOME50 coupon
        coupon_data = {"code": "WELCOME50"}
        
        response = self.make_request("POST", "/coupons/redeem", coupon_data, token=self.user_token)
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("Redeem WELCOME50", True, f"Coupon redeemed. Credits added: {data.get('credits_added')}")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Redeem WELCOME50", False, f"Failed: {error_msg}")
            
        # Test 2: Try to redeem same coupon again (should fail)
        response = self.make_request("POST", "/coupons/redeem", coupon_data, token=self.user_token)
        if response and response.status_code == 400:
            error_msg = response.json().get("detail", "")
            if "already used" in error_msg.lower():
                self.log_test("Redeem WELCOME50 Again", True, "Correctly rejected already used coupon")
            else:
                self.log_test("Redeem WELCOME50 Again", False, f"Unexpected error: {error_msg}")
        else:
            self.log_test("Redeem WELCOME50 Again", False, "Should have rejected already used coupon")
            
        # Test 3: Try invalid coupon
        invalid_coupon = {"code": "INVALID"}
        
        response = self.make_request("POST", "/coupons/redeem", invalid_coupon, token=self.user_token)
        if response and response.status_code == 404:
            self.log_test("Invalid Coupon", True, "Correctly rejected invalid coupon")
        else:
            self.log_test("Invalid Coupon", False, "Should have rejected invalid coupon")

    def test_billing_packs(self):
        """Test billing pack endpoints"""
        print("\n=== TESTING BILLING PACKS ===")
        
        # Test 1: Get billing packs (no auth required)
        response = self.make_request("GET", "/billing-packs")
        if response and response.status_code == 200:
            packs = response.json()
            self.log_test("Get Billing Packs", True, f"Retrieved {len(packs)} packs")
            
            # Test 2: Purchase a pack (if packs exist and user has token)
            if packs and self.user_token:
                pack_id = packs[0]["_id"]
                purchase_data = {"pack_id": pack_id}
                
                response = self.make_request("POST", "/billing/purchase", purchase_data, token=self.user_token)
                if response and response.status_code == 200:
                    data = response.json()
                    self.log_test("Purchase Billing Pack", True, f"Pack purchased. Credits added: {data.get('credits_added')}")
                else:
                    error_msg = response.json().get("detail", "Unknown error") if response else "No response"
                    self.log_test("Purchase Billing Pack", False, f"Failed: {error_msg}")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Get Billing Packs", False, f"Failed: {error_msg}")

    def test_notifications(self):
        """Test notification endpoints"""
        print("\n=== TESTING NOTIFICATIONS ===")
        
        if not self.user_token:
            self.log_test("Notification Tests", False, "No user token available")
            return
            
        # Test 1: Get notifications
        response = self.make_request("GET", "/notifications", token=self.user_token)
        if response and response.status_code == 200:
            notifications = response.json()
            self.log_test("Get Notifications", True, f"Retrieved {len(notifications)} notifications")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Get Notifications", False, f"Failed: {error_msg}")
            
        # Test 2: Admin send notification
        if self.admin_token:
            notification_data = {
                "title": "Test Notification",
                "message": "This is a test notification from API test"
            }
            
            response = self.make_request("POST", "/admin/notifications/send", notification_data, token=self.admin_token)
            if response and response.status_code == 200:
                self.log_test("Send Notification (Admin)", True, "Notification sent successfully")
            else:
                error_msg = response.json().get("detail", "Unknown error") if response else "No response"
                self.log_test("Send Notification (Admin)", False, f"Failed: {error_msg}")

    def test_admin_endpoints(self):
        """Test admin-only endpoints"""
        print("\n=== TESTING ADMIN ENDPOINTS ===")
        
        if not self.admin_token:
            self.log_test("Admin Tests", False, "No admin token available")
            return
            
        # Test 1: Get all users
        response = self.make_request("GET", "/admin/users", token=self.admin_token)
        if response and response.status_code == 200:
            users = response.json()
            self.log_test("Get All Users", True, f"Retrieved {len(users)} users")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Get All Users", False, f"Failed: {error_msg}")
            
        # Test 2: Get all configs (admin view)
        response = self.make_request("GET", "/admin/configs", token=self.admin_token)
        if response and response.status_code == 200:
            configs = response.json()
            self.log_test("Get All Configs (Admin)", True, f"Retrieved {len(configs)} configs")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Get All Configs (Admin)", False, f"Failed: {error_msg}")
            
        # Test 3: Get all coupons
        response = self.make_request("GET", "/admin/coupons", token=self.admin_token)
        if response and response.status_code == 200:
            coupons = response.json()
            self.log_test("Get All Coupons", True, f"Retrieved {len(coupons)} coupons")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Get All Coupons", False, f"Failed: {error_msg}")
            
        # Test 4: Create new coupon
        coupon_data = {
            "code": "TESTAPI50",
            "reward_credits": 50,
            "usage_limit": 100
        }
        
        response = self.make_request("POST", "/admin/coupons", coupon_data, token=self.admin_token)
        if response and response.status_code == 200:
            data = response.json()
            coupon_id = data.get("_id")
            self.log_test("Create Coupon", True, f"Coupon created: {data.get('code')}")
            
            # Test 5: Update coupon
            if coupon_id:
                update_data = {
                    "reward_credits": 75,
                    "enabled": True
                }
                
                response = self.make_request("PUT", f"/admin/coupons/{coupon_id}", update_data, token=self.admin_token)
                if response and response.status_code == 200:
                    self.log_test("Update Coupon", True, "Coupon updated successfully")
                else:
                    error_msg = response.json().get("detail", "Unknown error") if response else "No response"
                    self.log_test("Update Coupon", False, f"Failed: {error_msg}")
        else:
            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
            self.log_test("Create Coupon", False, f"Failed: {error_msg}")

    def test_config_purchase_with_credits(self):
        """Test config purchase after adding credits"""
        print("\n=== TESTING CONFIG PURCHASE WITH CREDITS ===")
        
        if not self.user_token:
            self.log_test("Config Purchase Test", False, "No user token available")
            return
            
        # Get configs first
        response = self.make_request("GET", "/configs", token=self.user_token)
        if response and response.status_code == 200:
            configs = response.json()
            if configs:
                config_id = configs[0]["_id"]
                config_name = configs[0]["name"]
                config_price = configs[0]["price"]
                
                # Check current balance
                balance_response = self.make_request("GET", "/wallet/balance", token=self.user_token)
                if balance_response and balance_response.status_code == 200:
                    current_balance = balance_response.json().get("balance", 0)
                    
                    if current_balance >= config_price:
                        # Try to purchase
                        purchase_data = {"config_id": config_id}
                        response = self.make_request("POST", "/configs/purchase", purchase_data, token=self.user_token)
                        if response and response.status_code == 200:
                            data = response.json()
                            self.log_test("Config Purchase (With Credits)", True, f"Config '{config_name}' purchased. New balance: {data.get('new_balance')}")
                        else:
                            error_msg = response.json().get("detail", "Unknown error") if response else "No response"
                            self.log_test("Config Purchase (With Credits)", False, f"Failed: {error_msg}")
                    else:
                        self.log_test("Config Purchase (With Credits)", False, f"Insufficient balance: {current_balance} < {config_price}")

    def run_all_tests(self):
        """Run all test suites"""
        print("🚀 Starting BGMI Config Helper Backend API Tests")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)
        
        start_time = time.time()
        
        # Run all test suites
        self.test_authentication()
        self.test_system_popup()
        self.test_wallet()
        self.test_coupons()
        self.test_billing_packs()
        self.test_configs()
        self.test_config_purchase_with_credits()
        self.test_notifications()
        self.test_admin_endpoints()
        
        end_time = time.time()
        
        # Print summary
        print("\n" + "=" * 60)
        print("🏁 TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result["success"])
        failed = len(self.test_results) - passed
        
        print(f"Total Tests: {len(self.test_results)}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"⏱️  Duration: {end_time - start_time:.2f} seconds")
        
        if failed > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  - {result['test']}: {result['message']}")
        
        print("\n" + "=" * 60)
        return self.test_results

if __name__ == "__main__":
    tester = BGMIAPITester()
    results = tester.run_all_tests()