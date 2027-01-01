"""Seed demo data: python seed.py (runs on every API start, so it must be safe to repeat)."""
import random
import re
from datetime import timedelta

from app.database import SessionLocal
from app.models import (UNUSABLE_PASSWORD, Category, Order, OrderItem, OrderStatus, Product, Review, Role, User,
                        utcnow)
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


# Fictional customers who own the demo orders and reviews. They have no password, so nobody can log in as them.
CUSTOMERS = [
    "Nguyễn Minh Anh", "Trần Quốc Bảo", "Lê Thu Hà", "Phạm Gia Huy", "Hoàng Ngọc Lan", "Vũ Đức Mạnh",
    "Đặng Thùy Linh", "Bùi Tuấn Kiệt", "Đỗ Khánh Vy", "Hồ Anh Khoa", "Ngô Phương Thảo", "Dương Hải Nam",
]
ADDRESSES = [
    "Quận 1, TP. Hồ Chí Minh", "Cầu Giấy, Hà Nội", "Hải Châu, Đà Nẵng", "Ninh Kiều, Cần Thơ",
    "Lê Chân, Hải Phòng", "Thủ Đức, TP. Hồ Chí Minh",
]
# Comments about the product type, used for 4 and 5 star reviews
PRAISE = {
    "Laptop": ["Máy chạy mượt, bàn phím gõ êm.", "Màn hình đẹp, pin đủ dùng cả ngày làm việc.",
               "Thiết kế gọn, mang đi học đi làm đều tiện."],
    "Phone": ["Máy mượt, chụp ảnh đẹp.", "Pin dùng thoải mái hơn một ngày.", "Màn hình sáng rõ, cầm vừa tay."],
    "Tablet": ["Màn hình lớn, đọc tài liệu rất thích.", "Pin lâu, xem phim ổn.", "Nhẹ, cầm lâu không mỏi tay."],
    "Smartwatch": ["Đeo nhẹ, kết nối điện thoại nhanh.", "Pin được vài ngày, thông báo đầy đủ.",
                   "Theo dõi vận động dễ xem, dây đeo êm."],
    "Monitor": ["Màu sắc đẹp, chân đế chắc chắn.", "Hình ảnh sắc nét, làm việc lâu không mỏi mắt.",
                "Viền mỏng, đặt trên bàn rất gọn."],
    "Audio": ["Âm thanh rõ, bass vừa phải.", "Kết nối nhanh, dùng ổn định.", "Chất âm tốt so với giá tiền."],
    "Accessory": ["Hoàn thiện chắc chắn, dùng ổn định.", "Nhỏ gọn, tiện mang theo.", "Dùng hằng ngày rất tiện."],
}
COMMENTS = {
    5: ["Rất hài lòng, sẽ mua lại.", "Đóng gói cẩn thận, giao hàng nhanh."],
    4: ["Sản phẩm tốt, giao hàng hơi lâu.", "Đúng mô tả, đáng tiền."],
    3: ["Dùng tạm ổn, không có gì nổi bật.", "Chất lượng ở mức trung bình so với giá."],
    2: ["Chưa được như mong đợi.", "Hộp bị móp khi nhận, sản phẩm vẫn dùng được."],
}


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


def add_order(db, user, products, status, created_at, rng):
    """Stock is left alone: the numbers above are what remains after these sales."""
    order = Order(user=user, status=status, created_at=created_at, shipping_address=rng.choice(ADDRESSES))
    for p in products:
        quantity = rng.randint(1, 2) if p.price < 1000000 else 1
        order.items.append(OrderItem(product=p, quantity=quantity, unit_price=p.price))
    order.total = sum(i.unit_price * i.quantity for i in order.items)
    if status in (OrderStatus.paid, OrderStatus.shipped):
        order.paid_at = created_at + timedelta(minutes=rng.randint(2, 30))
    db.add(order)
    db.flush()  # keep order ids in date order


def add_demo_sales(db):
    """Orders from fictional customers, and 3 to 5 reviews per sample product, each from someone who bought it."""
    rng = random.Random(2024)  # same data on every machine
    now = utcnow()
    names = [r[0] for r in BASE + EXTRA]
    products = db.query(Product).filter(Product.name.in_(names), Product.is_active).order_by(Product.id).all()
    customers = [User(email=f"customer{i}@example.com", full_name=name, hashed_password=UNUSABLE_PASSWORD,
                      created_at=now - timedelta(days=120)) for i, name in enumerate(CUSTOMERS, 1)]
    db.add_all(customers)

    bought = {c.email: [] for c in customers}
    for p in products:
        buyers = rng.sample(customers, rng.randint(3, 5))
        ratings = rng.choices([5, 4, 3, 2], weights=[50, 35, 12, 3], k=len(buyers))
        used = set()
        for c, rating in zip(buyers, ratings):
            pool = COMMENTS[rating] + (PRAISE[p.category.name] if rating >= 4 and p.category else [])
            comment = rng.choice([t for t in pool if t not in used] or [""])
            used.add(comment)
            bought[c.email].append((p, rating, comment))

    sales = []  # (date, customer, products, status)
    for c in customers:
        lines = bought[c.email]
        rng.shuffle(lines)
        while lines:
            size = rng.randint(1, 3)
            batch, lines = lines[:size], lines[size:]
            date = now - timedelta(days=rng.randint(12, 90), minutes=rng.randint(0, 1439))
            sales.append((date, c, [p for p, _, _ in batch], OrderStatus.shipped))
            for p, rating, comment in batch:
                db.add(Review(product=p, user=c, rating=rating, comment=comment,
                              created_at=date + timedelta(days=rng.randint(3, 10), minutes=rng.randint(0, 600))))
    # Recent orders in every status, for the admin page and for the demo account's order history.
    demo = db.query(User).filter_by(email="user@shoplite.dev").first()
    recent = [(rng.choice(customers), s) for s in
              [OrderStatus.paid] * 5 + [OrderStatus.pending] * 3 + [OrderStatus.cancelled] * 3]
    if demo:
        recent += [(demo, s) for s in OrderStatus]
    if products:
        for user, status in recent:
            date = now - timedelta(days=rng.randint(0, 6), minutes=rng.randint(5, 1439))
            sales.append((date, user, rng.sample(products, min(len(products), rng.randint(1, 3))), status))
    for date, user, items, status in sorted(sales, key=lambda s: s[0]):
        add_order(db, user, items, status, date, rng)
    print(f"Added {len(sales)} demo orders and reviews for {len(products)} products.")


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
        db.flush()
        if not db.query(User).filter_by(email="customer1@example.com").first():
            add_demo_sales(db)
            seeded = True
        db.commit()
        if not seeded:
            print("Already seeded.")


if __name__ == "__main__":
    main()
