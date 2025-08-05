import cv2
import pickle
import numpy as np
import os

# --- Fix 1: Ensure 'data' directory exists ---
os.makedirs('data', exist_ok=True)

# Initialize video capture
video = cv2.VideoCapture(0)
faces_detect = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
face_dataset = []
i = 0
name = input("Enter the name: ")

# Check if video capture is opened
if not video.isOpened():
    print("Error: Could not open video source.")
    exit()

while True:
    ret, frame = video.read()
    if not ret:
        print("Error: Could not read frame.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = faces_detect.detectMultiScale(gray, 1.2, 5)
    for (x, y, w, h) in faces:
        crop_img = frame[y:y+h, x:x+w, :]
        resize_img = cv2.resize(crop_img, (50, 50))
        if len(face_dataset) < 100 and i % 10 == 0:
            face_dataset.append(resize_img)
        i += 1
        cv2.putText(frame, str(len(face_dataset)), (50, 50), cv2.FONT_HERSHEY_COMPLEX, 1, (50, 50, 255), 1)
        cv2.rectangle(frame, (x, y), (x+w, y+h), (50, 50, 255), 1)

    cv2.imshow("Frame", frame)
    k = cv2.waitKey(1)
    if k == ord('q') or len(face_dataset) == 100:
        break

# Release resources
video.release()
cv2.destroyAllWindows()

# Convert to NumPy array and reshape (Assumes exactly 100 faces are collected)
face_dataset = np.asarray(face_dataset)
face_dataset = face_dataset.reshape(100, -1)

# Handle names.pkl
if 'names.pkl' not in os.listdir('data/'):
    names = [name] * 100
    with open("data/names.pkl", 'wb') as f:
        pickle.dump(names, f)
else:
    with open("data/names.pkl", 'rb') as f:
        names = pickle.load(f)
    names = names + [name] * 100
    with open("data/names.pkl", 'wb') as f:
        pickle.dump(names, f)

# --- Fix 2: Changed filename to 'faces_data.pkl' ---
# This ensures the file name matches your recognition script
if 'faces_data.pkl' not in os.listdir('data/'):
    with open("data/faces_data.pkl", 'wb') as f:
        pickle.dump(face_dataset, f)
else:
    with open("data/faces_data.pkl", 'rb') as f:
        existing_faces = pickle.load(f)
    face_dataset = np.append(existing_faces, face_dataset, axis=0)
    with open("data/faces_data.pkl", 'wb') as f:
        pickle.dump(face_dataset, f)