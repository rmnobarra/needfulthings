import csv
import random
import os
from datetime import datetime, timedelta
from faker import Faker
import pandas as pd
import numpy as np
from products import PRODUCTS

# Initialize Faker with Brazilian locale
fake = Faker('pt_BR')

# Geographic coordinates approximation for Brazilian states (Center points)
STATE_COORDS = {
    'RS': (-30.0346, -51.2177), 'SC': (-27.5954, -48.5480), 'PR': (-25.4284, -49.2733), # South
    'SP': (-23.5505, -46.6333), 'RJ': (-22.9068, -43.1729), 'MG': (-19.9167, -43.9345), 'ES': (-20.3155, -40.3128), # Southeast
    'BA': (-12.9774, -38.5016), 'PE': (-8.0476, -34.8770), 'CE': (-3.7172, -38.5434), # Northeast (Sample)
    'AM': (-3.1190, -60.0217), 'PA': (-1.4558, -48.4902), # North
    'MT': (-15.6014, -56.0979), 'GO': (-16.6869, -49.2648)  # Center-West
}

REGIONS = {
    'South': ['RS', 'SC', 'PR'],
    'Northeast': ['BA', 'PE', 'CE'], # Simplified
    'Southeast': ['SP', 'RJ', 'MG', 'ES'],
    'North': ['AM', 'PA'],
    'Center-West': ['MT', 'GO']
}

def get_region(state):
    for region, states in REGIONS.items():
        if state in states:
            return region
    return 'Other'

def generate_historical_data(n_users=1000, n_transactions=5000):
    print(f"Generating data for {n_users} users and {n_transactions} transactions...")
    
    users = []
    for _ in range(n_users):
        state = random.choice(list(STATE_COORDS.keys()))
        lat_base, long_base = STATE_COORDS[state]
        # Add some jitter to coords
        lat = lat_base + random.uniform(-0.5, 0.5)
        long = long_base + random.uniform(-0.5, 0.5)
        
        users.append({
            "user_id": fake.uuid4(),
            "name": fake.name(),
            "state": state,
            "region": get_region(state),
            "lat": lat,
            "long": long
        })

    transactions = []
    start_date = datetime.now() - timedelta(days=365)

    for _ in range(n_transactions):
        user = random.choice(users)
        region = user['region']
        
        # Bias Logic
        # Default weights (equal probability for 5 products)
        weights = [1, 1, 1, 1, 1] 
        
        # Products indices: 
        # 0: Microscópio (ID 1)
        # 1: Creme (ID 2)
        # 2: Tênis (ID 3)
        # 3: Torradeira (ID 4)
        # 4: Luvas (ID 5)

        if region == 'South':
            # South buys more Microscopes (Index 0)
            weights[0] = 5 
        elif region == 'Northeast':
            # Northeast buys more Running Shoes (Index 2)
            weights[2] = 5
            
        # Normalize weights to probabilities
        total_weight = sum(weights)
        probs = [w / total_weight for w in weights]
        
        product = random.choices(PRODUCTS, weights=probs, k=1)[0]
        
        tx_date = start_date + timedelta(days=random.randint(0, 365), seconds=random.randint(0, 86400))
        
        transactions.append({
            "timestamp": tx_date.isoformat(),
            "user_id": user['user_id'],
            "product_id": product['id'],
            "product_name": product['name'],
            "amount": product['price'],
            "lat": user['lat'],
            "long": user['long'],
            "state": user['state']
        })

    # Create DataFrame and Save
    df = pd.DataFrame(transactions)
    
    # Ensure data directory exists
    output_path = os.path.join("..", "data", "sales_history.csv")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    df.to_csv(output_path, index=False)
    print(f"Data saved to {output_path}")

if __name__ == "__main__":
    generate_historical_data()
