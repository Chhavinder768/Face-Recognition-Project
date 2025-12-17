from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
import os


MONGODB_URL = "mongodb://localhost:27017"
DATABASE_NAME ="AttendanceDB"

client= AsyncIOMotorClient(MONGODB_URL)
database=client[DATABASE_NAME]

students_collection=database.get_collection("students")
attendance_collection=database.get_collection("attendance_records")

sync_client = MongoClient(MONGODB_URL)
sync_database = sync_client[DATABASE_NAME]