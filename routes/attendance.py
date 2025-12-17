from fastapi import APIRouter, UploadFile, File, HTTPException
from database import attendance_collection, students_collection
from utils.face_utils import generate_face_encoding, compare_faces
from datetime import datetime
import os


router = APIRouter(prefix="/attendance", tags=["Attendance"])

@router.post("/mark")
async def mark_attendance(photo: UploadFile = File(...)):
    upload_dir = "static/attendance_photos"
    os.makedirs(upload_dir, exist_ok=True)
    image_path = f"{upload_dir}/{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"

    with open(image_path, "wb") as buffer:
        content = await photo.read()
        buffer.write(content)

    try:
        face_encoding = generate_face_encoding(image_path)
    except Exception as e:
        os.remove(image_path)
        raise HTTPException(status_code=400, detail=str(e))
    
    finally:
        if os.path.exists(image_path):
            os.remove(image_path)


    students = await students_collection.find().to_list(length=None)
    
    if not students:
        raise HTTPException(status_code=404, detail="No registered students found") 
    
    known_encodings = [s["face_encoding"] for s in students]
    match_found, match_index = compare_faces(known_encodings, face_encoding)

    if not match_found:
        raise HTTPException(status_code=404, detail="No matching student found")
    
    matched_student = students[match_index]
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    existing_record = await attendance_collection.find_one({
        "student_roll_number": matched_student["roll_number"],
        "timestamp": {"$gte": today_start}
    })

    if existing_record:
        return {
            "message": "Attendance already marked for today",
            "student_roll_number": matched_student["roll_number"],
            "student_name": matched_student["name"]
        }


    attendance_record = {
        "student_roll_number": matched_student["roll_number"],
        "timestamp": datetime.now(),
        "name": matched_student["name"],
        "photo": image_path
    }

    await attendance_collection.insert_one(attendance_record)

    return {
        "message": "Attendance marked successfully",
        "student_roll_number": matched_student["roll_number"],
        "student_name": matched_student["name"],
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }



@router.get("/{roll_number}")
async def get_attendance(roll_number: str):
    records = await attendance_collection.find({"student_roll_number": roll_number}, {"_id": 0}).sort("timestamp", -1 ).to_list(length=100)
    
    for record in records:
        record["timestamp"] = record["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        record["_id"] = str(record["_id"])

    return {"attendance_records": records, "student_roll_number": roll_number}