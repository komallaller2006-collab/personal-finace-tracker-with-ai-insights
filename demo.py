"""
Utility Functions
Helper functions for data formatting, validation, and display
"""

import os
from datetime import datetime
from tabulate import tabulate


def format_currency(amount, symbol="Rs. "):
    """Format amount as Indian Rupee string"""
    if amount is None:
        return f"{symbol}0.00"
    try:
        val = float(amount)
        is_negative = val < 0
        val = abs(val)
        parts = f"{val:.2f}".split(".")
        integer_part, decimal_part = parts[0], parts[1]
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
    
    headers = ['Date', 'Type', 'Category', 'Amount', 'Description']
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
    Suggest category based on description
    
    Args:
        description (str): Transaction description
    
    Returns:
        str: Suggested category
    """
    description = description.lower()
    
    categories = {
        'Food': ['food', 'restaurant', 'cafe', 'lunch', 'dinner', 'breakfast', 'grocery', 'restaurant'],
        'Travel': ['travel', 'bus', 'taxi', 'uber', 'auto', 'fuel', 'petrol', 'train', 'flight'],
        'Shopping': ['shopping', 'clothes', 'shoes', 'dress', 'mall', 'store', 'shop'],
        'Utilities': ['electricity', 'water', 'phone', 'internet', 'utility', 'bill'],
        'Entertainment': ['movie', 'entertainment', 'game', 'music', 'cinema', 'concert'],
        'Health': ['medical', 'doctor', 'pharmacy', 'health', 'medicine', 'hospital'],
        'Salary': ['salary', 'stipend', 'income', 'wage', 'bonus']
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
    
    if amount >= 0:
        return f"{GREEN}{format_currency(amount)}{RESET}"
    else:
        return f"{RED}{format_currency(amount)}{RESET}"


def truncate_string(string, length=50):
    """Truncate string to specified length"""
    if len(string) > length:
        return string[:length-3] + "..."
    return string


def parse_transaction_input(user_input):
    """
    Parse transaction input string
    Format: "Type Category Amount Description"
    Example: "Expense Food 250 Lunch at restaurant"
    
    Returns:
        tuple: (type, category, amount, description) or None if invalid
    """
    parts = user_input.split(' ', 3)
    
    if len(parts) < 3:
        return None
    
    try:
        trans_type = parts[0].capitalize()
        category = parts[1].capitalize()
        amount = float(parts[2])
        description = parts[3] if len(parts) > 3 else f"{category} transaction"
        
        if trans_type not in ["Income", "Expense"]:
            return None
        
        if amount <= 0:
            return None
        
        return (trans_type, category, amount, description)
    
    except ValueError:
        return None


def generate_summary_report(analyzer):
    """Generate a text summary report"""
    report = []
    report.append("\n" + "="*60)
    report.append("FINANCIAL SUMMARY REPORT")
    report.append("="*60)
    
    report.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"\nTotal Income:      {format_currency(analyzer.total_income())}")
    report.append(f"Total Expenses:    {format_currency(analyzer.total_expenses())}")
    report.append(f"Net Savings:       {format_currency(analyzer.monthly_savings())}")
    report.append(f"Savings Rate:      {analyzer.savings_percentage():.2f}%")
    
    report.append(f"\nStatistical Metrics (Expenses):")
    report.append(f"  Mean:             {format_currency(analyzer.mean_expense())}")
    report.append(f"  Median:           {format_currency(analyzer.median_expense())}")
    report.append(f"  Std Deviation:    {format_currency(analyzer.std_expense())}")
    report.append(f"  Min:              {format_currency(analyzer.min_expense())}")
    report.append(f"  Max:              {format_currency(analyzer.max_expense())}")
    
    report.append(f"\nCategory Breakdown:")
    category_spending = analyzer.category_wise_spending()
    for category, amount in sorted(category_spending.items(), key=lambda x: x[1], reverse=True):
        percentage = (amount / analyzer.total_expenses()) * 100 if analyzer.total_expenses() > 0 else 0
        report.append(f"  {category:.<30} {format_currency(amount):>12} ({percentage:>5.1f}%)")
    
    report.append("\n" + "="*60)
    
    return "\n".join(report)