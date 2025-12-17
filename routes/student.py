from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import HTMLResponse
from database import students_collection
from utils.face_utils import generate_face_encoding
import base64
from datetime import datetime
import os

router = APIRouter(prefix="/students", tags=["Students"])

@router.get("/register", response_class=HTMLResponse)
async def register_form():
    """Serve the registration form for GET requests"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Register New Student</title>
        <style>
            body { font-family: Arial; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                   min-height: 100vh; display: flex; justify-content: center; align-items: center; }
            .container { background: white; padding: 40px; border-radius: 20px; max-width: 500px;
                        box-shadow: 0 20px 60px rgba(0,0,0,0.3); }
            h1 { color: #333; margin-bottom: 30px; }
            input, button { width: 100%; padding: 12px; margin: 10px 0; border: 1px solid #ddd;
                           border-radius: 5px; font-size: 1em; box-sizing: border-box; }
            button { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;
                    cursor: pointer; border: none; }
            button:hover { opacity: 0.9; }
            a { color: #667eea; text-decoration: none; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Register New Student</h1>
            <form action="/students/register" method="POST" enctype="multipart/form-data">
                <input type="text" name="name" placeholder="Student Name" required>
                <input type="text" name="roll_number" placeholder="Roll Number" required>
                <input type="file" name="photo" accept="image/*" required>
                <button type="submit">Register</button>
            </form>
            <p style="margin-top: 20px;"><a href="/">← Back to Home</a></p>
        </div>
    </body>
    </html>
    """
    return html_content

@router.post("/register")
async def register_student(
    name: str = Form(...),
    roll_number: str = Form(...),
    photo: UploadFile = File(...)
):
    
    existing = await students_collection.find_one({"roll_number": roll_number})
    if existing:
        raise HTTPException(status_code=400, detail="Student with this roll number already exists")
    
    upload_dir = "static/uploads"
    os.makedirs(upload_dir, exist_ok=True)
    image_path = f"{upload_dir}/{roll_number}.jpg"

    with open(image_path, "wb") as buffer:
        content = await photo.read()
        buffer.write(content)

    try:
        face_encoding = generate_face_encoding(image_path)
    except Exception as e:
        os.remove(image_path)
        raise HTTPException(status_code=400, detail=str(e))
    

    student_data = {
        "name": name,
        "roll_number": roll_number,
        "photo": image_path,
        "face_encoding": face_encoding,
        "created_at": datetime.now()

    }

    result = await students_collection.insert_one(student_data)

    return {"message": "Student registered successfully", "roll_number": roll_number,"name": name}

@router.get("/{roll_number}")
async def get_student(roll_number: str):
    student = await students_collection.find_one({"roll_number": roll_number}, {"_id": 0, "face_encoding": 0})
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student