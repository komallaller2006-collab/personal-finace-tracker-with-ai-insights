"""
Utility Functions
Helper functions for data formatting, validation, and display (Indian Financial Context)
"""

import os
from datetime import datetime
from tabulate import tabulate


def format_currency(amount, symbol="Rs. "):
    """
    Format amount as Indian Rupee currency string with Indian numbering format:
    e.g. 150000 -> Rs. 1,50,000.00
    """
    if amount is None:
        return f"{symbol}0.00"
    try:
        val = float(amount)
        is_negative = val < 0
        val = abs(val)
        
        parts = f"{val:.2f}".split(".")
        integer_part = parts[0]
        decimal_part = parts[1]
        
        if len(integer_part) > 3:
            last_three = integer_part[-3:]
            remaining = integer_part[:-3]
            groups = []
            while remaining:
                groups.append(remaining[-2:])
                remaining = remaining[:-2]
            groups.reverse()
            formatted_int = ",".join(groups) + "," + last_three
        else:
            formatted_int = integer_part
            
        sign = "-" if is_negative else ""
        return f"{sign}{symbol}{formatted_int}.{decimal_part}"
    except (ValueError, TypeError):
        return f"{symbol}0.00"


def format_inr(amount):
    """Convenience alias for format_currency with Rs."""
    return format_currency(amount, symbol="Rs. ")


def format_date(date_str):
    """Format date string"""
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        return date_obj.strftime("%d-%b-%Y")
    except:
        return date_str


def format_transactions_table(transactions):
    """
    Format transactions as nicely formatted table
    
    Args:
        transactions (list): List of transaction dictionaries
    
    Returns:
        str: Formatted table string
    """
    if not transactions:
        return "No transactions found"
    
    table_data = []
    for trans in transactions:
        table_data.append([
            trans.get('date', ''),
            trans.get('type', ''),
            trans.get('category', ''),
            format_currency(trans.get('amount', 0)),
            trans.get('description', '')[:30]  # Truncate long descriptions
        ])
    
    headers = ['Date', 'Type', 'Category', 'Amount (INR)', 'Description']
    return tabulate(table_data, headers=headers, tablefmt='grid')


def ensure_directory(directory):
    """Ensure directory exists"""
    os.makedirs(directory, exist_ok=True)


def get_file_size(filepath):
    """Get file size in bytes"""
    if os.path.exists(filepath):
        return os.path.getsize(filepath)
    return 0


def validate_amount(amount):
    """Validate numeric amount"""
    try:
        value = float(amount)
        return value > 0
    except (ValueError, TypeError):
        return False


def categorize_transaction(description):
    """
    Suggest category based on description (Indian Context)
    
    Args:
        description (str): Transaction description
    
    Returns:
        str: Suggested category
    """
    description = description.lower()
    
    categories = {
        'Food & Dining': ['food', 'restaurant', 'cafe', 'lunch', 'dinner', 'breakfast', 'grocery', 'swiggy', 'zomato', 'kirana', 'blinkit', 'zepto', 'instamart', 'dhaba', 'chai', 'coffee'],
        'Travel & Commute': ['travel', 'bus', 'taxi', 'uber', 'ola', 'auto', 'fuel', 'petrol', 'diesel', 'train', 'flight', 'irctc', 'metro', 'rapido', 'fastag', 'toll'],
        'Shopping': ['shopping', 'clothes', 'shoes', 'dress', 'mall', 'store', 'shop', 'amazon', 'flipkart', 'myntra', 'meesho', 'ajio', 'nykaa'],
        'Bills & Utilities': ['electricity', 'water', 'phone', 'internet', 'utility', 'bill', 'bescom', 'mseb', 'tneb', 'wifi', 'jio', 'airtel', 'vi', 'gas', 'cylinder', 'dth', 'recharge'],
        'Entertainment': ['movie', 'entertainment', 'game', 'music', 'cinema', 'concert', 'netflix', 'prime', 'hotstar', 'bookmyshow', 'spotify', 'youtube'],
        'Healthcare': ['medical', 'doctor', 'pharmacy', 'health', 'medicine', 'hospital', 'apollo', 'pharmeasy', '1mg', 'clinic', 'dentist', 'lab'],
        'Rent & Housing': ['rent', 'maintenance', 'society', 'maid', 'cook', 'flat', 'house'],
        'Education': ['fee', 'tuition', 'coaching', 'school', 'college', 'course', 'udemy', 'coursera', 'books', 'exam'],
        'Investments & EMI': ['emi', 'sip', 'mutual fund', 'stocks', 'zerodha', 'groww', 'upstox', 'fd', 'rd', 'ppf', 'lic', 'insurance', 'loan'],
        'Salary & Income': ['salary', 'stipend', 'income', 'wage', 'bonus', 'freelance', 'dividend', 'interest', 'cashback', 'upi received']
    }
    
    for category, keywords in categories.items():
        for keyword in keywords:
            if keyword in description:
                return category
    
    return 'Other'


def get_date_range_label(start_date, end_date):
    """Get human-readable date range label"""
    start = format_date(start_date)
    end = format_date(end_date)
    return f"From {start} to {end}"


def calculate_percentage_change(old_value, new_value):
    """Calculate percentage change between two values"""
    if old_value == 0:
        return 0 if new_value == 0 else 100
    return ((new_value - old_value) / abs(old_value)) * 100


def get_pretty_number(number):
    """Format number in a pretty way"""
    if number >= 1_000_000:
        return f"{number / 1_000_000:.2f}M"
    elif number >= 1_000:
        return f"{number / 1_000:.2f}K"
    else:
        return f"{number:.2f}"


def print_section_header(title):
    """Print a formatted section header"""
    print("\n" + "="*60)
    print(f"  {title.upper()}")
    print("="*60)


def print_subsection_header(title):
    """Print a formatted subsection header"""
    print(f"\n{title}")
    print("-" * 40)


def colorize_amount(amount):
    """
    Add color coding to amounts (requires terminal support)
    
    Args:
        amount (float): Amount to colorize
    
    Returns:
        str: ANSI colored string
    """
    GREEN = '\033[92m'
    RED = '\033[91m'
    RESET = '\033[0m'
    
    if amount > 0:
        return f"{GREEN}${amount:,.2f}{RESET}"
    else:
        return f"{RED}${amount:,.2f}{RESET}"
