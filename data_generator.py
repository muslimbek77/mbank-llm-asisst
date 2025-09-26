import os
import random
from datetime import datetime, timedelta
from decimal import Decimal
from faker import Faker
from sqlalchemy.orm import sessionmaker
from models import Client, Account, Transaction, create_tables, get_database_engine

class BankDataGenerator:
    def __init__(self):
        self.fake = Faker(['en_US', 'uz_UZ'])  # English and Uzbek locales
        self.regions = [
            'Toshkent shahri', 'Toshkent viloyati', 'Andijon', 'Buxoro', 'Jizzax',
            'Qashqadaryo', 'Navoi', 'Namangan', 'Samarqand', 'Surxondaryo',
            'Sirdaryo', 'Farg\'ona', 'Xorazm', 'Qoraqalpog\'iston'
        ]
        self.transaction_types = ['deposit', 'withdrawal', 'transfer', 'payment']
        self.account_types = ['checking', 'savings', 'credit']
        
    def generate_clients(self, session, num_clients=100000):
        """Generate client records"""
        print(f"Generating {num_clients} clients...")
        
        clients = []
        for i in range(num_clients):
            client = Client(
                name=self.fake.name(),
                birth_date=self.fake.date_of_birth(minimum_age=18, maximum_age=80),
                region=random.choice(self.regions)
            )
            clients.append(client)
            
            # Bulk insert every 1000 records
            if len(clients) >= 1000:
                session.bulk_save_objects(clients)
                session.commit()
                clients = []
                print(f"Inserted {i+1} clients...")
        
        # Insert remaining clients
        if clients:
            session.bulk_save_objects(clients)
            session.commit()
        
        print(f"✓ Generated {num_clients} clients")
        
    def generate_accounts(self, session, num_accounts=200000):
        """Generate account records"""
        print(f"Generating {num_accounts} accounts...")
        
        # Get all client IDs
        client_ids = [id[0] for id in session.query(Client.id).all()]
        
        accounts = []
        for i in range(num_accounts):
            account = Account(
                client_id=random.choice(client_ids),
                balance=Decimal(str(round(random.uniform(100, 50000), 2))),
                open_date=self.fake.date_between(start_date='-5y', end_date='today'),
                account_type=random.choice(self.account_types)
            )
            accounts.append(account)
            
            # Bulk insert every 1000 records
            if len(accounts) >= 1000:
                session.bulk_save_objects(accounts)
                session.commit()
                accounts = []
                print(f"Inserted {i+1} accounts...")
        
        # Insert remaining accounts
        if accounts:
            session.bulk_save_objects(accounts)
            session.commit()
        
        print(f"✓ Generated {num_accounts} accounts")
        
    def generate_transactions(self, session, num_transactions=1000000):
        """Generate transaction records"""
        print(f"Generating {num_transactions} transactions...")
        
        # Get all account IDs
        account_ids = [id[0] for id in session.query(Account.id).all()]
        
        transactions = []
        for i in range(num_transactions):
            transaction = Transaction(
                account_id=random.choice(account_ids),
                amount=Decimal(str(round(random.uniform(-5000, 5000), 2))),
                date=self.fake.date_time_between(start_date='-2y', end_date='now'),
                type=random.choice(self.transaction_types),
                description=self.fake.sentence(nb_words=6)
            )
            transactions.append(transaction)
            
            # Bulk insert every 1000 records
            if len(transactions) >= 1000:
                session.bulk_save_objects(transactions)
                session.commit()
                transactions = []
                if (i + 1) % 10000 == 0:
                    print(f"Inserted {i+1} transactions...")
        
        # Insert remaining transactions
        if transactions:
            session.bulk_save_objects(transactions)
            session.commit()
        
        print(f"✓ Generated {num_transactions} transactions")
    
    def generate_all_data(self, force_regenerate=False):
        """Generate all mock data for the bank system"""
        print("Starting data generation for bank system...")
        
        # Create tables
        engine = create_tables()
        Session = sessionmaker(bind=engine)
        session = Session()
        
        try:
            # Check if we need to generate more data
            client_count = session.query(Client).count()
            account_count = session.query(Account).count()
            transaction_count = session.query(Transaction).count()
            
            print(f"Current database state:")
            print(f"- Clients: {client_count:,}")
            print(f"- Accounts: {account_count:,}")
            print(f"- Transactions: {transaction_count:,}")
            
            # Generate 1M clients if needed
            if client_count < 1000000 or force_regenerate:
                if force_regenerate and client_count > 0:
                    print("Force regenerating - clearing existing data...")
                    session.query(Transaction).delete()
                    session.query(Account).delete()
                    session.query(Client).delete()
                    session.commit()
                
                remaining_clients = 1000000 - session.query(Client).count()
                if remaining_clients > 0:
                    self.generate_clients(session, remaining_clients)
            
            # Generate accounts (aim for 1.5M total accounts)
            current_account_count = session.query(Account).count()
            target_accounts = 1500000
            if current_account_count < target_accounts:
                remaining_accounts = target_accounts - current_account_count
                self.generate_accounts(session, remaining_accounts)
            
            # Generate transactions (aim for 2M total transactions)
            current_transaction_count = session.query(Transaction).count()
            target_transactions = 2000000
            if current_transaction_count < target_transactions:
                remaining_transactions = target_transactions - current_transaction_count
                self.generate_transactions(session, remaining_transactions)
            
            print("\n✅ Data generation completed successfully!")
            final_stats = {
                'clients': session.query(Client).count(),
                'accounts': session.query(Account).count(),
                'transactions': session.query(Transaction).count()
            }
            total_records = sum(final_stats.values())
            
            print("Final database statistics:")
            print(f"- Clients: {final_stats['clients']:,}")
            print(f"- Accounts: {final_stats['accounts']:,}")
            print(f"- Transactions: {final_stats['transactions']:,}")
            print(f"- Total Records: {total_records:,}")
            
            if total_records >= 3000000:
                print("✅ Target of 3M+ total records achieved!")
            else:
                print(f"⚠️  Need {3000000 - total_records:,} more records to reach 3M target")
            
        except Exception as e:
            print(f"❌ Error during data generation: {e}")
            session.rollback()
        finally:
            session.close()

if __name__ == "__main__":
    generator = BankDataGenerator()
    generator.generate_all_data()