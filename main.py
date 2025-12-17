from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import os
from pathlib import Path
from routes import student, attendance

# Get the directory of the current file
BASE_DIR = Path(__file__).parent

app = FastAPI(title="Face Recognition Attendance System")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

app.include_router(student.router)
app.include_router(attendance.router)

@app.get("/", response_class=HTMLResponse)
async def root():
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Face Recognition Attendance System</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                   background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                   min-height: 100vh; display: flex; justify-content: center; 
                   align-items: center; padding: 20px; }
            .container { background: white; border-radius: 20px; padding: 40px;
                         box-shadow: 0 20px 60px rgba(0,0,0,0.3); max-width: 600px; 
                         width: 100%; text-align: center; }
            h1 { color: #333; margin-bottom: 10px; font-size: 2.5em; }
            .subtitle { color: #666; margin-bottom: 40px; font-size: 1.1em; }
            .icon { font-size: 80px; margin-bottom: 30px; }
            .buttons { display: flex; gap: 20px; flex-direction: column; margin-top: 30px; }
            .btn { padding: 18px 40px; font-size: 1.2em; border: none; border-radius: 12px;
                   cursor: pointer; text-decoration: none; display: inline-block; 
                   transition: all 0.3s ease; font-weight: 600; text-transform: uppercase;
                   letter-spacing: 1px; }
            .btn-primary { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                          color: white; }
            .btn-primary:hover { transform: translateY(-3px);
                                box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4); }
            .btn-secondary { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
                            color: white; }
            .btn-secondary:hover { transform: translateY(-3px);
                                  box-shadow: 0 10px 25px rgba(245, 87, 108, 0.4); }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="icon">👤</div>
            <h1>Face Recognition</h1>
            <p class="subtitle">Attendance Management System</p>
            <div class="buttons">
                <a href="/students/register" class="btn btn-primary">📝 Register New Student</a>
                <a href="/attendance" class="btn btn-secondary">✅ Mark Attendance</a>
            </div>
        </div>
    </body>
    </html>
    """
    return html_content

@app.get("/attendance", response_class=HTMLResponse)
async def attendance_page():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Mark Attendance</title>
        <style>
            body { font-family: Arial; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                   min-height: 100vh; display: flex; justify-content: center; align-items: center;
                   padding: 20px; }
            .container { background: white; padding: 40px; border-radius: 20px; max-width: 600px;
                        box-shadow: 0 20px 60px rgba(0,0,0,0.3); width: 100%; }
            h1 { color: #333; margin-bottom: 20px; }
            video { width: 100%; border: 2px solid #667eea; border-radius: 10px; margin: 20px 0; }
            .controls { display: flex; gap: 10px; margin: 20px 0; }
            button { flex: 1; padding: 12px; font-size: 1em; border: none; border-radius: 5px;
                    cursor: pointer; font-weight: bold; }
            .btn-capture { background: #667eea; color: white; }
            .btn-capture:hover { background: #764ba2; }
            .btn-stop { background: #f5576c; color: white; }
            .btn-stop:hover { background: #e83e50; }
            #status { padding: 15px; border-radius: 5px; margin: 20px 0; text-align: center; 
                     font-weight: bold; display: none; }
            .success { background: #4CAF50; color: white; }
            .error { background: #f44336; color: white; }
            .info { background: #2196F3; color: white; }
            a { color: #667eea; text-decoration: none; display: block; margin-top: 20px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📸 Mark Attendance</h1>
            <video id="video" autoplay playsinline></video>
            <div class="controls">
                <button class="btn-capture" onclick="captureFrame()">Capture & Mark Attendance</button>
                <button class="btn-stop" onclick="stopCamera()">Stop Camera</button>
            </div>
            <div id="status"></div>
            <a href="/">← Back to Home</a>
        </div>

        <script>
            let video = document.getElementById('video');
            let canvas = document.createElement('canvas');
            let statusDiv = document.getElementById('status');

            async function startCamera() {
                try {
                    const stream = await navigator.mediaDevices.getUserMedia({
                        video: { facingMode: 'user', width: { ideal: 1280 }, height: { ideal: 720 } }
                    });
                    video.srcObject = stream;
                    showStatus('Camera started. Click "Capture & Mark Attendance" to mark your attendance.', 'info');
                } catch (error) {
                    showStatus('Error accessing camera: ' + error.message, 'error');
                }
            }

            function captureFrame() {
                try {
                    canvas.width = video.videoWidth;
                    canvas.height = video.videoHeight;
                    canvas.getContext('2d').drawImage(video, 0, 0);
                    
                    canvas.toBlob(async (blob) => {
                        const formData = new FormData();
                        formData.append('photo', blob, 'attendance.jpg');
                        
                        showStatus('Processing... Please wait.', 'info');
                        
                        const response = await fetch('/attendance/mark', {
                            method: 'POST',
                            body: formData
                        });
                        
                        const result = await response.json();
                        
                        if (response.ok) {
                            showStatus(`✅ ${result.message}\\nStudent: ${result.student_name}\\nTime: ${result.time}`, 'success');
                        } else {
                            showStatus('❌ ' + (result.detail || 'Failed to mark attendance'), 'error');
                        }
                    }, 'image/jpeg');
                } catch (error) {
                    showStatus('Error: ' + error.message, 'error');
                }
            }

            function stopCamera() {
                if (video.srcObject) {
                    video.srcObject.getTracks().forEach(track => track.stop());
                    showStatus('Camera stopped.', 'info');
                }
            }

            function showStatus(message, type) {
                statusDiv.textContent = message;
                statusDiv.className = type;
                statusDiv.style.display = 'block';
            }

            // Start camera when page loads
            window.addEventListener('load', startCamera);
        </script>
    </body>
    </html>
    """
    return html_content

@app.get("/students/register", response_class=HTMLResponse)
async def register_page_get():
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
                           border-radius: 5px; font-size: 1em; }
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)