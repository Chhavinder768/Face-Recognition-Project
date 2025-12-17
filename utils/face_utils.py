import face_recognition 
import cv2
import numpy as np
from typing import List, Tuple


def generate_face_encoding(image: str) -> List[float]:
    """Generate face encoding for a given image.

    Args:
        image (str): Path to the image file.    
    Returns:
        List[float]: Face encoding as a list of floats.
    """
    img = face_recognition.load_image_file(image)
    encodings = face_recognition.face_encodings(img)
    if len(encodings) == 0:
        raise ValueError("No face found in the image.")
    return encodings[0].tolist()
   

def compare_faces(known_encoding: List[List[float]], face_encoding: List[float], tolerance: float = 0.6) -> Tuple[bool, int]:
    """Compare a face encoding against known encodings.

    Args:
        known_encoding (List[List[float]]): List of known face encodings.
        face_encoding (List[float]): Face encoding to compare.
        tolerance (float, optional): Tolerance for comparison. Defaults to 0.6.

    Returns:
        Tuple[bool, int]: A tuple containing a boolean indicating if a match was found and the index of the matched encoding.
    """
    known_encoding = [np.array(encoding) for encoding in known_encoding]
    face_encoding = np.array(face_encoding)
    matches = face_recognition.compare_faces(known_encoding, face_encoding, tolerance=tolerance)
    
    
    if True in matches:
        match_index = matches.index(True)
        return True, match_index
    else:
        return False, -1
    

def detect_faces_from_webcam():
    """Detect faces from webcam feed and display bounding boxes."""
    video_capture = cv2.VideoCapture(0)

    while True:
        ret, frame = video_capture.read()
        rgb_frame= cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_frame)


        for (top, right, bottom, left) in face_locations:
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

        cv2.imshow('Video', frame)

        key = cv2.waitKey(1)
        if key == 32:
            video_capture.release()
            cv2.destroyAllWindows()
            return rgb_frame
        elif key == 27:
            video_capture.release()
            cv2.destroyAllWindows()
            return None
        