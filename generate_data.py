import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_cohort_data(num_customers=500, start_date=datetime(2025, 1, 1), end_date=datetime(2026, 6, 30)):
    """
    Generates synthetic transaction data with realistic customer cohort retention.
    Customers join in different months (cohorts) and their likelihood to repurchase decays over time.
    """
    data = []
    current_tx_id = 10000
    
    # 1. Distribute customer acquisitions across cohort starting months
    months_range = pd.date_range(start=start_date, end=end_date, freq='MS')
    
    # Customer IDs starting from CUST1001
    cust_id_counter = 1001
    
    # Define a realistic decay rate for retention over subsequent months
    # Month 0: 100%, Month 1: 45%, Month 2: 30%, Month 3: 22%, Month 4: 18%, Month 5+: slow decay
    retention_decay = [1.0, 0.45, 0.30, 0.22, 0.18, 0.15, 0.13, 0.12, 0.11, 0.10, 0.09, 0.08, 0.07, 0.06, 0.05, 0.05, 0.04, 0.04, 0.03, 0.03]
    
    categories = ['Electronics', 'Apparel', 'Home & Kitchen', 'Books', 'Beauty']
    category_weights = [0.25, 0.35, 0.15, 0.15, 0.10]
    
    for cohort_month in months_range:
        # Number of new customers acquired in this cohort (with some seasonal variation)
        month_factor = 1.5 if cohort_month.month in [11, 12] else 1.0  # Holiday bump
        cohort_size = int(np.random.normal(loc=80, scale=15) * month_factor)
        cohort_size = max(20, cohort_size)  # Ensure at least 20
        
        for _ in range(cohort_size):
            customer_id = f"CUST{cust_id_counter}"
            cust_id_counter += 1
            
            # First transaction (acquisition date in cohort month)
            days_in_month = pd.Period(cohort_month, freq='M').days_in_month
            first_tx_days = random.randint(0, days_in_month - 1)
            acquisition_date = cohort_month + timedelta(days=first_tx_days)
            
            # First transaction details
            amount = round(random.uniform(15.0, 150.0), 2)
            category = random.choices(categories, weights=category_weights)[0]
            data.append({
                'TransactionID': current_tx_id,
                'CustomerID': customer_id,
                'TransactionDate': acquisition_date.strftime('%Y-%m-%d'),
                'Amount': amount,
                'ProductCategory': category
            })
            current_tx_id += 1
            
            # Generate subsequent transactions based on decay curve
            # Determine maximum months this customer can repeat until end_date
            max_months_active = ((end_date.year - acquisition_date.year) * 12 + 
                                 (end_date.month - acquisition_date.month))
            
            for m in range(1, min(max_months_active + 1, len(retention_decay))):
                retention_prob = retention_decay[m]
                
                # Check if the customer repurchases in month `m`
                if random.random() < retention_prob:
                    # Determine number of purchases in this active month (1 or 2)
                    num_purchases = random.choices([1, 2], weights=[0.8, 0.2])[0]
                    
                    for p in range(num_purchases):
                        # Transaction date within month `m`
                        tx_month_start = cohort_month + pd.DateOffset(months=m)
                        tx_days_in_month = pd.Period(tx_month_start, freq='M').days_in_month
                        tx_date = tx_month_start + timedelta(days=random.randint(0, tx_days_in_month - 1))
                        
                        # Ensure transaction date does not exceed global end_date
                        if tx_date <= end_date:
                            amount = round(random.uniform(10.0, 120.0), 2)
                            category = random.choices(categories, weights=category_weights)[0]
                            data.append({
                                'TransactionID': current_tx_id,
                                'CustomerID': customer_id,
                                'TransactionDate': tx_date.strftime('%Y-%m-%d'),
                                'Amount': amount,
                                'ProductCategory': category
                            })
                            current_tx_id += 1
                            
    # Create DataFrame and save
    df = pd.DataFrame(data)
    df.to_csv('transactions.csv', index=False)
    print(f"Dataset generated successfully! Created {len(df)} transactions for {cust_id_counter - 1001} customers.")
    print("Saved to 'transactions.csv'")

if __name__ == '__main__':
    generate_cohort_data()
