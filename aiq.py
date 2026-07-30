import sqlite3
import random
import time
from datetime import datetime

# --- Setup SQLite ---
conn = sqlite3.connect("air_quality.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS air_quality (
    timestamp TEXT,
    temperature REAL,
    humidity REAL,
    co2 REAL,
    co REAL,
    voc REAL,
    mold_index REAL,
    outlier INTEGER
)
""")
conn.commit()

# --- Simulation function ---
def generate_reading():
    # Normal ranges
    temp = random.uniform(18, 30)       # °C
    humidity = random.uniform(30, 70)   # %
    co2 = random.uniform(400, 1200)     # ppm
    co = random.uniform(0, 9)           # ppm
    voc = random.uniform(50, 500)       # ppb
    mold_index = random.uniform(0, 1)   # risk index (0–1)

    outlier = 0
    # Randomly inject outliers
    if random.random() < 0.05:  # 5% chance
        choice = random.choice(["temp", "humidity", "co2", "co", "voc", "mold"])
        if choice == "temp": temp = random.uniform(-10, 60)
        elif choice == "humidity": humidity = random.uniform(0, 100)
        elif choice == "co2": co2 = random.uniform(2000, 10000)
        elif choice == "co": co = random.uniform(20, 200)
        elif choice == "voc": voc = random.uniform(1000, 10000)
        elif choice == "mold": mold_index = random.uniform(2, 5)
        outlier = 1

    return {
        "timestamp": datetime.now().isoformat(),
        "temperature": temp,
        "humidity": humidity,
        "co2": co2,
        "co": co,
        "voc": voc,
        "mold_index": mold_index,
        "outlier": outlier
    }

# --- Streaming loop ---
try:
    while True:
        reading = generate_reading()
        cursor.execute("""
        INSERT INTO air_quality VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            reading["timestamp"],
            reading["temperature"],
            reading["humidity"],
            reading["co2"],
            reading["co"],
            reading["voc"],
            reading["mold_index"],
            reading["outlier"]
        ))
        conn.commit()

        print(reading)  # Show live data
        time.sleep(2)  # 2 seconds delay
except KeyboardInterrupt:
    print("Simulation stopped.")
    conn.close()
