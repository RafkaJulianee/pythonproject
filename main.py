import cv2
import mediapipe as mp
import random

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

cap = cv2.VideoCapture(0)

reps = 0
stage = None
plus_one = False
plus_one_timer = 0
plus_one_pos = (0, 0)


MIN_Y = 0.3  # Atas
MAX_Y = 0.7  # Bawah

last_wrist_y = None

with mp_pose.Pose(min_detection_confidence=0.7, min_tracking_confidence=0.7) as pose:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        h, w, _ = image.shape

        wrist_y = None

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            wrist_y = landmarks[mp_pose.PoseLandmark.RIGHT_WRIST].y
            last_wrist_y = wrist_y
        elif last_wrist_y is not None:
            wrist_y = last_wrist_y

        if wrist_y is not None:
            persen = int((1 - wrist_y) * 100)
            tinggi = h - wrist_y * h

            if stage is None and wrist_y > MAX_Y:
                stage = "turun"

            if wrist_y < MIN_Y and stage == "turun":
                stage = "naik"
            elif wrist_y > MAX_Y and stage == "naik":
                stage = "turun"
                reps += 1
                plus_one = True
                plus_one_timer = 30
                plus_one_pos = (random.randint(150, w - 150), random.randint(100, h - 100))

            # Progress bar
            bar_height = int((1 - wrist_y) * h)
            if persen < 50:
                bar_color = (255, 0, 0)
            elif persen < 85:
                bar_color = (0, 255, 0)
            else:
                bar_color = (0, 0, 255)

            cv2.rectangle(image, (50, h - 20), (100, h - bar_height), bar_color, -1)
            cv2.rectangle(image, (50, 20), (100, h - 20), (255, 255, 255), 2)
            cv2.putText(image, f'{persen}%', (40, h - bar_height - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, bar_color, 2)

            cv2.putText(image, f'Reps: {reps}', (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
            cv2.putText(image, f'Tinggi: {int(tinggi)} px', (10, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

            if plus_one and plus_one_timer > 0:
                cv2.putText(image, '+1', plus_one_pos,
                            cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 4)
                plus_one_timer -= 1
            else:
                plus_one = False

            mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        cv2.imshow('Barbell Counter Stable', image)
        if cv2.waitKey(10) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()
