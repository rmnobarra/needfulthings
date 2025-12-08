import random
from faker import Faker
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import User, Product, Order
from products import PRODUCTS as STATIC_PRODUCTS

fake = Faker('pt_BR')

# Geographic coordinates approximation for Brazilian states (Center points)
STATE_COORDS = {
    'RS': (-30.0346, -51.2177), 'SC': (-27.5954, -48.5480), 'PR': (-25.4284, -49.2733), # South
    'SP': (-23.5505, -46.6333), 'RJ': (-22.9068, -43.1729), 'MG': (-19.9167, -43.9345), 'ES': (-20.3155, -40.3128), # Southeast
    'BA': (-12.9774, -38.5016), 'PE': (-8.0476, -34.8770), 'CE': (-3.7172, -38.5434), # Northeast
    'AM': (-3.1190, -60.0217), 'PA': (-1.4558, -48.4902), # North
    'MT': (-15.6014, -56.0979), 'GO': (-16.6869, -49.2648)  # Center-West
}

REGIONS = {
    'South': ['RS', 'SC', 'PR'],
    'Northeast': ['BA', 'PE', 'CE'], 
    'Southeast': ['SP', 'RJ', 'MG', 'ES'],
    'North': ['AM', 'PA'],
    'Center-West': ['MT', 'GO']
}

def get_region(state):
    for region, states in REGIONS.items():
        if state in states:
            return region
    return 'Other'

def seed_db():
    print("🌱 Seeding Database...")
    
    # 1. Recreate Tables
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # 2. Insert Products
    print("🔮 Inserting Cursed Items...")
    for p_data in STATIC_PRODUCTS:
        # Use simple mapping since schema matches slightly different dict keys
        prod = Product(
            id=p_data['id'],
            name=p_data['name'],
            description=p_data['description'],
            price=p_data['price'],
            curse_level=p_data['curse_level'],
            category=p_data['category'],
            image_url=f"/images/{p_data['id']}.png" # Local images
        )
        db.merge(prod) # Merge helps if ID exists (though we dropped tables)
    
    # 3. Insert Users (The Dataset!)
    print("👥 Generating 500 Brazilian Souls...")
    users_buffer = []
    
    for _ in range(500):
        state = random.choice(list(STATE_COORDS.keys()))
        lat_base, long_base = STATE_COORDS[state]
        
        # Jitter coordinates to simulate distribution within state
        lat = lat_base + random.uniform(-1.0, 1.0)
        long = long_base + random.uniform(-1.0, 1.0)
        
        user = User(
            name=fake.name(),
            email=fake.unique.email(),
            state=state,
            region=get_region(state),
            lat=lat,
            long=long
        )
        users_buffer.append(user)
    
    db.add_all(users_buffer)
    db.commit()
    
    count = db.query(User).count()
    print(f"✅ Database populated with {count} users and {len(STATIC_PRODUCTS)} products.")
    db.close()

if __name__ == "__main__":
    seed_db()
