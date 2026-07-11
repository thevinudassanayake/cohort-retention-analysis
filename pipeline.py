import pandas as pd
import numpy as np
import json
import sqlite3

def run_cohort_analysis_pipeline():
    print("Loading transaction data...")
    # Load transactions
    try:
        df = pd.read_csv('transactions.csv')
    except FileNotFoundError:
        print("Error: transactions.csv not found. Please run generate_data.py first.")
        return
        
    df['TransactionDate'] = pd.to_datetime(df['TransactionDate'])
    
    # --- SQL demonstration component ---
    # Many analytics teams use SQL. Let's run a quick SQL query using SQLite in-memory 
    # to show that we can interact with SQL databases for basic aggregations.
    print("Loading data into local SQLite database for demonstration...")
    conn = sqlite3.connect(':memory:')
    df.to_sql('transactions', conn, index=False)
    
    query = """
    SELECT 
        ProductCategory,
        COUNT(DISTINCT CustomerID) as UniqueCustomers,
        COUNT(TransactionID) as TotalTransactions,
        ROUND(SUM(Amount), 2) as TotalRevenue,
        ROUND(AVG(Amount), 2) as AvgOrderValue
    FROM transactions
    GROUP BY ProductCategory
    ORDER BY TotalRevenue DESC
    """
    sql_summary = pd.read_sql_query(query, conn)
    print("\n--- Summary by Product Category (SQL Query) ---")
    print(sql_summary)
    
    # Close connection
    conn.close()
    
    # --- Python/Pandas Cohort Analysis ---
    print("\nProcessing cohort analysis...")
    
    # 1. Determine the CohortMonth for each customer (their first purchase month)
    df['OrderMonth'] = df['TransactionDate'].dt.to_period('M')
    df['CohortMonth'] = df.groupby('CustomerID')['OrderMonth'].transform('min')
    
    # 2. Calculate CohortIndex (months between order month and cohort signup month)
    df['CohortIndex'] = (df['OrderMonth'].dt.year - df['CohortMonth'].dt.year) * 12 + \
                         (df['OrderMonth'].dt.month - df['CohortMonth'].dt.month)
                         
    # 3. Create Cohort Grouping
    cohort_group = df.groupby(['CohortMonth', 'CohortIndex'])
    
    # 4. Count unique customers per Cohort and Index
    cohort_data = cohort_group['CustomerID'].nunique().reset_index()
    
    # 5. Pivot data to create Cohort Table
    cohort_pivot = cohort_data.pivot(index='CohortMonth', columns='CohortIndex', values='CustomerID')
    
    # 6. Calculate Retention Rates
    cohort_sizes = cohort_pivot.iloc[:, 0]
    retention_matrix = cohort_pivot.divide(cohort_sizes, axis=0)
    
    # 7. Calculate Cohort Revenue / LTV progression
    cohort_revenue = cohort_group['Amount'].sum().reset_index()
    cohort_revenue_pivot = cohort_revenue.pivot(index='CohortMonth', columns='CohortIndex', values='Amount')
    
    # Cumulative revenue per cohort index
    cohort_cumulative_revenue = cohort_revenue_pivot.cumsum(axis=1)
    
    # LTV = Cumulative Revenue / Cohort Size
    ltv_matrix = cohort_cumulative_revenue.divide(cohort_sizes, axis=0)
    
    # Convert indexes to string format for JSON serialization
    cohort_months_str = [str(x) for x in cohort_pivot.index]
    
    # Fill NaN values with 0 for dashboard consumption
    retention_list = retention_matrix.fillna(0).values.tolist()
    ltv_list = ltv_matrix.fillna(0).values.tolist()
    sizes_list = cohort_sizes.tolist()
    
    # 8. Calculate aggregate metrics
    total_revenue = float(df['Amount'].sum())
    total_customers = int(df['CustomerID'].nunique())
    avg_order_value = float(df['Amount'].mean())
    total_orders = int(df['TransactionID'].nunique())
    
    # Average retention across all cohorts for Month 1, 3, 6
    avg_retention_m1 = float(retention_matrix[1].mean() * 100)
    avg_retention_m3 = float(retention_matrix[3].mean() * 100)
    avg_retention_m6 = float(retention_matrix[6].mean() * 100)
    
    # Format and save data.js for dashboard
    dashboard_data = {
        "metrics": {
            "totalRevenue": round(total_revenue, 2),
            "totalCustomers": total_customers,
            "avgOrderValue": round(avg_order_value, 2),
            "totalOrders": total_orders,
            "retentionM1": round(avg_retention_m1, 2),
            "retentionM3": round(avg_retention_m3, 2),
            "retentionM6": round(avg_retention_m6, 2)
        },
        "cohorts": cohort_months_str,
        "cohortSizes": sizes_list,
        "retentionMatrix": retention_list,
        "ltvMatrix": ltv_list,
        "categoryRevenue": sql_summary.to_dict(orient='records')
    }
    
    with open('data.js', 'w') as f:
        f.write(f"const cohortDashboardData = {json.dumps(dashboard_data, indent=4)};")
        
    print("\nCohort Analysis Completed!")
    print(f"Total Revenue Analyzed: ${total_revenue:,.2f}")
    print(f"Total Customers: {total_customers:,}")
    print(f"Average Order Value: ${avg_order_value:.2f}")
    print(f"Avg Cohort Retention: Month 1: {avg_retention_m1:.1f}%, Month 3: {avg_retention_m3:.1f}%, Month 6: {avg_retention_m6:.1f}%")
    print("Dashboard data written to 'data.js'.")

if __name__ == '__main__':
    run_cohort_analysis_pipeline()
