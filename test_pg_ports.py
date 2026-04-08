import psycopg2

ports = [5432, 5433, 5434, 5435, 5436]

for port in ports:
    try:
        conn = psycopg2.connect(
            dbname="postgres", # Use postgres db since we don't know if peblo_db exists yet
            user="postgres", 
            password="@Sohel786",
            host="localhost",
            port=port
        )
        print(f"SUCCESS: Connected to port {port} with password 'Sohel9844'")
        conn.close()
    except Exception as e:
        print(f"FAILED on port {port}: {e}")
