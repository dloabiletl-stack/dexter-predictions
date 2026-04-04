#!/usr/bin/env python3
"""
Debug API-Football Integration
Test the external API directly to see if it's working
"""

import asyncio
import httpx
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
ROOT_DIR = Path(__file__).parent / "backend"
load_dotenv(ROOT_DIR / '.env')

API_FOOTBALL_KEY = os.environ.get('API_FOOTBALL_KEY')

async def test_api_football_direct():
    """Test API-Football directly"""
    print("Testing API-Football Integration...")
    print(f"API Key: {API_FOOTBALL_KEY[:10]}..." if API_FOOTBALL_KEY else "No API Key found")
    print()
    
    if not API_FOOTBALL_KEY:
        print("❌ No API-Football key found in environment")
        return False
    
    headers = {
        "x-apisports-key": API_FOOTBALL_KEY
    }
    
    # Test endpoints
    endpoints = [
        ("Status", "status"),
        ("Leagues", "leagues?current=true"),
        ("Today's Fixtures", "fixtures?date=2026-04-04"),
        ("Tomorrow's Fixtures", "fixtures?date=2026-04-05")
    ]
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for name, endpoint in endpoints:
            try:
                url = f"https://v3.football.api-sports.io/{endpoint}"
                print(f"Testing {name}: {url}")
                
                response = await client.get(url, headers=headers)
                print(f"Status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"Response count: {len(data.get('response', []))}")
                    
                    if name == "Status":
                        # Show API status
                        status_data = data.get('response', {})
                        if status_data:
                            requests = status_data.get('requests', {})
                            print(f"API Requests - Current: {requests.get('current', 0)}, Limit: {requests.get('limit_day', 0)}")
                    
                    elif len(data.get('response', [])) > 0:
                        sample = data['response'][0]
                        if name == "Leagues":
                            print(f"Sample league: {sample.get('league', {}).get('name', 'Unknown')}")
                        elif "Fixtures" in name:
                            teams = sample.get('teams', {})
                            home = teams.get('home', {}).get('name', 'Unknown')
                            away = teams.get('away', {}).get('name', 'Unknown')
                            print(f"Sample match: {home} vs {away}")
                else:
                    error_data = response.json() if response.content else {}
                    print(f"Error: {error_data}")
                
                print("-" * 50)
                
            except Exception as e:
                print(f"Exception: {str(e)}")
                print("-" * 50)

if __name__ == "__main__":
    asyncio.run(test_api_football_direct())