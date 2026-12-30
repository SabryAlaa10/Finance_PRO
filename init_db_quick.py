"""
Quick database initialization script
"""
import os
import sys

from sqlalchemy import create_engine, text

if not os.environ.get('DATABASE_URL'):
    sys.exit("❌ Set the DATABASE_URL environment variable first.")

# Create engine
engine = create_engine(os.environ['DATABASE_URL'])

print("=" * 60)
print("Creating database tables...")
print("=" * 60)

try:
    with engine.connect() as conn:
        # Create users table
        print("\n1. Creating users table...")
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        print("✅ Users table created")
        
        # Create transactions table
        print("\n2. Creating transactions table...")
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS transactions (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                date DATE NOT NULL,
                type VARCHAR(50) NOT NULL,
                category VARCHAR(100),
                source VARCHAR(100),
                amount DECIMAL(15, 2) NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        print("✅ Transactions table created")
        
        # Create index
        print("\n3. Creating index...")
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_transactions_user_date 
            ON transactions(user_id, date)
        """))
        print("✅ Index created")
        
        # Transactions reference user_id 1. This row only owns them: "!" is not a
        # valid hash, so nobody can sign in with it.
        conn.execute(text("""
            INSERT INTO users (username, password) VALUES ('owner', '!')
            ON CONFLICT (username) DO NOTHING
        """))
        
        conn.commit()
        print("\n" + "=" * 60)
        print("✅ Database initialized successfully!")
        print("=" * 60)
        print("\nSet auth.username / auth.password in Streamlit secrets to log in.")

except Exception as e:
    print(f"\n❌ Error: {e}")
