from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
import os
import logging
from pathlib import Path
from bson import ObjectId

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Security configuration
SECRET_KEY = os.environ.get('SECRET_KEY', 'bgmi-secret-key-change-in-production-2025')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Admin emails
ADMIN_EMAILS = ["thinkytmr@gmail.com", "spoilerfactz@gmail.com"]

app = FastAPI()
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ==================== Helper Functions ====================

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    
    user = await db.users.find_one({"email": email})
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

async def get_admin_user(user: dict = Depends(get_current_user)):
    if user['email'] not in ADMIN_EMAILS:
        raise HTTPException(status_code=403, detail="Admin access required")
    return user

# ==================== Models ====================

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class ForgotPassword(BaseModel):
    email: EmailStr

class ResetPassword(BaseModel):
    email: EmailStr
    reset_code: str
    new_password: str

class CouponRedeem(BaseModel):
    code: str

class ConfigCreate(BaseModel):
    name: str
    version: str
    description: str
    price: int
    youtube_url: str
    tutorial_url: str
    download_url: str
    safety_status: str = "Testing"  # Testing or Tested & Safe

class ConfigUpdate(BaseModel):
    name: Optional[str] = None
    version: Optional[str] = None
    description: Optional[str] = None
    price: Optional[int] = None
    youtube_url: Optional[str] = None
    tutorial_url: Optional[str] = None
    download_url: Optional[str] = None
    safety_status: Optional[str] = None
    enabled: Optional[bool] = None

class CouponCreate(BaseModel):
    code: str
    reward_credits: int
    expiry: Optional[datetime] = None
    usage_limit: Optional[int] = None

class CouponUpdate(BaseModel):
    reward_credits: Optional[int] = None
    expiry: Optional[datetime] = None
    usage_limit: Optional[int] = None
    enabled: Optional[bool] = None

class BillingPackCreate(BaseModel):
    name: str
    pack_type: str  # weekly, monthly, season
    inr_price: int
    credits: int

class BillingPackUpdate(BaseModel):
    name: Optional[str] = None
    inr_price: Optional[int] = None
    credits: Optional[int] = None

class NotificationCreate(BaseModel):
    title: str
    message: str

class SystemPopupUpdate(BaseModel):
    enabled: bool
    message: Optional[str] = None

class WalletAdjustment(BaseModel):
    user_email: EmailStr
    amount: int
    description: str

class PurchaseRequest(BaseModel):
    pack_id: str

class ConfigPurchase(BaseModel):
    config_id: str

# ==================== Authentication Routes ====================

@api_router.post("/auth/register")
async def register(user_data: UserRegister):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    user = {
        "email": user_data.email,
        "password_hash": get_password_hash(user_data.password),
        "role": "admin" if user_data.email in ADMIN_EMAILS else "user",
        "wallet_balance": 0,
        "created_at": datetime.utcnow()
    }
    
    result = await db.users.insert_one(user)
    
    # Create access token
    access_token = create_access_token(data={"sub": user_data.email})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "email": user_data.email,
        "role": user["role"],
        "wallet_balance": 0
    }

@api_router.post("/auth/login")
async def login(user_data: UserLogin):
    user = await db.users.find_one({"email": user_data.email})
    if not user or not verify_password(user_data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    access_token = create_access_token(data={"sub": user_data.email})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "email": user["email"],
        "role": user["role"],
        "wallet_balance": user.get("wallet_balance", 0)
    }

@api_router.post("/auth/forgot-password")
async def forgot_password(data: ForgotPassword):
    user = await db.users.find_one({"email": data.email})
    if not user:
        # Don't reveal if email exists
        return {"message": "If email exists, reset code has been sent"}
    
    # Generate reset code
    reset_code = str(ObjectId())[:6].upper()
    
    await db.password_resets.insert_one({
        "email": data.email,
        "reset_code": reset_code,
        "created_at": datetime.utcnow(),
        "used": False
    })
    
    # In production, send email. For now, return code for testing
    logger.info(f"Password reset code for {data.email}: {reset_code}")
    
    return {"message": "Reset code sent", "reset_code": reset_code}

@api_router.post("/auth/reset-password")
async def reset_password(data: ResetPassword):
    reset_record = await db.password_resets.find_one({
        "email": data.email,
        "reset_code": data.reset_code,
        "used": False
    })
    
    if not reset_record:
        raise HTTPException(status_code=400, detail="Invalid reset code")
    
    # Check if code is expired (15 minutes)
    if datetime.utcnow() - reset_record["created_at"] > timedelta(minutes=15):
        raise HTTPException(status_code=400, detail="Reset code expired")
    
    # Update password
    await db.users.update_one(
        {"email": data.email},
        {"$set": {"password_hash": get_password_hash(data.new_password)}}
    )
    
    # Mark code as used
    await db.password_resets.update_one(
        {"_id": reset_record["_id"]},
        {"$set": {"used": True}}
    )
    
    return {"message": "Password reset successful"}

@api_router.get("/auth/me")
async def get_me(user: dict = Depends(get_current_user)):
    return {
        "email": user["email"],
        "role": user["role"],
        "wallet_balance": user.get("wallet_balance", 0)
    }

# ==================== System Popup Routes ====================

@api_router.get("/system-popup")
async def get_system_popup():
    popup = await db.system_popup.find_one({})
    if not popup:
        # Create default popup
        popup = {
            "enabled": False,
            "message": "IMPORTANT NOTICE\n\nBGMI anti-cheat systems have been updated.\nSome config files are currently under testing.\nPlease wait for official updates before applying any new configs.\nUse files only after they are marked as Tested & Safe.",
            "updated_at": datetime.utcnow()
        }
        await db.system_popup.insert_one(popup)
    
    return {
        "enabled": popup.get("enabled", False),
        "message": popup.get("message", "")
    }

@api_router.put("/admin/system-popup")
async def update_system_popup(data: SystemPopupUpdate, admin: dict = Depends(get_admin_user)):
    update_data = {"enabled": data.enabled, "updated_at": datetime.utcnow()}
    if data.message is not None:
        update_data["message"] = data.message
    
    await db.system_popup.update_one(
        {},
        {"$set": update_data},
        upsert=True
    )
    
    return {"message": "System popup updated"}

# ==================== Config Routes ====================

@api_router.get("/configs")
async def get_configs(user: dict = Depends(get_current_user)):
    configs = await db.configs.find({"enabled": True}).to_list(100)
    
    # Check which configs user has purchased
    user_purchases = await db.purchases.find({"user_id": str(user["_id"])}).to_list(1000)
    purchased_ids = [p["config_id"] for p in user_purchases]
    
    result = []
    for config in configs:
        config["_id"] = str(config["_id"])
        config["purchased"] = config["_id"] in purchased_ids
        result.append(config)
    
    return result

@api_router.get("/configs/{config_id}")
async def get_config(config_id: str, user: dict = Depends(get_current_user)):
    config = await db.configs.find_one({"_id": ObjectId(config_id)})
    if not config:
        raise HTTPException(status_code=404, detail="Config not found")
    
    # Check if user purchased
    purchase = await db.purchases.find_one({
        "user_id": str(user["_id"]),
        "config_id": config_id
    })
    
    config["_id"] = str(config["_id"])
    config["purchased"] = purchase is not None
    
    return config

@api_router.post("/configs/purchase")
async def purchase_config(data: ConfigPurchase, user: dict = Depends(get_current_user)):
    config = await db.configs.find_one({"_id": ObjectId(data.config_id)})
    if not config:
        raise HTTPException(status_code=404, detail="Config not found")
    
    # Check if already purchased
    existing_purchase = await db.purchases.find_one({
        "user_id": str(user["_id"]),
        "config_id": data.config_id
    })
    if existing_purchase:
        raise HTTPException(status_code=400, detail="Already purchased")
    
    # Check wallet balance
    if user.get("wallet_balance", 0) < config["price"]:
        raise HTTPException(status_code=400, detail="Insufficient credits")
    
    # Deduct credits
    new_balance = user["wallet_balance"] - config["price"]
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"wallet_balance": new_balance}}
    )
    
    # Record transaction
    await db.transactions.insert_one({
        "user_id": str(user["_id"]),
        "type": "config_purchase",
        "amount": -config["price"],
        "description": f"Purchased: {config['name']}",
        "timestamp": datetime.utcnow()
    })
    
    # Record purchase
    await db.purchases.insert_one({
        "user_id": str(user["_id"]),
        "config_id": data.config_id,
        "timestamp": datetime.utcnow()
    })
    
    return {"message": "Config purchased successfully", "new_balance": new_balance}

# ==================== Wallet Routes ====================

@api_router.get("/wallet/balance")
async def get_wallet_balance(user: dict = Depends(get_current_user)):
    return {"balance": user.get("wallet_balance", 0)}

@api_router.get("/wallet/transactions")
async def get_transactions(user: dict = Depends(get_current_user)):
    transactions = await db.transactions.find(
        {"user_id": str(user["_id"])}
    ).sort("timestamp", -1).to_list(100)
    
    for t in transactions:
        t["_id"] = str(t["_id"])
    
    return transactions

# ==================== Coupon Routes ====================

@api_router.post("/coupons/redeem")
async def redeem_coupon(data: CouponRedeem, user: dict = Depends(get_current_user)):
    coupon = await db.coupons.find_one({"code": data.code.upper(), "enabled": True})
    if not coupon:
        raise HTTPException(status_code=404, detail="Invalid coupon code")
    
    # Check expiry
    if coupon.get("expiry") and coupon["expiry"] < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Coupon expired")
    
    # Check usage limit
    if coupon.get("usage_limit"):
        used_count = await db.coupon_usage.count_documents({"coupon_id": str(coupon["_id"])})
        if used_count >= coupon["usage_limit"]:
            raise HTTPException(status_code=400, detail="Coupon usage limit reached")
    
    # Check if user already used
    existing_usage = await db.coupon_usage.find_one({
        "coupon_id": str(coupon["_id"]),
        "user_id": str(user["_id"])
    })
    if existing_usage:
        raise HTTPException(status_code=400, detail="Coupon already used")
    
    # Add credits
    new_balance = user.get("wallet_balance", 0) + coupon["reward_credits"]
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"wallet_balance": new_balance}}
    )
    
    # Record transaction
    await db.transactions.insert_one({
        "user_id": str(user["_id"]),
        "type": "coupon_reward",
        "amount": coupon["reward_credits"],
        "description": f"Coupon: {coupon['code']}",
        "timestamp": datetime.utcnow()
    })
    
    # Record usage
    await db.coupon_usage.insert_one({
        "coupon_id": str(coupon["_id"]),
        "user_id": str(user["_id"]),
        "timestamp": datetime.utcnow()
    })
    
    return {"message": "Coupon redeemed successfully", "credits_added": coupon["reward_credits"], "new_balance": new_balance}

# ==================== Billing Pack Routes ====================

@api_router.get("/billing-packs")
async def get_billing_packs():
    packs = await db.billing_packs.find({}).to_list(10)
    for pack in packs:
        pack["_id"] = str(pack["_id"])
    return packs

@api_router.post("/billing/purchase")
async def purchase_billing_pack(data: PurchaseRequest, user: dict = Depends(get_current_user)):
    pack = await db.billing_packs.find_one({"_id": ObjectId(data.pack_id)})
    if not pack:
        raise HTTPException(status_code=404, detail="Pack not found")
    
    # In production, this would verify Google Play purchase
    # For now, simulate successful purchase
    
    # Add credits
    new_balance = user.get("wallet_balance", 0) + pack["credits"]
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"wallet_balance": new_balance}}
    )
    
    # Record transaction
    await db.transactions.insert_one({
        "user_id": str(user["_id"]),
        "type": "pack_purchase",
        "amount": pack["credits"],
        "description": f"Purchased: {pack['name']} (₹{pack['inr_price']})",
        "timestamp": datetime.utcnow()
    })
    
    return {"message": "Pack purchased successfully", "credits_added": pack["credits"], "new_balance": new_balance}

# ==================== Notification Routes ====================

@api_router.get("/notifications")
async def get_notifications(user: dict = Depends(get_current_user)):
    notifications = await db.notifications.find({}).sort("timestamp", -1).limit(50).to_list(50)
    for notif in notifications:
        notif["_id"] = str(notif["_id"])
    return notifications

# ==================== Admin Routes ====================

@api_router.post("/admin/configs")
async def create_config(data: ConfigCreate, admin: dict = Depends(get_admin_user)):
    config = data.dict()
    config["enabled"] = True
    config["created_at"] = datetime.utcnow()
    
    result = await db.configs.insert_one(config)
    config["_id"] = str(result.inserted_id)
    
    return config

@api_router.put("/admin/configs/{config_id}")
async def update_config(config_id: str, data: ConfigUpdate, admin: dict = Depends(get_admin_user)):
    update_data = {k: v for k, v in data.dict().items() if v is not None}
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    result = await db.configs.update_one(
        {"_id": ObjectId(config_id)},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Config not found")
    
    return {"message": "Config updated successfully"}

@api_router.delete("/admin/configs/{config_id}")
async def delete_config(config_id: str, admin: dict = Depends(get_admin_user)):
    result = await db.configs.delete_one({"_id": ObjectId(config_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Config not found")
    return {"message": "Config deleted successfully"}

@api_router.post("/admin/coupons")
async def create_coupon(data: CouponCreate, admin: dict = Depends(get_admin_user)):
    coupon = data.dict()
    coupon["code"] = coupon["code"].upper()
    coupon["enabled"] = True
    coupon["created_at"] = datetime.utcnow()
    
    # Check if code exists
    existing = await db.coupons.find_one({"code": coupon["code"]})
    if existing:
        raise HTTPException(status_code=400, detail="Coupon code already exists")
    
    result = await db.coupons.insert_one(coupon)
    coupon["_id"] = str(result.inserted_id)
    
    return coupon

@api_router.get("/admin/coupons")
async def get_all_coupons(admin: dict = Depends(get_admin_user)):
    coupons = await db.coupons.find({}).to_list(100)
    for coupon in coupons:
        coupon["_id"] = str(coupon["_id"])
        # Get usage count
        usage_count = await db.coupon_usage.count_documents({"coupon_id": coupon["_id"]})
        coupon["used_count"] = usage_count
    return coupons

@api_router.put("/admin/coupons/{coupon_id}")
async def update_coupon(coupon_id: str, data: CouponUpdate, admin: dict = Depends(get_admin_user)):
    update_data = {k: v for k, v in data.dict().items() if v is not None}
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    result = await db.coupons.update_one(
        {"_id": ObjectId(coupon_id)},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Coupon not found")
    
    return {"message": "Coupon updated successfully"}

@api_router.delete("/admin/coupons/{coupon_id}")
async def delete_coupon(coupon_id: str, admin: dict = Depends(get_admin_user)):
    result = await db.coupons.delete_one({"_id": ObjectId(coupon_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Coupon not found")
    return {"message": "Coupon deleted successfully"}

@api_router.post("/admin/billing-packs")
async def create_billing_pack(data: BillingPackCreate, admin: dict = Depends(get_admin_user)):
    pack = data.dict()
    pack["created_at"] = datetime.utcnow()
    
    result = await db.billing_packs.insert_one(pack)
    pack["_id"] = str(result.inserted_id)
    
    return pack

@api_router.put("/admin/billing-packs/{pack_id}")
async def update_billing_pack(pack_id: str, data: BillingPackUpdate, admin: dict = Depends(get_admin_user)):
    update_data = {k: v for k, v in data.dict().items() if v is not None}
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    result = await db.billing_packs.update_one(
        {"_id": ObjectId(pack_id)},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Pack not found")
    
    return {"message": "Pack updated successfully"}

@api_router.post("/admin/notifications/send")
async def send_notification(data: NotificationCreate, admin: dict = Depends(get_admin_user)):
    notification = data.dict()
    notification["timestamp"] = datetime.utcnow()
    
    await db.notifications.insert_one(notification)
    
    # In production, send push notification to all users via Expo
    logger.info(f"Notification sent: {data.title}")
    
    return {"message": "Notification sent to all users"}

@api_router.get("/admin/users")
async def get_all_users(admin: dict = Depends(get_admin_user)):
    users = await db.users.find({}).to_list(1000)
    result = []
    for user in users:
        result.append({
            "_id": str(user["_id"]),
            "email": user["email"],
            "role": user["role"],
            "wallet_balance": user.get("wallet_balance", 0),
            "created_at": user.get("created_at")
        })
    return result

@api_router.post("/admin/wallet/adjust")
async def adjust_wallet(data: WalletAdjustment, admin: dict = Depends(get_admin_user)):
    user = await db.users.find_one({"email": data.user_email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    new_balance = user.get("wallet_balance", 0) + data.amount
    if new_balance < 0:
        raise HTTPException(status_code=400, detail="Cannot set negative balance")
    
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"wallet_balance": new_balance}}
    )
    
    # Record transaction
    await db.transactions.insert_one({
        "user_id": str(user["_id"]),
        "type": "admin_adjustment",
        "amount": data.amount,
        "description": data.description,
        "timestamp": datetime.utcnow()
    })
    
    return {"message": "Wallet adjusted successfully", "new_balance": new_balance}

@api_router.get("/admin/configs")
async def get_all_configs(admin: dict = Depends(get_admin_user)):
    configs = await db.configs.find({}).to_list(100)
    for config in configs:
        config["_id"] = str(config["_id"])
    return configs

# Include router
app.include_router(api_router)

# Add CORS middleware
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
