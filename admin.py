import os
import shutil
import cv2
import face_recognition
from database import init_db, add_employee, get_active_employees, remove_employee, get_recent_logs

ADMIN_PASSWORD = "admin123"
FACES_DIR = "known_faces"

if not os.path.exists(FACES_DIR):
    os.makedirs(FACES_DIR)


def register_via_camera(full_name):
    cap = cv2.VideoCapture(0)
    print("\n[KAMERA OCHILDI] Rasmga olish uchun 'SPACE' (Probel) tugmasini bosing. Bekor qilish uchun 'Q'.")

    saved_path = None
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.putText(frame, "SPACE - Rasmga olish | Q - Chiqish", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.imshow("Admin - Yangi Hodimni Rasmga Olish", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord(' '):
            # Yuz bor-yo'qligini tekshiramiz
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            faces = face_recognition.face_locations(rgb_frame)
            if len(faces) == 1:
                clean_name = full_name.replace(" ", "_")
                saved_path = os.path.join(FACES_DIR, f"{clean_name}.jpg")
                cv2.imwrite(saved_path, frame)
                print(f"[MUVAFFAQIYATLI] {full_name} rasmi saqlandi!")
                break
            else:
                print("[XATO] Kadrda bitta aniq yuz bo'lishi kerak! Qaytadan urinib ko'ring.")
        elif key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    return saved_path


def register_via_file(full_name, source_path):
    if not os.path.exists(source_path):
        print("[XATO] Ko'rsatilgan fayl topilmadi!")
        return None

    img = face_recognition.load_image_file(source_path)
    faces = face_recognition.face_locations(img)
    if len(faces) != 1:
        print("[XATO] Rasmda aynan bitta yuz bo'lishi shart!")
        return None

    clean_name = full_name.replace(" ", "_")
    ext = os.path.splitext(source_path)[1]
    dest_path = os.path.join(FACES_DIR, f"{clean_name}{ext}")
    shutil.copy(source_path, dest_path)
    return dest_path


def main():
    init_db()
    print("=== ESHIK NAZORATI: ADMIN PANEL ===")
    pwd = input("Admin parolini kiriting: ")
    if pwd != ADMIN_PASSWORD:
        print("Parol noto'g'ri! Kirish rad etildi.")
        return

    while True:
        print("\n--- MENYU ---")
        print("1. Yangi hodim qo'shish (Kamera orqali)")
        print("2. Yangi hodim qo'shish (Tayyor rasm faylidan)")
        print("3. Faol hodimlar ro'yxatini ko'rish")
        print("4. Hodim ruxsatini bekor qilish (O'chirish)")
        print("5. Eshik kirish-chiqish jurnalini ko'rish (Logs)")
        print("0. Chiqish")

        choice = input("Tanlovingiz: ")

        if choice == "1":
            name = input("Hodim F.I.Sh: ").strip()
            pos = input("Lavozimi: ").strip()
            path = register_via_camera(name)
            if path:
                add_employee(name, pos, path)
                print(f"✅ {name} bazaga qo'shildi!")

        elif choice == "2":
            name = input("Hodim F.I.Sh: ").strip()
            pos = input("Lavozimi: ").strip()
            file_path = input("Rasm fayli manzili (masalan: /Users/mac13/Desktop/ali.jpg): ").strip()
            path = register_via_file(name, file_path)
            if path:
                add_employee(name, pos, path)
                print(f"✅ {name} bazaga qo'shildi!")

        elif choice == "3":
            employees = get_active_employees()
            print("\n--- FAOL HODIMLAR ---")
            if not employees:
                print("Hozircha hodimlar yo'q.")
            for emp in employees:
                print(f"ID: {emp[0]} | Ism: {emp[1]} | Lavozim: {emp[2]}")

        elif choice == "4":
            emp_id = input("Ruxsati bekor qilinadigan hodim ID raqami: ")
            remove_employee(emp_id)
            print("🚫 Hodim ruxsati o'chirildi! Endi eshik unga ochilmaydi.")

        elif choice == "5":
            logs = get_recent_logs()
            print("\n--- OXIRGI 10 TA HARAKAT ---")
            for log in logs:
                print(f"[{log[2]}] {log[0]} -> {log[1]}")

        elif choice == "0":
            print("Admin paneldan chiqildi.")
            break
        else:
            print("Noto'g'ri buyruq!")


if __name__ == "__main__":
    main()  