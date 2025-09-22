import cv2
import numpy as np
import mysql.connector

db = mysql.connector.connect(
  host="localhost",
  user="root",
  password="",
  database="fds"
)

cursor = db.cursor()

live_Camera = cv2.VideoCapture(1)

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

prev_frame = None
fire_detected = False
fire_count = 0
area_threshold = 3
luminosity_threshold = 76
fire_count_threshold = 3
last_fire_detected = None

def detect_fire(frame):
    frame_hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    lower_fire = np.array([10, 100, 100])
    upper_fire = np.array([30, 255, 255])
    fire_mask = cv2.inRange(frame_hsv, lower_fire, upper_fire)
    fire_mask = cv2.erode(fire_mask, None, iterations=3)
    fire_mask = cv2.dilate(fire_mask, None, iterations=3)

    contours, _ = cv2.findContours(fire_mask.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    fire_detected = False
    fire_count = 0

    for contour in contours:
        area = cv2.contourArea(contour)
        if area > area_threshold:
            x, y, w, h = cv2.boundingRect(contour)
            roi_height = frame.shape[0] // 2
            if y + h > roi_height:
                region = frame[y:y + h, x:x + w]
                gray_region = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
                region_luminosity = np.mean(gray_region)

                if region_luminosity > luminosity_threshold:
                    if w > 10 and h > 10 and x > 100 and x < 1000:
                        fire_count += 1
                        cv2.drawContours(frame, [contour], -1, (0, 0, 255), 2)

    return frame, fire_count

while live_Camera.isOpened():
    ret, frame = live_Camera.read()
    frame = cv2.resize(frame, (1280, 720))
    frame = cv2.flip(frame, 1)

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    frame, fire_count = detect_fire(frame)

    if prev_frame is not None:
        frame_diff = cv2.absdiff(prev_frame, frame)
        frame_diff = cv2.cvtColor(frame_diff, cv2.COLOR_BGR2GRAY)
        _, frame_diff = cv2.threshold(frame_diff, 30, 255, cv2.THRESH_BINARY)

        if cv2.countNonZero(frame_diff) > 5000:
            fire_count += 1

    if cv2.waitKey(10) == 27:  # Escape key to exit
        break
    elif cv2.waitKey(10) == 13:  # Enter key pressed
        fire_count = fire_count_threshold + 1

    if fire_count >= fire_count_threshold:
        fire_detected = True
        cv2.putText(frame, "Fire Detected!", (300, 60), cv2.FONT_HERSHEY_COMPLEX, 3, (0, 0, 255), 2)
        if fire_detected != last_fire_detected:
            text = "Fire Detected!"
            query = "INSERT INTO fdsvalues (value) VALUES (%s)"
            cursor.execute(query, (text,))
            db.commit()
    else:
        fire_detected = False
        if fire_detected != last_fire_detected:
            text = "No Fire Detected!"
            query = "INSERT INTO fdsvalues (value) VALUES (%s)"
            cursor.execute(query, (text,))
            db.commit()

    last_fire_detected = fire_detected

    cv2.imshow("Fire Detection", frame)

    prev_frame = frame.copy()

live_Camera.release()
cv2.destroyAllWindows()
