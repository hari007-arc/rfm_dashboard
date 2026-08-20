import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_sample_data(filename='transactions.csv', num_customers=500, num_transactions=8000):
    print(f"Generating sample data with {num_customers} customers and {num_transactions} transactions...")
    np.random.seed(42)
    random.seed(42)
    
    # Generate exactly 500 customer IDs
    customer_ids = [f'CUST_{i:04d}' for i in range(1, num_customers + 1)]
    
    # Generate transaction dates over the past year with a slight upward trend
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    
    # Create a list of dates weighted slightly more towards recent months
    date_pool = []
    for i in range(365):
        current_date = start_date + timedelta(days=i)
        # Weighting: more recent days get added more times to the pool
        weight = int((i / 365.0) * 10) + 1
        date_pool.extend([current_date] * weight)
        
    data = []
    for _ in range(num_transactions):
        cust_id = random.choice(customer_ids)
        txn_date = random.choice(date_pool)
        
        # Random transaction amount (gamma distribution for realistic spend)
        # We'll make some customers "whales" by randomly scaling their amounts based on a hash of their ID
        cust_hash = hash(cust_id) % 10
        base_scale = 30.0 if cust_hash < 8 else 150.0  # 20% are high spenders
        
        amount = round(np.random.gamma(shape=2.0, scale=base_scale) + 15, 2)
        
        data.append({
            'TransactionID': f'TXN_{random.randint(100000, 999999)}',
            'CustomerID': cust_id,
            'TransactionDate': txn_date.strftime('%Y-%m-%d'),
            'Amount': amount
        })
    
    df = pd.DataFrame(data)
    # Sort by date
    df = df.sort_values('TransactionDate').reset_index(drop=True)
    df.to_csv(filename, index=False)
    print(f"Data successfully generated and saved to {filename}")

if __name__ == '__main__':
    generate_sample_data()
