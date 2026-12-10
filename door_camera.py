import cv2
import face_recognition
import numpy as np
import time
from database import init_db, get_active_employees, log_access

# Eshik qulfi holati uchun o'zgaruvchilar
door_unlocked = False
unlock_start_time = 0
UNLOCK_DURATION = 5  # Eshik necha soniya ochiq turishi
last_logged_person = ""
last_log_time = 0


def control_hardware_lock(open_door: bool):
    """
    Real hayotda bu funksiya Arduino / ESP32 yoki aqlli qulfga
    Serial port yoki HTTP API orqali signal yuboradi.
    """
    if open_door:
        print("⚡ [HARDWARE SIGNAL]: RELE YOQILDI -> ESHIK QULFI OCHILDI!")
    else:
        print("⚡ [HARDWARE SIGNAL]: RELE O'CHIRILDI -> ESHIK QULFLANDI!")


def load_authorized_faces():
    employees = get_active_employees()
    known_encodings = []
    known_names = []
    known_positions = []

    for emp_id, full_name, position, img_path in employees:
        try:
            image = face_recognition.load_image_file(img_path)
            encodings = face_recognition.face_encodings(image)
            if len(encodings) > 0:
                known_encodings.append(encodings[0])
                known_names.append(full_name)
                known_positions.append(position)
        except Exception as e:
            print(f"[XATO] {full_name} rasmini yuklashda xatolik: {e}")

    return known_encodings, known_names, known_positions


def start_door_camera():
    global door_unlocked, unlock_start_time, last_logged_person, last_log_time

    init_db()
    print("Ruxsat etilgan hodimlar bazadan yuklanmoqda...")
    known_encodings, known_names, known_positions = load_authorized_faces()
    print(f"Yuklandi: {len(known_names)} ta faol hodim.")

    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Eshik ochiq bo'lsa, 5 soniya o'tganini tekshirish
        if door_unlocked and (time.time() - unlock_start_time > UNLOCK_DURATION):
            door_unlocked = False
            control_hardware_lock(False)

        # Tezlik uchun kadrni kichraytiramiz
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        for face_encoding, face_loc in zip(face_encodings, face_locations):
            name = "BEGONA SHAXS"
            role = "Ruxsat yo'q"
            box_color = (0, 0, 255)  # Qizil
            status_log = "RAD ETILDI (Begona)"

            if len(known_encodings) > 0:
                matches = face_recognition.compare_faces(known_encodings, face_encoding)
                face_distances = face_recognition.face_distance(known_encodings, face_encoding)
                best_match_index = np.argmin(face_distances)

                if matches[best_match_index] and face_distances[best_match_index] < 0.48:
                    name = known_names[best_match_index]
                    role = known_positions[best_match_index]
                    box_color = (0, 255, 0)  # Yashil
                    status_log = "RUXSAT BERILDI (Eshik ochildi)"

                    # Agar eshik yopiq bo'lsa, ochamiz
                    if not door_unlocked:
                        door_unlocked = True
                        unlock_start_time = time.time()
                        control_hardware_lock(True)

            # Bir odamni har soniyada qayta-qayta bazaga yozmaslik uchun (10 soniya pauza)
            if name != last_logged_person or (time.time() - last_log_time > 10):
                log_access(name, status_log)
                last_logged_person = name
                last_log_time = time.time()

            # Ramka chizish
            top, right, bottom, left = [v * 4 for v in face_loc]
            cv2.rectangle(frame, (left, top), (right, bottom), box_color, 2)
            cv2.rectangle(frame, (left, bottom - 55), (right, bottom), box_color, cv2.FILLED)
            cv2.putText(frame, name, (left + 6, bottom - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, role, (left + 6, bottom - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        # Ekran tepasida Eshik Qulfi Holati paneli
        if door_unlocked:
            remaining = int(UNLOCK_DURATION - (time.time() - unlock_start_time)) + 1
            banner_color = (0, 200, 0)
            banner_text = f"ESHIK OCHIQ ({remaining}s)"
        else:
            banner_color = (0, 0, 200)
            banner_text = "ESHIK QULFLANGAN"

        cv2.rectangle(frame, (0, 0), (frame.shape[1], 50), banner_color, cv2.FILLED)
        cv2.putText(frame, banner_text, (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        cv2.imshow("Smart Door Access Control (Chiqish: Q)", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    start_door_camera()