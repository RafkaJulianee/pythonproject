import cv2
import numpy as np
import mediapipe as mp

# Inisialisasi modul MediaPipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

# Inisialisasi webcam
cap = cv2.VideoCapture(0)

# Variabel global
canvas = None
x1, y1 = 0, 0  # Posisi sebelumnya
drawing = False
current_color = (0, 0, 255)  # Warna default: MERAH (BGR)
colors = {
    'merah': (0, 0, 255),
    'hijau': (0, 255, 0),
    'biru': (255, 0, 0),
    'kuning': (0, 255, 255),
    'putih': (255, 255, 255)
}

def change_color(new_color):
    global current_color
    current_color = colors[new_color]
    print(f"Warna diubah menjadi: {new_color}")

while True:
    ret, frame = cap.read()
    if not ret:
        continue
        
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape
    
    # Inisialisasi canvas jika belum ada
    if canvas is None:
        canvas = np.zeros((h, w, 3), dtype=np.uint8)
    
    # Konversi BGR ke RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Deteksi tangan
    results = hands.process(rgb_frame)
    
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Dapatkan koordinat ujung jari telunjuk
            index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            cx, cy = int(index_tip.x * w), int(index_tip.y * h)
            
            # Dapatkan koordinat jempol
            thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
            tx, ty = int(thumb_tip.x * w), int(thumb_tip.y * h)
            
            # Mode menggambar (jika jarak jari telunjuk-jempol dekat)
            distance = abs(cx - tx) + abs(cy - ty)
            
            # Tampilkan landmark tangan
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            if distance < 50:  # Threshold untuk gesture menggambar
                if not drawing:
                    drawing = True
                    x1, y1 = cx, cy
                cv2.circle(frame, (cx, cy), 10, current_color, -1)
                cv2.line(canvas, (x1, y1), (cx, cy), current_color, 5)
                x1, y1 = cx, cy
            else:
                drawing = False
                
                # Ganti warna dengan gesture
                fingers_up = []
                for fingertip in [4, 8, 12, 16, 20]:  # Ujung jari
                    if hand_landmarks.landmark[fingertip].y < hand_landmarks.landmark[fingertip-2].y:
                        fingers_up.append(True)
                    else:
                        fingers_up.append(False)
                
                # 1 jari: merah, 2 jari: hijau, 3 jari: biru, 4 jari: kuning, 5 jari: putih
                if sum(fingers_up) == 1: change_color('merah')
                elif sum(fingers_up) == 2: change_color('hijau')
                elif sum(fingers_up) == 3: change_color('biru')
                elif sum(fingers_up) == 4: change_color('kuning')
                elif sum(fingers_up) == 5: change_color('putih')
    
    # Gabungkan frame dan canvas
    frame = cv2.add(frame, canvas)
    
    # Tampilkan instruksi
    cv2.putText(frame, "Ganti Warna: Jumlah Jari Terangkat", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
    cv2.putText(frame, "Merah:1  Hijau:2  Biru:3  Kuning:4  Putih:5", (10, 60), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
    
    cv2.imshow("Drawing App", frame)
    
    # Kontrol keyboard
    key = cv2.waitKey(1)
    if key == ord('c'):  # Clear canvas
        canvas = np.zeros((h, w, 3), dtype=np.uint8)
    elif key == 27:  # ESC untuk keluar
        break

cap.release()
cv2.destroyAllWindows()