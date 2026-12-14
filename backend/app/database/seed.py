import asyncio
from datetime import datetime, timezone

from app.ai.embeddings.embedder import embed_text
from app.ai.rag.ingest import ingest_default_policies, ingest_product_knowledge
from app.ai.vector_store.mongo_vector_store import product_to_text
from app.core.security import hash_password
from app.database.indexes import ensure_indexes
from app.database.mongodb import close_mongo_connection, connect_to_mongo, get_database
from app.repositories.knowledge_repository import KnowledgeRepository

PRODUCTS = [
    {
        "title": "TrailRun Waterproof Shoe",
        "description": "Grippy trail-running shoe engineered for wet rocks, muddy paths, and rainy hikes with breathable waterproof membrane.",
        "brand": "Stride",
        "category": "Shoes",
        "price": 2799,
        "stock": 14,
        "image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=600&q=80",
        "tags": ["waterproof", "trail", "running", "grippy", "outdoor"],
        "specs": {"Weight": "295g", "Waterproofing": "HydroShield IPX6", "Sole": "Vibram-style lug rubber"},
        "rating": 4.7,
        "review_count": 2,
    },
    {
        "title": "CityWalk Sneaker",
        "description": "Light everyday sneaker with cushioned EVA midsole and breathable knit upper for all-day urban comfort.",
        "brand": "Stride",
        "category": "Shoes",
        "price": 1999,
        "stock": 30,
        "image_url": "https://images.unsplash.com/photo-1525966222134-fcfa99b8ae77?auto=format&fit=crop&w=600&q=80",
        "tags": ["lightweight", "casual", "sneaker", "breathable"],
        "specs": {"Weight": "240g", "Upper": "Engineered Knit", "Cushioning": "Dual-density EVA"},
        "rating": 4.4,
        "review_count": 1,
    },
    {
        "title": "BassBeat Wireless Earbuds",
        "description": "True wireless earbuds with deep bass drivers, active noise isolation, USB-C fast charging case, and 30h total playback.",
        "brand": "Sonic",
        "category": "Electronics",
        "price": 1499,
        "stock": 25,
        "image_url": "https://images.unsplash.com/photo-1590658268037-6bf12165a8df?auto=format&fit=crop&w=600&q=80",
        "tags": ["wireless", "earbuds", "bluetooth", "audio", "waterproof"],
        "specs": {"Battery": "30h with case", "Bluetooth": "5.3", "Water Resistance": "IPX5"},
        "rating": 4.6,
        "review_count": 1,
    },
    {
        "title": "FitTrack Smart Band",
        "description": "AMOLED fitness tracker that monitors heart rate, SpO2, steps, workouts, and sleep stages with 14-day battery life.",
        "brand": "Pulse",
        "category": "Electronics",
        "price": 2299,
        "stock": 18,
        "image_url": "https://images.unsplash.com/photo-1575311373937-040b8e1fd5b6?auto=format&fit=crop&w=600&q=80",
        "tags": ["smart", "fitness", "sleep", "waterproof", "wearable"],
        "specs": {"Display": "1.47\" AMOLED", "Battery": "14 days", "Water Resistance": "5ATM"},
        "rating": 4.5,
        "review_count": 1,
    },
    {
        "title": "Cotton Crew T-Shirt",
        "description": "Soft 100% combed organic cotton crew-neck t-shirt with pre-shrunk tailored everyday fit.",
        "brand": "Loom",
        "category": "Clothing",
        "price": 499,
        "stock": 60,
        "image_url": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=600&q=80",
        "tags": ["cotton", "casual", "breathable", "soft"],
        "specs": {"Fabric": "100% Combed Cotton (180 GSM)", "Fit": "Regular", "Care": "Machine Wash"},
        "rating": 4.3,
        "review_count": 1,
    },
    {
        "title": "Rain Shield Jacket",
        "description": "Packable seam-sealed waterproof shell jacket with adjustable hood and zippered vents for monsoon commutes.",
        "brand": "Loom",
        "category": "Clothing",
        "price": 1799,
        "stock": 12,
        "image_url": "https://images.unsplash.com/photo-1551028719-00167b16eac5?auto=format&fit=crop&w=600&q=80",
        "tags": ["waterproof", "packable", "jacket", "windproof", "outdoor"],
        "specs": {"Water Column": "10,000mm", "Weight": "310g", "Packable": "Yes (internal pouch)"},
        "rating": 4.8,
        "review_count": 1,
    },
    {
        "title": "AeroSound ANC Headphones",
        "description": "Over-ear wireless headphones with hybrid active noise cancellation, plush memory foam earcups, and multipoint Bluetooth.",
        "brand": "Sonic",
        "category": "Electronics",
        "price": 3999,
        "stock": 10,
        "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=600&q=80",
        "tags": ["wireless", "headphones", "anc", "audio"],
        "specs": {"Battery": "45h ANC off / 32h ANC on", "Driver": "40mm Dynamic", "Charging": "USB-C Fast Charge"},
        "rating": 4.7,
        "review_count": 0,
    },
    {
        "title": "SprintPro Road Runner",
        "description": "Responsive carbon-plate inspired road running shoe built for tempo runs and half-marathons.",
        "brand": "Aero",
        "category": "Shoes",
        "price": 3499,
        "stock": 16,
        "image_url": "https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa?auto=format&fit=crop&w=600&q=80",
        "tags": ["running", "lightweight", "road", "marathon"],
        "specs": {"Weight": "225g", "Drop": "8mm", "Midsole": "Nitrogen-infused foam"},
        "rating": 4.6,
        "review_count": 0,
    },
]


async def seed() -> None:
    await connect_to_mongo()
    try:
        db = get_database()
        await ensure_indexes(db)

        products_col = db["products"]
        kb_repo = KnowledgeRepository(db)

        for row in PRODUCTS:
            doc = dict(row)
            doc["embedding"] = embed_text(product_to_text(doc))
            await products_col.update_one({"title": doc["title"]}, {"$set": doc}, upsert=True)
            saved = await products_col.find_one({"title": doc["title"]})
            if saved:
                await ingest_product_knowledge(kb_repo, saved)

        await ingest_default_policies(kb_repo)

        users_col = db["users"]
        now = datetime.now(timezone.utc)
        demo_users = [
            {
                "name": "Admin User",
                "email": "admin@shoppingcopilot.local",
                "password_hash": hash_password("Admin@123"),
                "role": "admin",
                "is_active": True,
                "wishlist": [],
                "preferences": {},
                "created_at": now,
                "updated_at": now,
            },
            {
                "name": "Demo Shopper",
                "email": "shopper@shoppingcopilot.local",
                "password_hash": hash_password("Shopper@123"),
                "role": "customer",
                "is_active": True,
                "wishlist": [],
                "preferences": {},
                "created_at": now,
                "updated_at": now,
            },
        ]
        for user in demo_users:
            await users_col.update_one(
                {"email": user["email"]},
                {"$setOnInsert": user},
                upsert=True,
            )

        print(f"Seeded {len(PRODUCTS)} products, default store policies, and demo accounts.")
    finally:
        await close_mongo_connection()


if __name__ == "__main__":
    asyncio.run(seed())
