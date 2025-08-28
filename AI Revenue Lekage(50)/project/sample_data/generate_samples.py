import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta

# Set random seed for reproducible results
np.random.seed(42)

def generate_telecom_data():
    """Generate sample telecom revenue data with intentional leakages"""
    n_records = 1000
    
    # Generate base customer data
    customer_ids = range(1, n_records + 1)
    customer_types = np.random.choice(['Individual', 'Business', 'Enterprise'], 
                                    n_records, p=[0.7, 0.25, 0.05])
    
    # Generate revenue data based on customer type
    base_revenue = []
    for ctype in customer_types:
        if ctype == 'Individual':
            base_revenue.append(np.random.normal(50, 15))
        elif ctype == 'Business':
            base_revenue.append(np.random.normal(200, 50))
        else:  # Enterprise
            base_revenue.append(np.random.normal(1000, 200))
    
    data = pd.DataFrame({
        'customer_id': customer_ids,
        'customer_type': customer_types,
        'monthly_revenue': np.maximum(base_revenue, 10),  # Ensure positive revenue
        'data_usage_gb': np.random.exponential(10, n_records),
        'call_minutes': np.random.normal(300, 100, n_records),
        'text_messages': np.random.poisson(500, n_records),
        'discount_eligible': np.random.choice([0, 5, 10, 15, 20], n_records, 
                                            p=[0.5, 0.2, 0.15, 0.1, 0.05]),
        'discount_applied': np.zeros(n_records),
        'billing_amount': np.zeros(n_records),
        'service_charges': np.random.normal(5, 2, n_records),
        'roaming_charges': np.random.exponential(2, n_records),
        'equipment_charges': np.random.choice([0, 15, 30, 45], n_records, 
                                            p=[0.6, 0.2, 0.15, 0.05])
    })
    
    # Calculate normal billing amount
    for i in range(n_records):
        base_amount = data.loc[i, 'monthly_revenue']
        services = data.loc[i, 'service_charges']
        roaming = data.loc[i, 'roaming_charges']
        equipment = data.loc[i, 'equipment_charges']
        
        # Apply eligible discount
        discount = data.loc[i, 'discount_eligible']
        data.loc[i, 'discount_applied'] = discount
        
        total = base_amount + services + roaming + equipment
        data.loc[i, 'billing_amount'] = total * (1 - discount / 100)
    
    # Introduce intentional leakages
    introduce_telecom_leakages(data)
    
    return data

def introduce_telecom_leakages(data):
    """Introduce various types of revenue leakages in telecom data"""
    n_records = len(data)
    
    # 1. Overbilling anomalies (5% of records)
    overbill_indices = np.random.choice(n_records, size=int(n_records * 0.05), replace=False)
    for idx in overbill_indices:
        data.loc[idx, 'billing_amount'] *= np.random.uniform(1.5, 3.0)
        data.loc[idx, 'service_charges'] *= np.random.uniform(2.0, 4.0)
    
    # 2. Missed discounts (3% of records)
    missed_discount_indices = np.random.choice(n_records, size=int(n_records * 0.03), replace=False)
    for idx in missed_discount_indices:
        if data.loc[idx, 'discount_eligible'] > 0:
            data.loc[idx, 'discount_applied'] = 0  # Discount not applied
            # Recalculate billing amount without discount
            base_amount = data.loc[idx, 'monthly_revenue']
            services = data.loc[idx, 'service_charges']
            roaming = data.loc[idx, 'roaming_charges']
            equipment = data.loc[idx, 'equipment_charges']
            data.loc[idx, 'billing_amount'] = base_amount + services + roaming + equipment
    
    # 3. Duplicate charges (2% of records)
    duplicate_indices = np.random.choice(n_records, size=int(n_records * 0.02), replace=False)
    for idx in duplicate_indices:
        data.loc[idx, 'equipment_charges'] *= 2
        data.loc[idx, 'billing_amount'] += data.loc[idx, 'equipment_charges'] / 2
    
    # 4. Incorrect roaming charges (4% of records)
    roaming_error_indices = np.random.choice(n_records, size=int(n_records * 0.04), replace=False)
    for idx in roaming_error_indices:
        data.loc[idx, 'roaming_charges'] *= np.random.uniform(5.0, 10.0)
        data.loc[idx, 'billing_amount'] += data.loc[idx, 'roaming_charges'] * 0.8

def generate_banking_data():
    """Generate sample banking revenue data with intentional leakages"""
    n_records = 800
    
    account_types = np.random.choice(['Checking', 'Savings', 'Credit', 'Business'], 
                                   n_records, p=[0.4, 0.3, 0.2, 0.1])
    
    # Generate base data
    data = pd.DataFrame({
        'account_id': range(1, n_records + 1),
        'account_type': account_types,
        'account_balance': np.random.lognormal(8, 1, n_records),  # Realistic balance distribution
        'monthly_transactions': np.random.poisson(25, n_records),
        'transaction_amount': np.random.exponential(100, n_records),
        'fee_amount': np.zeros(n_records),
        'interest_earned': np.zeros(n_records),
        'service_charges': np.zeros(n_records),
        'overdraft_fees': np.zeros(n_records),
        'atm_fees': np.random.poisson(2, n_records) * 2.50,
        'wire_transfer_fees': np.zeros(n_records)
    })
    
    # Calculate normal fees and charges
    for i in range(n_records):
        account_type = data.loc[i, 'account_type']
        balance = data.loc[i, 'account_balance']
        transactions = data.loc[i, 'monthly_transactions']
        
        # Service charges based on account type and balance
        if account_type == 'Checking':
            if balance < 1000:
                data.loc[i, 'service_charges'] = 12.00
            data.loc[i, 'fee_amount'] = np.random.normal(3, 1)
        elif account_type == 'Savings':
            data.loc[i, 'interest_earned'] = balance * 0.001  # 0.1% monthly
            data.loc[i, 'fee_amount'] = np.random.normal(1, 0.5)
        elif account_type == 'Credit':
            data.loc[i, 'fee_amount'] = np.random.normal(8, 3)
            if np.random.random() < 0.1:  # 10% chance of overdraft
                data.loc[i, 'overdraft_fees'] = 35.00
        else:  # Business
            data.loc[i, 'service_charges'] = 25.00
            data.loc[i, 'fee_amount'] = np.random.normal(15, 5)
            if np.random.random() < 0.05:  # 5% chance of wire transfer
                data.loc[i, 'wire_transfer_fees'] = 30.00
    
    # Introduce banking leakages
    introduce_banking_leakages(data)
    
    return data

def introduce_banking_leakages(data):
    """Introduce various types of revenue leakages in banking data"""
    n_records = len(data)
    
    # 1. Excessive fees (4% of records)
    excessive_fee_indices = np.random.choice(n_records, size=int(n_records * 0.04), replace=False)
    for idx in excessive_fee_indices:
        data.loc[idx, 'fee_amount'] *= np.random.uniform(3.0, 8.0)
    
    # 2. Missing interest payments (2% of records)
    missing_interest_indices = np.random.choice(n_records, size=int(n_records * 0.02), replace=False)
    for idx in missing_interest_indices:
        if data.loc[idx, 'account_type'] == 'Savings':
            data.loc[idx, 'interest_earned'] = 0
    
    # 3. Incorrect overdraft fees (3% of records)
    overdraft_error_indices = np.random.choice(n_records, size=int(n_records * 0.03), replace=False)
    for idx in overdraft_error_indices:
        data.loc[idx, 'overdraft_fees'] = np.random.uniform(50, 150)  # Excessive overdraft
    
    # 4. Waived fees not recorded (2% of records)
    waived_fee_indices = np.random.choice(n_records, size=int(n_records * 0.02), replace=False)
    for idx in waived_fee_indices:
        # Simulate waived service charges that weren't properly recorded
        if data.loc[idx, 'service_charges'] > 0:
            data.loc[idx, 'service_charges'] = 0

def generate_healthcare_data():
    """Generate sample healthcare revenue data with intentional leakages"""
    n_records = 600
    
    procedure_types = ['Consultation', 'Diagnostic', 'Treatment', 'Surgery', 'Emergency']
    insurance_types = ['Private', 'Medicare', 'Medicaid', 'Self-Pay']
    
    data = pd.DataFrame({
        'patient_id': range(1, n_records + 1),
        'procedure_type': np.random.choice(procedure_types, n_records),
        'insurance_type': np.random.choice(insurance_types, n_records, p=[0.5, 0.2, 0.2, 0.1]),
        'procedure_cost': np.zeros(n_records),
        'insurance_coverage': np.zeros(n_records),
        'patient_payment': np.zeros(n_records),
        'medication_cost': np.random.exponential(50, n_records),
        'lab_fees': np.zeros(n_records),
        'facility_fees': np.zeros(n_records),
        'doctor_fees': np.zeros(n_records)
    })
    
    # Generate realistic healthcare costs
    for i in range(n_records):
        procedure_type = data.loc[i, 'procedure_type']
        insurance_type = data.loc[i, 'insurance_type']
        
        # Base procedure costs
        if procedure_type == 'Consultation':
            base_cost = np.random.normal(200, 50)
            data.loc[i, 'doctor_fees'] = np.random.normal(150, 30)
        elif procedure_type == 'Diagnostic':
            base_cost = np.random.normal(500, 150)
            data.loc[i, 'lab_fees'] = np.random.normal(300, 100)
            data.loc[i, 'doctor_fees'] = np.random.normal(200, 50)
        elif procedure_type == 'Treatment':
            base_cost = np.random.normal(1000, 300)
            data.loc[i, 'facility_fees'] = np.random.normal(600, 200)
            data.loc[i, 'doctor_fees'] = np.random.normal(400, 100)
        elif procedure_type == 'Surgery':
            base_cost = np.random.normal(5000, 1500)
            data.loc[i, 'facility_fees'] = np.random.normal(3000, 800)
            data.loc[i, 'doctor_fees'] = np.random.normal(2000, 500)
        else:  # Emergency
            base_cost = np.random.normal(2000, 600)
            data.loc[i, 'facility_fees'] = np.random.normal(1200, 400)
            data.loc[i, 'doctor_fees'] = np.random.normal(800, 200)
        
        data.loc[i, 'procedure_cost'] = max(base_cost, 50)
        
        # Insurance coverage based on type
        if insurance_type == 'Private':
            coverage_rate = np.random.uniform(0.7, 0.9)
        elif insurance_type == 'Medicare':
            coverage_rate = np.random.uniform(0.6, 0.8)
        elif insurance_type == 'Medicaid':
            coverage_rate = np.random.uniform(0.5, 0.7)
        else:  # Self-Pay
            coverage_rate = 0
        
        total_cost = (data.loc[i, 'procedure_cost'] + data.loc[i, 'medication_cost'] + 
                     data.loc[i, 'lab_fees'] + data.loc[i, 'facility_fees'] + 
                     data.loc[i, 'doctor_fees'])
        
        data.loc[i, 'insurance_coverage'] = total_cost * coverage_rate
        data.loc[i, 'patient_payment'] = total_cost - data.loc[i, 'insurance_coverage']
    
    # Introduce healthcare leakages
    introduce_healthcare_leakages(data)
    
    return data

def introduce_healthcare_leakages(data):
    """Introduce various types of revenue leakages in healthcare data"""
    n_records = len(data)
    
    # 1. Overcharging for procedures (3% of records)
    overcharge_indices = np.random.choice(n_records, size=int(n_records * 0.03), replace=False)
    for idx in overcharge_indices:
        data.loc[idx, 'procedure_cost'] *= np.random.uniform(1.8, 2.5)
        data.loc[idx, 'doctor_fees'] *= np.random.uniform(1.5, 2.0)
    
    # 2. Under-billing insurance (4% of records)
    underbill_indices = np.random.choice(n_records, size=int(n_records * 0.04), replace=False)
    for idx in underbill_indices:
        if data.loc[idx, 'insurance_type'] != 'Self-Pay':
            # Insurance should cover more but doesn't due to billing error
            data.loc[idx, 'insurance_coverage'] *= 0.6
            data.loc[idx, 'patient_payment'] += data.loc[idx, 'insurance_coverage'] * 0.4
    
    # 3. Missed medication charges (2% of records)
    missed_med_indices = np.random.choice(n_records, size=int(n_records * 0.02), replace=False)
    for idx in missed_med_indices:
        data.loc[idx, 'medication_cost'] = 0  # Medication not charged
    
    # 4. Duplicate facility fees (2% of records)
    duplicate_facility_indices = np.random.choice(n_records, size=int(n_records * 0.02), replace=False)
    for idx in duplicate_facility_indices:
        data.loc[idx, 'facility_fees'] *= 2

def save_datasets():
    """Generate and save all sample datasets"""
    print("Generating sample datasets...")
    
    # Generate datasets
    telecom_data = generate_telecom_data()
    banking_data = generate_banking_data()
    healthcare_data = generate_healthcare_data()
    
    # Save as CSV files
    telecom_data.to_csv('sample_data/telecom_sample.csv', index=False)
    banking_data.to_csv('sample_data/banking_sample.csv', index=False)
    healthcare_data.to_csv('sample_data/healthcare_sample.csv', index=False)
    
    # Save as JSON files (for API testing)
    telecom_data.to_json('sample_data/telecom_sample.json', orient='records', indent=2)
    banking_data.to_json('sample_data/banking_sample.json', orient='records', indent=2)
    healthcare_data.to_json('sample_data/healthcare_sample.json', orient='records', indent=2)
    
    # Generate summary statistics
    summary = {
        'telecom': {
            'records': len(telecom_data),
            'total_revenue': float(telecom_data['monthly_revenue'].sum()),
            'avg_billing': float(telecom_data['billing_amount'].mean()),
            'potential_leakages': int(len(telecom_data) * 0.14)  # Approximate leakage percentage
        },
        'banking': {
            'records': len(banking_data),
            'total_balance': float(banking_data['account_balance'].sum()),
            'avg_fees': float(banking_data['fee_amount'].mean()),
            'potential_leakages': int(len(banking_data) * 0.11)
        },
        'healthcare': {
            'records': len(healthcare_data),
            'total_procedures': float(healthcare_data['procedure_cost'].sum()),
            'avg_patient_payment': float(healthcare_data['patient_payment'].mean()),
            'potential_leakages': int(len(healthcare_data) * 0.11)
        }
    }
    
    with open('sample_data/summary.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    print("Sample datasets generated successfully!")
    print(f"Telecom: {summary['telecom']['records']} records")
    print(f"Banking: {summary['banking']['records']} records")
    print(f"Healthcare: {summary['healthcare']['records']} records")

if __name__ == '__main__':
    import os
    os.makedirs('sample_data', exist_ok=True)
    save_datasets()