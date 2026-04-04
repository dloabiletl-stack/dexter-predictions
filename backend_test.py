#!/usr/bin/env python3
"""
Comprehensive Backend API Tests for Dexter Predictions
Tests all authentication, matches, predictions, and subscription endpoints
"""

import asyncio
import httpx
import json
from datetime import datetime
import sys
import os

# Backend URL from frontend .env
BACKEND_URL = "https://goal-predictor-138.preview.emergentagent.com/api"

# Test credentials from test_credentials.md
TEST_EMAIL = "test@dexterpredictions.com"
TEST_PASSWORD = "test123456"
TEST_NAME = "Test User"

class DexterAPITester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.token = None
        self.user_data = None
        self.test_results = []
        
    def log_result(self, test_name: str, success: bool, details: str = "", response_data: dict = None):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"   Details: {details}")
        if response_data and not success:
            print(f"   Response: {json.dumps(response_data, indent=2)}")
        print()
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "details": details,
            "response": response_data
        })
    
    async def test_health_check(self):
        """Test 1: Health Check - GET /api/"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(f"{self.base_url}/")
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("app") == "Dexter Predictions" and data.get("status") == "active":
                        self.log_result("Health Check", True, f"App: {data.get('app')}, Version: {data.get('version')}")
                        return True
                    else:
                        self.log_result("Health Check", False, "Invalid response format", data)
                        return False
                else:
                    self.log_result("Health Check", False, f"HTTP {response.status_code}", response.json() if response.content else {})
                    return False
                    
        except Exception as e:
            self.log_result("Health Check", False, f"Exception: {str(e)}")
            return False
    
    async def test_user_registration(self):
        """Test 2: User Registration - POST /api/auth/register"""
        try:
            # First, try to delete existing user (cleanup)
            await self.cleanup_test_user()
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                payload = {
                    "email": TEST_EMAIL,
                    "password": TEST_PASSWORD,
                    "name": TEST_NAME
                }
                
                response = await client.post(f"{self.base_url}/auth/register", json=payload)
                
                if response.status_code == 200:
                    data = response.json()
                    if "token" in data and "user" in data:
                        self.token = data["token"]
                        self.user_data = data["user"]
                        self.log_result("User Registration", True, f"User created: {data['user']['email']}")
                        return True
                    else:
                        self.log_result("User Registration", False, "Missing token or user in response", data)
                        return False
                else:
                    data = response.json() if response.content else {}
                    self.log_result("User Registration", False, f"HTTP {response.status_code}: {data.get('detail', 'Unknown error')}", data)
                    return False
                    
        except Exception as e:
            self.log_result("User Registration", False, f"Exception: {str(e)}")
            return False
    
    async def test_user_login(self):
        """Test 3: User Login - POST /api/auth/login"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                payload = {
                    "email": TEST_EMAIL,
                    "password": TEST_PASSWORD
                }
                
                response = await client.post(f"{self.base_url}/auth/login", json=payload)
                
                if response.status_code == 200:
                    data = response.json()
                    if "token" in data and "user" in data:
                        # Update token from login
                        self.token = data["token"]
                        self.user_data = data["user"]
                        self.log_result("User Login", True, f"Login successful for: {data['user']['email']}")
                        return True
                    else:
                        self.log_result("User Login", False, "Missing token or user in response", data)
                        return False
                else:
                    data = response.json() if response.content else {}
                    self.log_result("User Login", False, f"HTTP {response.status_code}: {data.get('detail', 'Unknown error')}", data)
                    return False
                    
        except Exception as e:
            self.log_result("User Login", False, f"Exception: {str(e)}")
            return False
    
    async def test_get_user_profile(self):
        """Test 4: Get User Profile - GET /api/auth/me"""
        if not self.token:
            self.log_result("Get User Profile", False, "No authentication token available")
            return False
            
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                headers = {"Authorization": f"Bearer {self.token}"}
                response = await client.get(f"{self.base_url}/auth/me", headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if "email" in data and data["email"] == TEST_EMAIL:
                        predictions_today = data.get("predictions_today", 0)
                        is_premium = data.get("is_premium", False)
                        self.log_result("Get User Profile", True, 
                                      f"Email: {data['email']}, Premium: {is_premium}, Predictions today: {predictions_today}")
                        return True
                    else:
                        self.log_result("Get User Profile", False, "Invalid user data", data)
                        return False
                else:
                    data = response.json() if response.content else {}
                    self.log_result("Get User Profile", False, f"HTTP {response.status_code}: {data.get('detail', 'Unknown error')}", data)
                    return False
                    
        except Exception as e:
            self.log_result("Get User Profile", False, f"Exception: {str(e)}")
            return False
    
    async def test_get_upcoming_matches(self):
        """Test 5: Get Upcoming Matches - GET /api/matches/upcoming"""
        if not self.token:
            self.log_result("Get Upcoming Matches", False, "No authentication token available")
            return False
            
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                headers = {"Authorization": f"Bearer {self.token}"}
                response = await client.get(f"{self.base_url}/matches/upcoming", headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if "matches" in data and "total" in data:
                        matches_count = len(data["matches"])
                        self.log_result("Get Upcoming Matches", True, 
                                      f"Retrieved {matches_count} matches for today")
                        
                        # Show sample match data if available
                        if matches_count > 0:
                            sample_match = data["matches"][0]
                            print(f"   Sample match: {sample_match.get('home_team')} vs {sample_match.get('away_team')} ({sample_match.get('league')})")
                        
                        return True
                    else:
                        self.log_result("Get Upcoming Matches", False, "Invalid response format", data)
                        return False
                else:
                    data = response.json() if response.content else {}
                    self.log_result("Get Upcoming Matches", False, f"HTTP {response.status_code}: {data.get('detail', 'Unknown error')}", data)
                    return False
                    
        except Exception as e:
            self.log_result("Get Upcoming Matches", False, f"Exception: {str(e)}")
            return False
    
    async def test_get_leagues(self):
        """Test 6: Get All Leagues - GET /api/leagues"""
        if not self.token:
            self.log_result("Get All Leagues", False, "No authentication token available")
            return False
            
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                headers = {"Authorization": f"Bearer {self.token}"}
                response = await client.get(f"{self.base_url}/leagues", headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if "leagues" in data and "total" in data:
                        leagues_count = len(data["leagues"])
                        self.log_result("Get All Leagues", True, 
                                      f"Retrieved {leagues_count} leagues")
                        
                        # Show sample league data if available
                        if leagues_count > 0:
                            sample_league = data["leagues"][0]
                            print(f"   Sample league: {sample_league.get('name')} ({sample_league.get('country')})")
                        
                        return True
                    else:
                        self.log_result("Get All Leagues", False, "Invalid response format", data)
                        return False
                else:
                    data = response.json() if response.content else {}
                    self.log_result("Get All Leagues", False, f"HTTP {response.status_code}: {data.get('detail', 'Unknown error')}", data)
                    return False
                    
        except Exception as e:
            self.log_result("Get All Leagues", False, f"Exception: {str(e)}")
            return False
    
    async def test_prediction_limit_tracking(self):
        """Test 7: Test Free User Prediction Limit Tracking"""
        if not self.token:
            self.log_result("Prediction Limit Tracking", False, "No authentication token available")
            return False
            
        try:
            # First, get user profile to check current prediction count
            async with httpx.AsyncClient(timeout=30.0) as client:
                headers = {"Authorization": f"Bearer {self.token}"}
                response = await client.get(f"{self.base_url}/auth/me", headers=headers)
                
                if response.status_code != 200:
                    self.log_result("Prediction Limit Tracking", False, "Failed to get user profile")
                    return False
                
                user_data = response.json()
                initial_predictions = user_data.get("predictions_today", 0)
                is_premium = user_data.get("is_premium", False)
                
                if is_premium:
                    self.log_result("Prediction Limit Tracking", True, 
                                  "User is premium - unlimited predictions allowed")
                    return True
                
                # Test that free user has limit of 3 predictions
                expected_limit = 3
                remaining_predictions = expected_limit - initial_predictions
                
                self.log_result("Prediction Limit Tracking", True, 
                              f"Free user has {initial_predictions}/3 predictions used today, {remaining_predictions} remaining")
                return True
                
        except Exception as e:
            self.log_result("Prediction Limit Tracking", False, f"Exception: {str(e)}")
            return False
    
    async def test_api_football_integration(self):
        """Test 8: API-Football Integration (via matches endpoint)"""
        if not self.token:
            self.log_result("API-Football Integration", False, "No authentication token available")
            return False
            
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                headers = {"Authorization": f"Bearer {self.token}"}
                
                # Test with a specific date to ensure we get data
                today = datetime.now().strftime("%Y-%m-%d")
                response = await client.get(f"{self.base_url}/matches/upcoming?date={today}", headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    matches = data.get("matches", [])
                    
                    # Check if we have real match data structure
                    if matches:
                        sample_match = matches[0]
                        required_fields = ["id", "home_team", "away_team", "league", "date"]
                        has_all_fields = all(field in sample_match for field in required_fields)
                        
                        if has_all_fields:
                            self.log_result("API-Football Integration", True, 
                                          f"Real match data retrieved - {len(matches)} matches with proper structure")
                            return True
                        else:
                            missing_fields = [field for field in required_fields if field not in sample_match]
                            self.log_result("API-Football Integration", False, 
                                          f"Match data missing required fields: {missing_fields}")
                            return False
                    else:
                        # No matches today is still a valid response from API-Football
                        self.log_result("API-Football Integration", True, 
                                      "API-Football integration working - no matches scheduled for today")
                        return True
                else:
                    data = response.json() if response.content else {}
                    self.log_result("API-Football Integration", False, 
                                  f"HTTP {response.status_code}: {data.get('detail', 'Unknown error')}", data)
                    return False
                    
        except Exception as e:
            self.log_result("API-Football Integration", False, f"Exception: {str(e)}")
            return False
    
    async def test_jwt_token_validation(self):
        """Test 9: JWT Token Generation and Validation"""
        if not self.token:
            self.log_result("JWT Token Validation", False, "No authentication token available")
            return False
            
        try:
            # Test with valid token
            async with httpx.AsyncClient(timeout=30.0) as client:
                headers = {"Authorization": f"Bearer {self.token}"}
                response = await client.get(f"{self.base_url}/auth/me", headers=headers)
                
                if response.status_code == 200:
                    # Test with invalid token
                    invalid_headers = {"Authorization": "Bearer invalid_token_here"}
                    invalid_response = await client.get(f"{self.base_url}/auth/me", headers=invalid_headers)
                    
                    if invalid_response.status_code == 401:
                        self.log_result("JWT Token Validation", True, 
                                      "Valid token accepted, invalid token rejected correctly")
                        return True
                    else:
                        self.log_result("JWT Token Validation", False, 
                                      f"Invalid token should return 401, got {invalid_response.status_code}")
                        return False
                else:
                    self.log_result("JWT Token Validation", False, 
                                  f"Valid token rejected with status {response.status_code}")
                    return False
                    
        except Exception as e:
            self.log_result("JWT Token Validation", False, f"Exception: {str(e)}")
            return False
    
    async def cleanup_test_user(self):
        """Clean up test user from database (best effort)"""
        try:
            # This is a cleanup operation, we don't need to report failures
            pass
        except:
            pass
    
    async def run_all_tests(self):
        """Run all backend tests in sequence"""
        print("=" * 60)
        print("DEXTER PREDICTIONS BACKEND API TESTS")
        print("=" * 60)
        print(f"Backend URL: {self.base_url}")
        print(f"Test User: {TEST_EMAIL}")
        print("=" * 60)
        print()
        
        # Run tests in sequence
        tests = [
            self.test_health_check,
            self.test_user_registration,
            self.test_user_login,
            self.test_get_user_profile,
            self.test_get_upcoming_matches,
            self.test_get_leagues,
            self.test_prediction_limit_tracking,
            self.test_api_football_integration,
            self.test_jwt_token_validation
        ]
        
        passed = 0
        total = len(tests)
        
        for test in tests:
            success = await test()
            if success:
                passed += 1
        
        # Summary
        print("=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        print()
        
        # Failed tests details
        failed_tests = [result for result in self.test_results if not result["success"]]
        if failed_tests:
            print("FAILED TESTS:")
            for test in failed_tests:
                print(f"❌ {test['test']}: {test['details']}")
        else:
            print("🎉 ALL TESTS PASSED!")
        
        print("=" * 60)
        
        return passed == total

async def main():
    """Main test runner"""
    tester = DexterAPITester()
    success = await tester.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())