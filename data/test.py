import cv2
import pickle
import numpy as np
import os
import csv
import time
from datetime import datetime
from win32com.client import Dispatch
from sklearn.neighbors import KNeighborsClassifier  # Corrected: Imported KNeighborsClassifier

def speak(str1):
    """
    Function to make the system speak a given string.
    Requires pywin32 library and a Windows OS.
    """
    try:
        speak_engine = Dispatch("SAPI.SpVoice")
        speak_engine.Speak(str1)
    except Exception as e:
        print(f"Error with speech synthesis: {e}")

# Initialize video capture and face detector
video = cv2.VideoCapture(0)
facedetect = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# --- Load pre-trained data ---
try:
    with open('data/names.pkl', 'rb') as w:
        LABELS = pickle.load(w)
    with open('data/faces_data.pkl', 'rb') as f:
        FACES = pickle.load(f)
    print('Shape of Faces matrix --> ', FACES.shape)
except FileNotFoundError:
    print("Error: The 'data' directory or required pickle files (names.pkl, faces_data.pkl) were not found.")
    print("Please run your dataset collection script first.")
    exit()
except Exception as e:
    print(f"Error loading data: {e}")
    exit()

# --- Train KNN classifier ---
# Ensure the number of neighbors is not greater than the number of samples
n_neighbors = 5
if n_neighbors > len(FACES):
    print(f"Warning: n_neighbors ({n_neighbors}) is greater than the number of samples ({len(FACES)}). Setting n_neighbors to number of samples.")
    n_neighbors = len(FACES)

knn = KNeighborsClassifier(n_neighbors=n_neighbors)
knn.fit(FACES, LABELS)

COL_NAMES = ['NAME', 'TIME']

# --- Main loop for attendance system ---
while True:
    ret, frame = video.read()
    if not ret:
        print("Error: Could not read frame.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = facedetect.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        crop_img = frame[y:y+h, x:x+w, :]
        
        # Flatten and reshape the cropped face for KNN prediction
        resized_img = cv2.resize(crop_img, (50, 50)).flatten().reshape(1, -1)
        
        # Predict the name
        output = knn.predict(resized_img)[0]
        
        # Get current time for attendance
        ts = time.time()
        date = datetime.fromtimestamp(ts).strftime("%d-%m-%Y")
        timestamp = datetime.fromtimestamp(ts).strftime("%H:%M:%S")
        
        # Draw bounding box and name
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
        cv2.rectangle(frame, (x, y - 40), (x+w, y), (50, 50, 255), -1)
        cv2.putText(frame, str(output), (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        # Handle attendance saving
        key = cv2.waitKey(1)
        if key == ord('o'):
            speak("Attendance Taken..")
            
            # Prepare attendance data
            attendance = [str(output),"|", timestamp]
            
            # Create attendance directory and file
            attendance_dir = 'attendance'
            os.makedirs(attendance_dir, exist_ok=True)
            attendance_file = os.path.join(attendance_dir, f"Attendance_{date}.csv")
            
            # Write to CSV
            with open(attendance_file, 'a', newline='') as csvfile:
                writer = csv.writer(csvfile)
                # Write header only if the file is new or empty
                if os.stat(attendance_file).st_size == 0:
                    writer.writerow(COL_NAMES)
                writer.writerow(attendance)
            
            # Prevent multiple entries by waiting a few seconds
            time.sleep(5)

    # Display frame and exit on 'q'
    cv2.imshow("Frame", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
video.release()
cv2.destroyAllWindows()