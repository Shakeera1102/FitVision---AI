# test_mongo.py

from pymongo import MongoClient
from dotenv import load_dotenv
import os
import certifi

load_dotenv()

try:
    client = MongoClient(
        os.getenv("MONGO_URI"),
        tls=True,
        tlsCAFile=certifi.where()
    )

    print("PINGING...")
    print(client.admin.command("ping"))

except Exception as e:
    print("FAILED")
    print(e)