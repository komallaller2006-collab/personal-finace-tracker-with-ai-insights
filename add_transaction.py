import csv
import os
import datetime
import database
def dict_from_row(row):
    if row is None:
        return {}
    if hasattr(row, "keys"):
        # normalize keys to lowercase for consistent access
        return {str(key).lower(): row[key] for key in row.keys()}
    return dict(row)


class TransactionManager:
    def __init__(self, csv_path=None, db_path=None):
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        if csv_path is None:
            csv_path = os.path.join(project_root, "data", "transaction.csv")
        if db_path is None:
            db_path = os.path.join(project_root, "data", "finance.db")

        self.csv_path = os.path.abspath(csv_path)
        self.db_manager = database.DatabaseManager(db_path)
        os.makedirs(os.path.dirname(self.csv_path) or ".", exist_ok=True)
        self._init_csv()
        self._seed_csv_data()

    def _init_csv(self):
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Date', 'Type', 'Category', 'Amount', 'Description'])
        elif os.path.getsize(self.csv_path) == 0:
            with open(self.csv_path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Date', 'Type', 'Category', 'Amount', 'Description'])

    def _seed_csv_data(self):
        if self.db_manager.get_all_transactions():
            return
        if os.path.exists(self.csv_path):
            self.import_from_csv(self.csv_path)
    def add_transaction(self,date,trans_type,category,amount,description):
        try:
            if not self._validate_date(date):
                print("invalid date format. Use YYYY-MM-DD")
                return False
            normalized_type = str(trans_type).strip().lower()
            if normalized_type not in ["income","expense"]:
                print("Type must be 'Income' or 'Expense'")
                return False
            amount = float(amount)
            if amount<=0:
                print("Amount must be positive")
                return False
            trans_id=self.db_manager.add_transaction(date,normalized_type,category,amount,description)
            if trans_id:
                with open(self.csv_path,'a',newline='') as f:
                    writer=csv.writer(f)
                    writer.writerow([date, normalized_type.title(), category, amount, description])
                return True
            return False
        except  Exception as e:
            print(f"Error:{e}")
    def get_all_transactions(self):
            transactions= self.db_manager.get_all_transactions()
            normalized = []
            for row in transactions:
                record = dict_from_row(row)
                if 'type' in record:
                    record['type'] = str(record['type']).lower()
                normalized.append(record)
            return normalized
    def filter_by_date_range(self,start_date,end_date):
            try:
                if not self._validate_date(start_date) or not self._validate_date(end_date):
                    print("Invalid date format")
                    return []
                transactions=self.db_manager.get_transactions_by_date_range(start_date,end_date)
                return [dict_from_row(row)for row in transactions]
            except Exception as e:
                print(f"Error:{e}")
    def filter_by_category(self,category):
            transactions=self.db_manager.get_transactions_by_category(category)
            return[dict_from_row(row)for row in transactions]
    def filter_by_type(self,trans_type):
            normalized_type = str(trans_type).strip().lower()
            if normalized_type not in ["income","expense"]:
                print("type must be 'Income' or 'Expense'")
                return[]
            transactions=self.db_manager.get_transactions_by_type(normalized_type)
            return[dict_from_row(row)for row in transactions]
    def edit_transactions(self,trans_id,date,trans_type,category,amount,description):
            if not self._validate_date(date):
                print("Invalid date format")
                return False
            return self.db_manager.update_transaction(trans_id,date,trans_type,category,amount,description)
    def delete_transaction(self,trans_id):
            return self.db_manager.delete_transaction(trans_id)
    def export_to_csv(self,export_path):
        try:
            export_dir = os.path.dirname(export_path)
            if export_dir:
                os.makedirs(export_dir, exist_ok=True)
            transactions=self.get_all_transactions()
            with open(export_path,'w',newline='')as f:
                if transactions:
                    writer=csv.DictWriter(f,fieldnames=transactions[0].keys())
                    writer.writeheader()
                    writer.writerows(transactions)
                return export_path
        except Exception as e:
            print(f"Error exporting:{e}")
            return None
    def import_from_csv(self,import_path):
        try:
            count = 0
            with open(import_path, 'r', newline='') as f:
                reader = csv.DictReader(f)
                if reader.fieldnames is None:
                    return 0

                for row in reader:
                    if not row or not any((value or '').strip() for value in row.values()):
                        continue

                    date = (row.get('Date') or row.get('date') or '').strip()
                    category = (row.get('Category') or row.get('category') or '').strip()
                    amount_raw = (row.get('Amount') or row.get('amount') or '').strip()
                    trans_type = (row.get('Type') or row.get('type') or '').strip().capitalize()
                    payment_mode = (row.get('payment_mode') or '').strip()
                    city = (row.get('city') or '').strip()
                    description = (
                        row.get('Description')
                        or city
                        or payment_mode
                        or row.get('Transaction_ID')
                        or ''
                    ).strip()

                    # Handle the project CSV layout where the actual values are ordered as:
                    # Transaction_ID, Date, Category, Type, Amount, Payment_Mode, City
                    # but the header names were stored as: Transaction_ID,Date,Category,amount,payment_mode,type,city
                    if not date and row.get('date') is None:
                        date = (row.get('Date') or row.get('date') or '').strip()

                    if not category:
                        category = (row.get('Category') or row.get('category') or '').strip()

                    if (trans_type not in ['Income', 'Expense'] and amount_raw.lower() in ['income', 'expense']):
                        trans_type = amount_raw.capitalize()
                        amount_raw = payment_mode
                        description = city or trans_type or description

                    if not date or not category:
                        continue

                    if trans_type not in ['Income', 'Expense']:
                        trans_type = 'Expense' if str(amount_raw).startswith('-') else 'Income'

                    try:
                        amount = float(str(amount_raw).replace(',', '').replace('$', '').strip())
                    except (TypeError, ValueError):
                        alt_amount = payment_mode or row.get('payment_mode') or '0'
                        try:
                            amount = float(str(alt_amount).replace(',', '').replace('$', '').strip())
                        except (TypeError, ValueError):
                            continue

                    if self.add_transaction(date, trans_type, category, amount, description):
                        count += 1

            print(f"imported {count} transactions")
            return count
        except Exception as e:
            print(f"error in importing:{e}")
            return 0
    def get_summary(self):
        transactions=self.get_all_transactions()
        income=sum(float(t['amount']) for t in transactions if str(t.get('type','')).lower()== 'income')
        expenses=sum(float(t['amount']) for t in transactions if str(t.get('type','')).lower()== 'expense')
        return{
            'total_transactions':len(transactions),
            'total_income':income,
            'total_expenses':expenses,
            'net_savings':income-expenses,
            'categories':set(t.get('category') for t in transactions)
        }

    def get_transactions(self):
        """Alias for get_all_transactions (used by prediction.py's FinancialAnalyzer)"""
        return self.get_all_transactions()
    @staticmethod
    def _validate_date(date_str):
        try:
            datetime.datetime.strptime(date_str,"%Y-%m-%d")
            return  True
        except ValueError:
            return False