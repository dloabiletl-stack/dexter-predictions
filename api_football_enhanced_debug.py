#!/usr/bin/env python3
"""
Enhanced API-Football Debug Test
"""

import asyncio
import httpx
import os
import json
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timedelta

# Load environment variables
ROOT_DIR = Path(__file__).parent / "backend"
load_dotenv(ROOT_DIR / '.env')

API_FOOTBALL_KEY = os.environ.get('API_FOOTBALL_KEY')

async def test_api_football_enhanced():
    """Enhanced API-Football test"""
    print("Enhanced API-Football Integration Test...")
    print(f"API Key: {API_FOOTBALL_KEY[:10]}..." if API_FOOTBALL_KEY else "No API Key found")
    print()
    
    if not API_FOOTBALL_KEY:
        print("❌ No API-Football key found in environment")
        return False
    
    headers = {
        "x-apisports-key": API_FOOTBALL_KEY
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Test 1: API Status
        try:
            print("1. Testing API Status...")
            url = "https://v3.football.api-sports.io/status"
            response = await client.get(url, headers=headers)
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"Full response: {json.dumps(data, indent=2)}")
                
                # Check if we have account info
                account = data.get('response', {}).get('account', {})
                requests = data.get('response', {}).get('requests', {})
                
                if account:
                    print(f"Account: {account}")
                if requests:
                    print(f"Requests: {requests}")
            else:
                print(f"Error response: {response.text}")
            
            print("-" * 60)
            
        except Exception as e:
            print(f"Status test failed: {str(e)}")
            print("-" * 60)
        
        # Test 2: Try different dates (past dates more likely to have data)
        test_dates = [
            "2024-12-15",  # Past date with likely matches
            "2024-12-14",
            "2024-12-13",
            "2024-01-01",  # New Year's Day
            "2023-12-25"   # Christmas Day
        ]
        
        for test_date in test_dates:
            try:
                print(f"2. Testing fixtures for {test_date}...")
                url = f"https://v3.football.api-sports.io/fixtures?date={test_date}"
                response = await client.get(url, headers=headers)
                print(f"Status Code: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    fixtures = data.get('response', [])
                    print(f"Fixtures found: {len(fixtures)}")
                    
                    if fixtures:
                        sample = fixtures[0]
                        teams = sample.get('teams', {})
                        home = teams.get('home', {}).get('name', 'Unknown')
                        away = teams.get('away', {}).get('name', 'Unknown')
                        league = sample.get('league', {}).get('name', 'Unknown')
                        print(f"Sample match: {home} vs {away} ({league})")
                        break  # Found data, no need to test more dates
                else:
                    print(f"Error: {response.text}")
                
                print("-" * 60)
                
            except Exception as e:
                print(f"Fixtures test failed for {test_date}: {str(e)}")
                print("-" * 60)
        
        # Test 3: Try major leagues specifically
        major_leagues = [39, 140, 135, 78, 61]  # Premier League, La Liga, Serie A, Bundesliga, Ligue 1
        
        for league_id in major_leagues:
            try:
                print(f"3. Testing league {league_id}...")
                url = f"https://v3.football.api-sports.io/leagues?id={league_id}"
                response = await client.get(url, headers=headers)
                print(f"Status Code: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    leagues = data.get('response', [])
                    print(f"Leagues found: {len(leagues)}")
                    
                    if leagues:
                        league = leagues[0]['league']
                        print(f"League: {league.get('name')} ({league.get('country')})")
                        break  # Found data, no need to test more leagues
                else:
                    print(f"Error: {response.text}")
                
                print("-" * 60)
                
            except Exception as e:
                print(f"League test failed for {league_id}: {str(e)}")
                print("-" * 60)

if __name__ == "__main__":
    asyncio.run(test_api_football_enhanced())