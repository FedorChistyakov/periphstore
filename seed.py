"""Demo catalog: categories + products (peripherals). Run: python seed.py"""
from app.core.security import hash_password
from app.core.config import settings
from app.db.base import Base  # noqa
from app.db.session import SessionLocal, engine
from app.modules.auth.models import User
from app.modules.catalog.models import Category, Product

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if not db.query(User).filter(User.email == settings.admin_email).first():
    db.add(User(email=settings.admin_email, name="admin",
                password_hash=hash_password(settings.admin_password), is_admin=True))

cats = [
    ("Клавиатуры", "keyboards"),
    ("Мыши", "mice"),
    ("Наушники", "headsets"),
    ("Мониторы", "monitors"),
]
cat_map = {}
for name, slug in cats:
    c = db.query(Category).filter(Category.slug == slug).first()
    if not c:
        c = Category(name=name, slug=slug)
        db.add(c)
        db.flush()
    cat_map[slug] = c.id

goods = [
    ("Keychron K8 Pro", "Keychron", 9490, 12, "keyboards", "⌨", "Беспроводная механика, hot-swap."),
    ("Logitech G Pro X", "Logitech", 12990, 8, "keyboards", "⌨", "Игровая механика GX Brown."),
    ("A4Tech Bloody B810R", "A4Tech", 3990, 20, "keyboards", "⌨", "Оптические свитчи, подсветка."),
    ("Logitech G502 Hero", "Logitech", 5490, 15, "mice", "🖱", "Легенда, 25K DPI."),
    ("Razer DeathAdder V3", "Razer", 6990, 10, "mice", "🖱", "Лёгкая, эргономика под ладонь."),
    ("HyperX Pulsefire Haste", "HyperX", 4490, 9, "mice", "🖱", "59 грамм, для шутеров."),
    ("HyperX Cloud II", "HyperX", 8990, 7, "headsets", "🎧", "7.1, съёмный микрофон."),
    ("SteelSeries Arctis Nova 3", "SteelSeries", 10990, 6, "headsets", "🎧", "Мягкое оголовье, USB-C."),
    ("Xiaomi Curved 30", "Xiaomi", 14990, 5, "monitors", "⛶", "30 дюймов, 200 Гц, изогнутый."),
    ("Samsung Odyssey G5", "Samsung", 24990, 4, "monitors", "⛶", "27 дюймов, QHD, 165 Гц."),
]
for title, brand, price, stock, slug, emoji, desc in goods:
    if not db.query(Product).filter(Product.title == title).first():
        db.add(Product(title=title, brand=brand, price=price, stock=stock,
                       description=desc, image_emoji=emoji, category_id=cat_map[slug]))
db.commit()
print("seed ok:", db.query(Product).count(), "products")
