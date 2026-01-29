"""
Seed script to populate initial data for BGMI Config Helper
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timedelta

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

async def seed_database():
    # Connect to MongoDB
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    
    print("🌱 Seeding database...")
    
    # Clear existing data (optional - comment out if you want to keep existing data)
    # await db.configs.delete_many({})
    # await db.coupons.delete_many({})
    # await db.billing_packs.delete_many({})
    
    # Seed Billing Packs
    billing_packs = [
        {
            "name": "Weekly Pack",
            "pack_type": "weekly",
            "inr_price": 99,
            "credits": 100,
            "created_at": datetime.utcnow()
        },
        {
            "name": "Monthly Pack",
            "pack_type": "monthly",
            "inr_price": 299,
            "credits": 350,
            "created_at": datetime.utcnow()
        },
        {
            "name": "Season Pack",
            "pack_type": "season",
            "inr_price": 599,
            "credits": 750,
            "created_at": datetime.utcnow()
        }
    ]
    
    existing_packs = await db.billing_packs.count_documents({})
    if existing_packs == 0:
        await db.billing_packs.insert_many(billing_packs)
        print(f"✅ Added {len(billing_packs)} billing packs")
    else:
        print(f"ℹ️  {existing_packs} billing packs already exist")
    
    # Seed Sample Configs
    sample_configs = [
        {
            "name": "BGMI 4.2 Safe & Brutal Config",
            "version": "4.2.0",
            "description": "Tested and safe config for BGMI 4.2. Includes aim assist, recoil reduction, and enemy highlight features. Safe from anti-cheat detection.",
            "price": 50,
            "youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "tutorial_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "download_url": "https://example.com/config1.txt",
            "safety_status": "Tested & Safe",
            "enabled": True,
            "created_at": datetime.utcnow()
        },
        {
            "name": "Pro Player Config V3",
            "version": "3.5.1",
            "description": "Used by top BGMI players. Optimized sensitivity settings, smooth aim, and better visibility. Warning: Use at your own risk.",
            "price": 75,
            "youtube_url": "https://www.youtube.com/watch?v=jNQXAC9IVRw",
            "tutorial_url": "https://www.youtube.com/watch?v=jNQXAC9IVRw",
            "download_url": "https://example.com/config2.txt",
            "safety_status": "Testing",
            "enabled": True,
            "created_at": datetime.utcnow()
        },
        {
            "name": "Ultra HD Graphics Config",
            "version": "2.8.0",
            "description": "Unlock ultra HD graphics and 90 FPS on any device. Optimized for smooth gameplay without lag.",
            "price": 30,
            "youtube_url": "https://www.youtube.com/watch?v=M7lc1UVf-VE",
            "tutorial_url": "https://www.youtube.com/watch?v=M7lc1UVf-VE",
            "download_url": "https://example.com/config3.txt",
            "safety_status": "Tested & Safe",
            "enabled": True,
            "created_at": datetime.utcnow()
        },
        {
            "name": "No Recoil Config 2025",
            "version": "5.0.0",
            "description": "Latest no recoil config for 2025. Works with all weapons including M416, AKM, and Groza. Updated for latest BGMI version.",
            "price": 100,
            "youtube_url": "https://www.youtube.com/watch?v=9bZkp7q19f0",
            "tutorial_url": "https://www.youtube.com/watch?v=9bZkp7q19f0",
            "download_url": "https://example.com/config4.txt",
            "safety_status": "Testing",
            "enabled": True,
            "created_at": datetime.utcnow()
        },
        {
            "name": "ESP Wallhack Config",
            "version": "1.9.0",
            "description": "See enemies through walls and objects. Advanced ESP features. CAUTION: High ban risk, use carefully.",
            "price": 150,
            "youtube_url": "https://www.youtube.com/watch?v=kJQP7kiw5Fk",
            "tutorial_url": "https://www.youtube.com/watch?v=kJQP7kiw5Fk",
            "download_url": "https://example.com/config5.txt",
            "safety_status": "Testing",
            "enabled": True,
            "created_at": datetime.utcnow()
        }
    ]
    
    existing_configs = await db.configs.count_documents({})
    if existing_configs == 0:
        await db.configs.insert_many(sample_configs)
        print(f"✅ Added {len(sample_configs)} sample configs")
    else:
        print(f"ℹ️  {existing_configs} configs already exist")
    
    # Seed Sample Coupons
    sample_coupons = [
        {
            "code": "WELCOME50",
            "reward_credits": 50,
            "expiry": datetime.utcnow() + timedelta(days=30),
            "usage_limit": 100,
            "enabled": True,
            "created_at": datetime.utcnow()
        },
        {
            "code": "BGMI100",
            "reward_credits": 100,
            "expiry": datetime.utcnow() + timedelta(days=7),
            "usage_limit": 50,
            "enabled": True,
            "created_at": datetime.utcnow()
        },
        {
            "code": "FIRST25",
            "reward_credits": 25,
            "expiry": None,
            "usage_limit": None,
            "enabled": True,
            "created_at": datetime.utcnow()
        }
    ]
    
    existing_coupons = await db.coupons.count_documents({})
    if existing_coupons == 0:
        await db.coupons.insert_many(sample_coupons)
        print(f"✅ Added {len(sample_coupons)} sample coupons")
    else:
        print(f"ℹ️  {existing_coupons} coupons already exist")
    
    # Initialize system popup (disabled by default)
    existing_popup = await db.system_popup.count_documents({})
    if existing_popup == 0:
        await db.system_popup.insert_one({
            "enabled": False,
            "message": "IMPORTANT NOTICE\n\nBGMI anti-cheat systems have been updated.\nSome config files are currently under testing.\nPlease wait for official updates before applying any new configs.\nUse files only after they are marked as Tested & Safe.",
            "updated_at": datetime.utcnow()
        })
        print("✅ Initialized system popup")
    else:
        print("ℹ️  System popup already initialized")
    
    print("\n🎉 Database seeding completed!")
    print("\n📝 Summary:")
    print(f"   - Billing Packs: {await db.billing_packs.count_documents({})}")
    print(f"   - Configs: {await db.configs.count_documents({})}")
    print(f"   - Coupons: {await db.coupons.count_documents({})}")
    print(f"   - Users: {await db.users.count_documents({})}")
    
    print("\n🎁 Available Coupons:")
    print("   - WELCOME50 (50 credits)")
    print("   - BGMI100 (100 credits)")
    print("   - FIRST25 (25 credits)")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_database())
