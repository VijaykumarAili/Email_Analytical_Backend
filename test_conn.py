import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()
url = os.getenv("DATABASE_URL")

print(f"Testing connection to: {url}")

try:
    # Create the engine
    engine = create_engine(url)
    
    # Try to connect and execute a simple query
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("✅ Success! Python can talk to the DB.")
        print(f"Database response: {result.fetchone()[0]}")
except Exception as e:
    print(f"❌ Failed: {e}")