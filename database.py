import sqlite3
import os
class DatabaseManager:
    def __init__(self, db_path=None):
        if db_path is None:
            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
            db_path = os.path.join(project_root, "data", "transactions.db")

        self.db_path = os.path.abspath(db_path)
        os.makedirs(os.path.dirname(self.db_path) or ".", exist_ok=True)
        self.conn=None
        self.init_database()
    def init_database(self):
        try:
            self.conn=sqlite3.connect(self.db_path)
            self.conn.row_factory=sqlite3.Row
            cursor=self.conn.cursor()
            cursor.execute("""CREATE TABLE IF NOT EXISTS transactions (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                date TEXT NOT NULL,
                                amount REAL NOT NULL,
                                category TEXT,
                                type TEXT,
                                description TEXT
                            )""")
            table_info = cursor.execute("PRAGMA table_info(transactions)").fetchall()
            columns = {row[1] for row in table_info}
            if 'description' not in columns:
                cursor.execute("ALTER TABLE transactions ADD COLUMN description TEXT")
            cursor.execute("""Create Index IF NOT EXISTS idx_transactions_date ON transactions(date)""")
            cursor.execute("""Create Index IF NOT EXISTS idx_transactions_category ON transactions(category)""")
            cursor.execute("""Create Index IF NOT EXISTS idx_transactions_type ON transactions(type)""")
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Error initializing database: {e}")
    def add_transaction(self,date,trans_type,category,amount,description):
        try:
            cursor=self.conn.cursor()
            cursor.execute("""INSERT INTO transactions (date, amount, category, type, description) VALUES (?, ?, ?, ?, ?)""",
                           (date, amount, category, str(trans_type).lower(), description or ''))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Error adding transaction: {e}")
            return None 
    def get_all_transactions(self):
        try:
            cursor=self.conn.cursor()
            cursor.execute("""SELECT * FROM transactions ORDER BY date DESC""")
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error retrieving transactions: {e}")
            return []
    def get_transactions_by_date_range(self,start_date,end_date):
        try:
            cursor=self.conn.cursor()
            cursor.execute("""SELECT * FROM transactions WHERE date BETWEEN ? AND ? ORDER BY date DESC""",
                           (start_date,end_date))
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error retrieving transactions by date range: {e}")
            return []
    def get_transactions_by_category(self,category):
        try:
            cursor=self.conn.cursor()
            cursor.execute("""SELECT * FROM transactions WHERE category=? ORDER BY date DESC""",(category,))
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error retrieving transactions by category: {e}")
            return []
    def get_transactions_by_type(self,trans_type):
        try:
            cursor=self.conn.cursor()
            cursor.execute("""SELECT * FROM transactions WHERE type=? ORDER BY date DESC""",(trans_type,))
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error retrieving transactions by type: {e}")
            return []
    def update_transaction(self,trans_id,date,trans_type,category,amount,description):
        try:
            cursor=self.conn.cursor()
            cursor.execute("""UPDATE transactions SET date=?, amount=?, category=?, type=?, description=? WHERE id=?""",
                           (date, amount, category, trans_type, description or '', trans_id))
            self.conn.commit()
            return cursor.rowcount>0
        except sqlite3.Error as e:
            print(f"Error updating transaction: {e}")
            return False
    def delete_transaction(self,trans_id):      
        try:
                cursor=self.conn.cursor()
                cursor.execute("""DELETE FROM transactions WHERE id=?""",(trans_id,))
                self.conn.commit()
                return cursor.rowcount>0
        except sqlite3.Error as e:
                print(f"Error deleting transaction: {e}")
                return False
    def close_connection(self):
        if self.conn:
            self.conn.close()