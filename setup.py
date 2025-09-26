"""
Setup script for Bank Data Analyst Assistant
Initializes the database and ensures everything is ready
"""

from models import create_tables, get_session
from data_generator import BankDataGenerator
from query_executor import QueryExecutor
import os

def setup_system():
    """Setup the entire system"""
    print("🏦 Bank Data Analyst Assistant - Setup")
    print("=" * 40)
    
    try:
        # Check environment variables
        if not os.environ.get('DATABASE_URL'):
            print("❌ DATABASE_URL environment variable not found")
            return False
        
        print("✅ Database connection configured")
        
        # Create tables
        print("📋 Creating database tables...")
        engine = create_tables()
        print("✅ Database tables created successfully")
        
        # Check if data exists
        session = get_session()
        try:
            from models import Client
            client_count = session.query(Client).count()
            
            if client_count == 0:
                print("📊 Generating mock data (this may take a few minutes)...")
                generator = BankDataGenerator()
                generator.generate_all_data()
            else:
                print(f"✅ Database already contains {client_count:,} clients")
        finally:
            session.close()
        
        # Test query execution
        print("🔍 Testing query execution...")
        executor = QueryExecutor()
        stats = executor.get_table_stats()
        print("✅ Query execution test successful")
        
        print("\n🎉 Setup completed successfully!")
        print("Database Statistics:")
        for table, count in stats.items():
            if isinstance(count, int):
                print(f"  • {table.capitalize()}: {count:,} records")
        
        return True
        
    except Exception as e:
        print(f"❌ Setup failed: {str(e)}")
        return False

if __name__ == "__main__":
    success = setup_system()
    exit(0 if success else 1)