
from database import connect_to_mongodb

client = connect_to_mongodb()

try:
    db = client["AgentWeatherDB"]
    collection = db["hourly_observations"]

    total_records = collection.count_documents({})

    print("\nMongoDB Data Verification")
    print("-------------------------")
    print(f"Total records: {total_records}")

    latest_record = collection.find_one(
        {},
        sort=[("timestamp", -1)]
    )

    if latest_record:
        print(f"City: {latest_record['city']}")
        print(f"Temperature: {latest_record['temperature']} °C")
        print(f"Humidity: {latest_record['humidity']}%")
        print(f"AQI: {latest_record['aqi']}")
        print("Data verification successful!")
    else:
        print("No records found.")

finally:
    client.close()
