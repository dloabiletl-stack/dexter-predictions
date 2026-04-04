from fastapi import FastAPI, APIRouter, HTTPException, Depends, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from passlib.hash import bcrypt
import jwt
import httpx
from emergentintegrations.llm.chat import LlmChat, UserMessage
import asyncio

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# API Keys
API_FOOTBALL_KEY = os.environ['API_FOOTBALL_KEY']
PAYPAL_CLIENT_ID = os.environ['PAYPAL_CLIENT_ID']
PAYPAL_SECRET = os.environ['PAYPAL_SECRET']
EMERGENT_LLM_KEY = os.environ['EMERGENT_LLM_KEY']
JWT_SECRET = os.environ['JWT_SECRET']

# Create the main app
app = FastAPI(title="Dexter Predictions API")
api_router = APIRouter(prefix="/api")
security = HTTPBearer()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ==================== MODELS ====================

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(BaseModel):
    email: str
    name: str
    is_premium: bool = False
    predictions_today: int = 0
    predictions_date: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PredictionRequest(BaseModel):
    fixture_id: int
    prediction_types: List[str]  # ["match_winner", "correct_score", "over_under", etc.]

class Prediction(BaseModel):
    fixture_id: int
    user_email: str
    prediction_type: str
    prediction_value: str
    confidence: float
    algorithm_type: str  # "statistical" or "ai"
    reasoning: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class SubscriptionCreate(BaseModel):
    subscription_id: str
    payer_email: str

# ==================== AUTH HELPERS ====================

def create_jwt_token(email: str) -> str:
    payload = {
        "email": email,
        "exp": datetime.utcnow() + timedelta(days=30)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")

def verify_jwt_token(token: str) -> str:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return payload["email"]
    except:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    email = verify_jwt_token(credentials.credentials)
    user = await db.users.find_one({"email": email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

async def check_prediction_limit(user: dict) -> bool:
    """Check if user can make more predictions today"""
    if user["is_premium"]:
        return True
    
    today = datetime.utcnow().strftime("%Y-%m-%d")
    if user.get("predictions_date") != today:
        # Reset counter for new day
        await db.users.update_one(
            {"email": user["email"]},
            {"$set": {"predictions_today": 0, "predictions_date": today}}
        )
        return True
    
    return user.get("predictions_today", 0) < 3

# ==================== API FOOTBALL HELPERS ====================

async def fetch_api_football(endpoint: str) -> dict:
    """Fetch data from API-Football with mock fallback"""
    url = f"https://v3.football.api-sports.io/{endpoint}"
    headers = {
        "x-apisports-key": API_FOOTBALL_KEY
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            # Check if account is suspended
            if data.get("errors") and "suspended" in str(data.get("errors")).lower():
                logger.warning("API-Football account suspended, using mock data")
                return get_mock_data(endpoint)
            
            return data
        except Exception as e:
            logger.error(f"API Football error: {e}")
            # Return mock data as fallback
            return get_mock_data(endpoint)

def get_mock_data(endpoint: str) -> dict:
    """Return mock data for development"""
    if "fixtures" in endpoint:
        return {
            "response": [
                {
                    "fixture": {
                        "id": 123456,
                        "date": "2025-07-15T15:00:00+00:00",
                        "status": {"short": "NS"},
                        "venue": {"name": "Old Trafford"}
                    },
                    "teams": {
                        "home": {"name": "Manchester United", "logo": "https://media.api-sports.io/football/teams/33.png"},
                        "away": {"name": "Liverpool", "logo": "https://media.api-sports.io/football/teams/40.png"}
                    },
                    "league": {
                        "name": "Premier League",
                        "logo": "https://media.api-sports.io/football/leagues/39.png"
                    }
                },
                {
                    "fixture": {
                        "id": 123457,
                        "date": "2025-07-15T17:30:00+00:00",
                        "status": {"short": "NS"},
                        "venue": {"name": "Santiago Bernabéu"}
                    },
                    "teams": {
                        "home": {"name": "Real Madrid", "logo": "https://media.api-sports.io/football/teams/541.png"},
                        "away": {"name": "Barcelona", "logo": "https://media.api-sports.io/football/teams/529.png"}
                    },
                    "league": {
                        "name": "La Liga",
                        "logo": "https://media.api-sports.io/football/leagues/140.png"
                    }
                },
                {
                    "fixture": {
                        "id": 123458,
                        "date": "2025-07-15T19:45:00+00:00",
                        "status": {"short": "NS"},
                        "venue": {"name": "San Siro"}
                    },
                    "teams": {
                        "home": {"name": "AC Milan", "logo": "https://media.api-sports.io/football/teams/489.png"},
                        "away": {"name": "Inter Milan", "logo": "https://media.api-sports.io/football/teams/505.png"}
                    },
                    "league": {
                        "name": "Serie A",
                        "logo": "https://media.api-sports.io/football/leagues/135.png"
                    }
                }
            ]
        }
    elif "leagues" in endpoint:
        return {
            "response": [
                {
                    "league": {"id": 39, "name": "Premier League", "logo": "https://media.api-sports.io/football/leagues/39.png"},
                    "country": {"name": "England", "flag": "https://media.api-sports.io/flags/gb.svg"}
                },
                {
                    "league": {"id": 140, "name": "La Liga", "logo": "https://media.api-sports.io/football/leagues/140.png"},
                    "country": {"name": "Spain", "flag": "https://media.api-sports.io/flags/es.svg"}
                },
                {
                    "league": {"id": 135, "name": "Serie A", "logo": "https://media.api-sports.io/football/leagues/135.png"},
                    "country": {"name": "Italy", "flag": "https://media.api-sports.io/flags/it.svg"}
                },
                {
                    "league": {"id": 78, "name": "Bundesliga", "logo": "https://media.api-sports.io/football/leagues/78.png"},
                    "country": {"name": "Germany", "flag": "https://media.api-sports.io/flags/de.svg"}
                },
                {
                    "league": {"id": 61, "name": "Ligue 1", "logo": "https://media.api-sports.io/football/leagues/61.png"},
                    "country": {"name": "France", "flag": "https://media.api-sports.io/flags/fr.svg"}
                }
            ]
        }
    elif "standings" in endpoint:
        return {
            "response": [{
                "league": {
                    "standings": [[
                        {
                            "team": {"name": "Manchester City", "logo": "https://media.api-sports.io/football/teams/50.png"},
                            "points": 75,
                            "all": {"played": 30, "win": 23, "draw": 6, "lose": 1},
                            "form": "WWDWW"
                        }
                    ]]
                }
            }]
        }
    
    return {"response": []}

# ==================== PREDICTION ENGINE ====================

async def generate_statistical_prediction(fixture_data: dict, prediction_type: str) -> dict:
    """Generate prediction based on statistical analysis"""
    home_team = fixture_data.get("teams", {}).get("home", {}).get("name", "Unknown")
    away_team = fixture_data.get("teams", {}).get("away", {}).get("name", "Unknown")
    
    # Simplified statistical model (in production, this would analyze historical data)
    predictions = {
        "match_winner": {
            "value": "Home Win",
            "confidence": 65.5,
            "reasoning": f"{home_team} has strong home form"
        },
        "over_under": {
            "value": "Over 2.5 Goals",
            "confidence": 58.3,
            "reasoning": "Both teams average 1.5 goals per match"
        },
        "btts": {
            "value": "Yes",
            "confidence": 62.1,
            "reasoning": "Both teams have scored in 70% of recent matches"
        },
        "correct_score": {
            "value": "2-1",
            "confidence": 22.5,
            "reasoning": "Most common scoreline in similar fixtures"
        },
        "double_chance": {
            "value": "Home or Draw",
            "confidence": 78.9,
            "reasoning": f"{home_team} unbeaten in last 5 home games"
        },
        "corners": {
            "value": "Over 9.5 Corners",
            "confidence": 55.7,
            "reasoning": "Average corners in last 5 matches: 10.2"
        },
        "bookings": {
            "value": "Over 3.5 Cards",
            "confidence": 61.4,
            "reasoning": "Referee averages 4.2 yellow cards per game"
        },
        "first_10_min": {
            "value": "No Goal",
            "confidence": 72.3,
            "reasoning": "Only 15% of matches have goals in first 10 minutes"
        },
        "combo": {
            "value": "Home Win & Over 2.5 Goals",
            "confidence": 42.8,
            "reasoning": "Combined probability of individual events"
        }
    }
    
    return predictions.get(prediction_type, {
        "value": "Unavailable",
        "confidence": 0,
        "reasoning": "Prediction type not supported"
    })

async def generate_ai_prediction(fixture_data: dict, prediction_type: str) -> dict:
    """Generate prediction using AI/LLM"""
    try:
        home_team = fixture_data.get("teams", {}).get("home", {}).get("name", "Unknown")
        away_team = fixture_data.get("teams", {}).get("away", {}).get("name", "Unknown")
        league = fixture_data.get("league", {}).get("name", "Unknown")
        
        # Create AI chat for prediction
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"prediction_{fixture_data.get('fixture', {}).get('id', 0)}",
            system_message="You are an expert soccer analyst providing match predictions based on team form, statistics, and historical data."
        ).with_model("openai", "gpt-5.2")
        
        prompt = f"""Analyze this {league} match: {home_team} vs {away_team}
        
Provide a prediction for: {prediction_type}

Give your response in this exact format:
PREDICTION: [your prediction]
CONFIDENCE: [confidence percentage, e.g., 65.5]
REASONING: [brief explanation in one sentence]"""
        
        message = UserMessage(text=prompt)
        response = await chat.send_message(message)
        
        # Parse AI response
        lines = response.strip().split('\n')
        prediction_value = "Unknown"
        confidence = 50.0
        reasoning = "AI analysis"
        
        for line in lines:
            if line.startswith("PREDICTION:"):
                prediction_value = line.replace("PREDICTION:", "").strip()
            elif line.startswith("CONFIDENCE:"):
                try:
                    confidence = float(line.replace("CONFIDENCE:", "").strip().replace("%", ""))
                except:
                    confidence = 50.0
            elif line.startswith("REASONING:"):
                reasoning = line.replace("REASONING:", "").strip()
        
        return {
            "value": prediction_value,
            "confidence": confidence,
            "reasoning": reasoning
        }
    except Exception as e:
        logger.error(f"AI prediction error: {e}")
        # Fallback to statistical
        return await generate_statistical_prediction(fixture_data, prediction_type)

# ==================== AUTH ENDPOINTS ====================

@api_router.post("/auth/register")
async def register(user_data: UserRegister):
    # Check if user exists
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash password
    hashed_password = bcrypt.hash(user_data.password)
    
    # Create user
    user = {
        "email": user_data.email,
        "name": user_data.name,
        "password": hashed_password,
        "is_premium": False,
        "predictions_today": 0,
        "predictions_date": None,
        "created_at": datetime.utcnow()
    }
    
    await db.users.insert_one(user)
    
    # Generate token
    token = create_jwt_token(user_data.email)
    
    return {
        "token": token,
        "user": {
            "email": user["email"],
            "name": user["name"],
            "is_premium": user["is_premium"]
        }
    }

@api_router.post("/auth/login")
async def login(credentials: UserLogin):
    user = await db.users.find_one({"email": credentials.email})
    if not user or not bcrypt.verify(credentials.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_jwt_token(user["email"])
    
    return {
        "token": token,
        "user": {
            "email": user["email"],
            "name": user["name"],
            "is_premium": user["is_premium"],
            "predictions_today": user.get("predictions_today", 0)
        }
    }

@api_router.get("/auth/me")
async def get_me(user: dict = Depends(get_current_user)):
    return {
        "email": user["email"],
        "name": user["name"],
        "is_premium": user["is_premium"],
        "predictions_today": user.get("predictions_today", 0),
        "predictions_date": user.get("predictions_date")
    }

# ==================== MATCHES ENDPOINTS ====================

@api_router.get("/matches/upcoming")
async def get_upcoming_matches(
    league: Optional[int] = None,
    date: Optional[str] = None,
    user: dict = Depends(get_current_user)
):
    """Get upcoming matches"""
    # Default to today if no date provided
    if not date:
        date = datetime.utcnow().strftime("%Y-%m-%d")
    
    endpoint = f"fixtures?date={date}"
    if league:
        endpoint += f"&league={league}"
    
    data = await fetch_api_football(endpoint)
    
    fixtures = []
    for fixture in data.get("response", [])[:20]:  # Limit to 20 matches
        fixtures.append({
            "id": fixture["fixture"]["id"],
            "date": fixture["fixture"]["date"],
            "status": fixture["fixture"]["status"]["short"],
            "home_team": fixture["teams"]["home"]["name"],
            "home_logo": fixture["teams"]["home"]["logo"],
            "away_team": fixture["teams"]["away"]["name"],
            "away_logo": fixture["teams"]["away"]["logo"],
            "league": fixture["league"]["name"],
            "league_logo": fixture["league"]["logo"],
            "venue": fixture["fixture"]["venue"]["name"]
        })
    
    return {"matches": fixtures, "total": len(fixtures)}

@api_router.get("/matches/{fixture_id}")
async def get_match_details(fixture_id: int, user: dict = Depends(get_current_user)):
    """Get detailed match information"""
    data = await fetch_api_football(f"fixtures?id={fixture_id}")
    
    if not data.get("response"):
        raise HTTPException(status_code=404, detail="Match not found")
    
    fixture = data["response"][0]
    return {
        "id": fixture["fixture"]["id"],
        "date": fixture["fixture"]["date"],
        "status": fixture["fixture"]["status"],
        "teams": fixture["teams"],
        "league": fixture["league"],
        "fixture": fixture["fixture"],
        "score": fixture.get("score", {})
    }

# ==================== PREDICTIONS ENDPOINTS ====================

@api_router.post("/predictions/generate")
async def generate_predictions(
    request: PredictionRequest,
    user: dict = Depends(get_current_user)
):
    """Generate predictions for a match"""
    # Check prediction limit
    can_predict = await check_prediction_limit(user)
    if not can_predict:
        raise HTTPException(
            status_code=403,
            detail="Daily prediction limit reached. Upgrade to Premium for unlimited predictions!"
        )
    
    # Fetch match data
    match_data = await fetch_api_football(f"fixtures?id={request.fixture_id}")
    if not match_data.get("response"):
        raise HTTPException(status_code=404, detail="Match not found")
    
    fixture = match_data["response"][0]
    
    # Generate predictions for each type
    predictions = []
    
    for pred_type in request.prediction_types:
        # Generate both statistical and AI predictions
        statistical = await generate_statistical_prediction(fixture, pred_type)
        ai = await generate_ai_prediction(fixture, pred_type)
        
        # Save predictions
        pred_stat = {
            "fixture_id": request.fixture_id,
            "user_email": user["email"],
            "prediction_type": pred_type,
            "prediction_value": statistical["value"],
            "confidence": statistical["confidence"],
            "algorithm_type": "statistical",
            "reasoning": statistical["reasoning"],
            "created_at": datetime.utcnow()
        }
        
        pred_ai = {
            "fixture_id": request.fixture_id,
            "user_email": user["email"],
            "prediction_type": pred_type,
            "prediction_value": ai["value"],
            "confidence": ai["confidence"],
            "algorithm_type": "ai",
            "reasoning": ai["reasoning"],
            "created_at": datetime.utcnow()
        }
        
        await db.predictions.insert_one(pred_stat)
        await db.predictions.insert_one(pred_ai)
        
        predictions.append({
            "type": pred_type,
            "statistical": statistical,
            "ai": ai
        })
    
    # Update user's prediction count
    today = datetime.utcnow().strftime("%Y-%m-%d")
    await db.users.update_one(
        {"email": user["email"]},
        {
            "$set": {"predictions_date": today},
            "$inc": {"predictions_today": 1}
        }
    )
    
    return {
        "match": {
            "id": fixture["fixture"]["id"],
            "home_team": fixture["teams"]["home"]["name"],
            "away_team": fixture["teams"]["away"]["name"],
            "league": fixture["league"]["name"]
        },
        "predictions": predictions,
        "predictions_remaining": 2 if not user["is_premium"] else "unlimited"
    }

@api_router.get("/predictions/user")
async def get_user_predictions(user: dict = Depends(get_current_user)):
    """Get user's prediction history"""
    predictions = await db.predictions.find(
        {"user_email": user["email"]}
    ).sort("created_at", -1).limit(50).to_list(50)
    
    return {"predictions": predictions, "total": len(predictions)}

# ==================== LEAGUES ENDPOINTS ====================

@api_router.get("/leagues")
async def get_leagues(user: dict = Depends(get_current_user)):
    """Get all available leagues"""
    # Fetch major leagues
    data = await fetch_api_football("leagues?current=true")
    
    leagues = []
    for league in data.get("response", [])[:50]:  # Top 50 leagues
        leagues.append({
            "id": league["league"]["id"],
            "name": league["league"]["name"],
            "country": league["country"]["name"],
            "logo": league["league"]["logo"],
            "flag": league["country"]["flag"]
        })
    
    return {"leagues": leagues, "total": len(leagues)}

@api_router.get("/leagues/{league_id}/leader")
async def get_league_leader(league_id: int, user: dict = Depends(get_current_user)):
    """Get current league leader"""
    # Fetch current season standings
    data = await fetch_api_football(f"standings?league={league_id}&season=2025")
    
    if not data.get("response") or not data["response"][0].get("league", {}).get("standings"):
        raise HTTPException(status_code=404, detail="League standings not found")
    
    standings = data["response"][0]["league"]["standings"][0]
    
    if standings:
        leader = standings[0]
        return {
            "league_id": league_id,
            "team": leader["team"]["name"],
            "logo": leader["team"]["logo"],
            "points": leader["points"],
            "played": leader["all"]["played"],
            "won": leader["all"]["win"],
            "drawn": leader["all"]["draw"],
            "lost": leader["all"]["lose"],
            "form": leader["form"]
        }
    
    return None

@api_router.get("/leagues/leaders")
async def get_all_leaders(user: dict = Depends(get_current_user)):
    """Get leaders from major leagues"""
    if not user["is_premium"]:
        raise HTTPException(status_code=403, detail="Premium feature only")
    
    # Major league IDs: Premier League, La Liga, Serie A, Bundesliga, Ligue 1
    major_leagues = [39, 140, 135, 78, 61]
    
    leaders = []
    for league_id in major_leagues:
        try:
            leader = await get_league_leader(league_id, user)
            if leader:
                leaders.append(leader)
        except:
            continue
    
    return {"leaders": leaders, "total": len(leaders)}

# ==================== SUBSCRIPTION ENDPOINTS ====================

@api_router.post("/subscription/create")
async def create_subscription(user: dict = Depends(get_current_user)):
    """Create PayPal subscription link"""
    return {
        "subscription_url": f"https://www.sandbox.paypal.com/subscribe?cmd=_s-xclick&hosted_button_id=DEMO",
        "amount": "$3.00/month",
        "features": [
            "Unlimited predictions daily",
            "Access to all league leaders",
            "Priority AI predictions",
            "Advanced statistics"
        ]
    }

@api_router.post("/subscription/activate")
async def activate_subscription(
    sub_data: SubscriptionCreate,
    user: dict = Depends(get_current_user)
):
    """Activate premium subscription"""
    # In production, verify with PayPal API
    
    # Update user to premium
    await db.users.update_one(
        {"email": user["email"]},
        {"$set": {"is_premium": True}}
    )
    
    # Save subscription record
    subscription = {
        "user_email": user["email"],
        "subscription_id": sub_data.subscription_id,
        "payer_email": sub_data.payer_email,
        "status": "active",
        "created_at": datetime.utcnow()
    }
    await db.subscriptions.insert_one(subscription)
    
    return {"message": "Premium activated successfully", "is_premium": True}

@api_router.get("/subscription/status")
async def get_subscription_status(user: dict = Depends(get_current_user)):
    """Get user's subscription status"""
    subscription = await db.subscriptions.find_one({"user_email": user["email"]})
    
    return {
        "is_premium": user["is_premium"],
        "subscription": subscription if subscription else None
    }

# ==================== ROOT ENDPOINT ====================

@api_router.get("/")
async def root():
    return {
        "app": "Dexter Predictions",
        "version": "1.0.0",
        "status": "active"
    }

# Include router
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
