"""Seed demo data: python seed.py"""
from app.database import Base, SessionLocal, engine
from app.models import Category, Product, Role, User
from app.security import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()
if not db.query(User).first():
    db.add_all([
        User(email="admin@shoplite.dev", full_name="Admin", hashed_password=hash_password("admin123"), role=Role.admin),
        User(email="user@shoplite.dev", full_name="Demo User", hashed_password=hash_password("user123")),
    ])
    cats = {n: Category(name=n) for n in ["Laptop", "Phone", "Accessory"]}
    db.add_all(cats.values())
    db.flush()
    data = [
        ("UltraBook 14", "Laptop", 1299, 10), ("ProBook 16", "Laptop", 1899, 5),
        ("Pixelphone 9", "Phone", 799, 20), ("Galaxy Lite", "Phone", 499, 15),
        ("Wireless Mouse", "Accessory", 29, 100), ("Mechanical Keyboard", "Accessory", 89, 40),
        ("USB-C Hub", "Accessory", 45, 60), ("Noise-cancel Headphones", "Accessory", 249, 25),
    ]
    for i, (name, cat, price, stock) in enumerate(data):
        db.add(Product(name=name, description=f"{name} - high quality {cat.lower()}.", price=price, stock=stock,
                       category_id=cats[cat].id, image_url=f"https://picsum.photos/seed/p{i}/400/300"))
    db.commit()
    print("Seeded. admin@shoplite.dev / admin123 , user@shoplite.dev / user123")
else:
    print("Already seeded.")
