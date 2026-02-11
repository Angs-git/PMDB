# api/utils.py
import re
import pandas as pd
from datetime import datetime

def normalize_phone(phone):
    """
    Normalize phone numbers to +971XXXXXXXXX format
    Handles various input formats
    """
    if pd.isna(phone) or not phone:
        return None
    
    # Convert to string and remove all non-digits
    phone_str = str(phone).strip()
    digits = re.sub(r'\D', '', phone_str)
    
    # Remove leading zeros
    digits = digits.lstrip('0')
    
    # Add +971 if not present
    if digits.startswith('971'):
        return f"+{digits}"
    elif len(digits) == 9:  # Local UAE number
        return f"+971{digits}"
    elif len(digits) == 10 and digits.startswith('5'):  # 05X format
        return f"+971{digits[1:]}"
    
    return f"+{digits}" if digits else None


def normalize_email(email):
    """
    Clean and normalize email addresses
    """
    if pd.isna(email) or not email:
        return None
    
    email_str = str(email).strip().lower()
    
    # Basic email validation
    if '@' in email_str and '.' in email_str:
        return email_str
    
    return None


def normalize_date(date_value):
    """
    Normalize dates to YYYY-MM-DD format
    """
    if pd.isna(date_value) or not date_value:
        return None
    
    try:
        if isinstance(date_value, datetime):
            return date_value.date()
        
        # Try parsing common date formats
        for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%d-%m-%Y']:
            try:
                return datetime.strptime(str(date_value), fmt).date()
            except ValueError:
                continue
        
        return None
    except:
        return None


def detect_column_mapping(df):
    """
    Auto-detect column mappings based on actual column names in the files
    Returns suggested mapping dict
    """
    columns = df.columns.tolist()
    mapping = {}
    
    # Updated patterns based on your actual data
    patterns = {
        'name': [
            'name', 'owner name', 'customer', 'owner', 'purchaser', 
            'client', 'buyer'
        ],
        'phone': [
            'phone', 'mobile', 'contact', 'tel', 'number', 
            'secondary number', 'contact number'
        ],
        'email': [
            'email', 'e-mail', 'mail', 'email '  # Note the space variant
        ],
        'nationality': [
            'nationality', 'nation', 'country'
        ],
        'project': [
            'project', 'project name', 'project_name_en', 
            'master_project_en', 'tower', 'development', 'building'
        ],
        'unit': [
            'unit', 'unit number', 'land number', 'land_number',
            'parcel', 'parcel_id', 'apartment', 'villa', 'plot',
            'unit no', 'apt'
        ],
        'property_type': [
            'type', 'property type', 'property_type_en', 
            'land_type_en', 'unit type', 'property_sub_type_en'
        ],
        'registration_date': [
            'date', 'registration', 'purchase date', 'reg date'
        ],
    }
    
    for col in columns:
        col_lower = col.lower().strip()
        
        for field, keywords in patterns.items():
            if any(keyword in col_lower for keyword in keywords):
                if field not in mapping:  # Take first match
                    mapping[field] = col
                break
    
    return mapping


def find_duplicate_customer(phone, email, existing_customers):
    """
    Find duplicate customer based on phone or email
    Returns customer_id if found, None otherwise
    """
    for customer in existing_customers:
        if phone and customer['phone'] == phone:
            return customer['customer_id']
        if email and customer['email'] == email:
            return customer['customer_id']
    
    return None


def generate_customer_id(name, phone):
    """
    Generate unique customer ID
    Format: CUST-{first 3 letters of name}-{last 4 digits of phone}
    """
    name_part = re.sub(r'[^A-Z]', '', name.upper())[:3].ljust(3, 'X')
    phone_digits = re.sub(r'\D', '', str(phone))
    phone_part = phone_digits[-4:] if len(phone_digits) >= 4 else phone_digits.ljust(4, '0')
    
    return f"CUST-{name_part}-{phone_part}"