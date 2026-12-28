"""Seed demo data: python seed.py (runs on every API start, so it must be safe to repeat)."""
import re

from app.database import SessionLocal
from app.models import Category, Product, Role, User
from app.security import hash_password

# (name, category, price in VND, stock)
BASE = [
    ("UltraBook 14", "Laptop", 32490000, 10), ("ProBook 16", "Laptop", 47990000, 5),
    ("Pixelphone 9", "Phone", 19990000, 20), ("Galaxy Lite", "Phone", 12490000, 15),
    ("Wireless Mouse", "Accessory", 390000, 100), ("Mechanical Keyboard", "Accessory", 1590000, 40),
    ("USB-C Hub", "Accessory", 690000, 60), ("Noise-cancel Headphones", "Accessory", 5990000, 25),
]
EXTRA = [
    ("AirBook 13", "Laptop", 24990000, 12), ("GameBook 15 RTX", "Laptop", 38990000, 8),
    ("StudyBook 14", "Laptop", 13490000, 25), ("FlexBook 2-in-1", "Laptop", 27490000, 9),
    ("WorkStation 17", "Laptop", 62990000, 3), ("MiniBook 11", "Laptop", 8990000, 18),
    ("Pixelphone 9 Pro", "Phone", 26990000, 14), ("Galaxy Fold X", "Phone", 41990000, 6),
    ("Nova S5", "Phone", 7990000, 30), ("Nova S5 Plus", "Phone", 9990000, 22),
    ("Budget One", "Phone", 3290000, 50), ("GamePhone Z", "Phone", 17490000, 10),
    ("TabOne 11", "Tablet", 11990000, 16), ("TabOne 13 Pro", "Tablet", 23990000, 7),
    ("TabLite 8", "Tablet", 4490000, 28), ("KidsTab 7", "Tablet", 2690000, 35),
    ("DrawPad 12", "Tablet", 15990000, 11), ("ReadPad E-ink", "Tablet", 3990000, 20),
    ("FitWatch 3", "Smartwatch", 1990000, 45), ("FitWatch 3 Pro", "Smartwatch", 3490000, 30),
    ("ClassicWatch S", "Smartwatch", 6490000, 18), ("SportWatch GPS", "Smartwatch", 8490000, 12),
    ("KidsWatch 4G", "Smartwatch", 1490000, 26), ("SlimBand 2", "Smartwatch", 790000, 70),
    ("ViewMax 24 FHD", "Monitor", 2890000, 24), ("ViewMax 27 QHD", "Monitor", 5490000, 17),
    ("ViewMax 32 4K", "Monitor", 9490000, 9), ("GameView 27 165Hz", "Monitor", 6990000, 13),
    ("UltraWide 34", "Monitor", 12990000, 6), ("Portable Display 15", "Monitor", 3690000, 15),
    ("True Wireless Earbuds", "Audio", 1290000, 60), ("Earbuds Pro ANC", "Audio", 3190000, 32),
    ("Bluetooth Speaker Mini", "Audio", 590000, 55), ("Party Speaker XL", "Audio", 4990000, 10),
    ("Soundbar 2.1", "Audio", 3790000, 14), ("Studio Microphone", "Audio", 2190000, 21),
    ("Fast Charger 65W", "Accessory", 490000, 90), ("Power Bank 20000mAh", "Accessory", 890000, 75),
    ("Laptop Stand", "Accessory", 350000, 65), ("Webcam Full HD", "Accessory", 990000, 38),
    ("Portable SSD 1TB", "Accessory", 2490000, 33), ("Laptop Backpack", "Accessory", 750000, 48),
]


def image_for(name):
    """Photos live in frontend/public/images/products (see CREDITS.txt there)."""
    return f"/images/products/{re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')}.webp"


def add_products(db, rows):
    cats = {c.name: c for c in db.query(Category)}
    for name, cat, price, stock in rows:
        if cat not in cats:
            cats[cat] = Category(name=cat)
            db.add(cats[cat])
        db.add(Product(name=name, description=f"{name} - high quality {cat.lower()}.", price=price, stock=stock,
                       category=cats[cat], image_url=image_for(name)))
    db.flush()  # the session has autoflush off: make new rows visible to the next query


def main():
    # schema: run `alembic upgrade head` first
    with SessionLocal() as db:
        seeded = False
        if not db.query(User).first():
            db.add_all([
                User(email="admin@shoplite.dev", full_name="Admin", hashed_password=hash_password("admin123"),
                     role=Role.admin),
                User(email="user@shoplite.dev", full_name="Demo User", hashed_password=hash_password("user123")),
            ])
            add_products(db, BASE)
            seeded = True
            print("Seeded. admin@shoplite.dev / admin123 , user@shoplite.dev / user123")
        # Only when none of them exist, so products an admin deletes don't come back on the next start.
        if not db.query(Product).filter(Product.name.in_([r[0] for r in EXTRA])).first():
            add_products(db, EXTRA)
            seeded = True
            print(f"Added {len(EXTRA)} extra products.")
        # Older databases were seeded with random picsum.photos landscapes: switch those to real photos.
        names = [r[0] for r in BASE + EXTRA]
        for p in db.query(Product).filter(Product.image_url.like("https://picsum.photos/%"), Product.name.in_(names)):
            p.image_url = image_for(p.name)
        db.commit()
        if not seeded:
            print("Already seeded.")


if __name__ == "__main__":
    main()
