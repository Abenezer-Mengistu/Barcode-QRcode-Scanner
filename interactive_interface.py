import cv2
import time
import subprocess
from pyzbar.pyzbar import decode

class VoiceNotifier:
    def __init__(self):
        self.audio_available = self._check_audio()

    def _check_audio(self):
        try:
            subprocess.run(['which', 'espeak'], check=True, 
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except:
            return False

    def speak(self, message):
        if self.audio_available:
            try:
                subprocess.run(['espeak', '-v', 'en', message],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except:
                print(f"[AUDIO] {message}")
        else:
            print(f"[AUDIO] {message}")

class BadgeManager:
    def __init__(self):
        self.active_badge = None  # Only one active badge at a time

    def set_active_badge(self, badge_number):
        self.active_badge = badge_number

    def get_active_badge(self):
        return self.active_badge

class BadgeScanner:
    def __init__(self):
        self.badge_manager = BadgeManager()
        self.notifier = VoiceNotifier()

    def start(self):
        print("Badge Scanner System")
        print("-------------------")
        print("1. Scan Mode (Camera)")
        print("2. Add Mode (Manual)")
        print("3. Exit")

        choice = input("Select mode (1-3): ").strip()

        if choice == '1':
            self.scan_mode_camera()
        elif choice == '2':
            self.add_mode_manual()
        elif choice == '3':
            print("Exiting...")
        else:
            print("Invalid choice. Try again.")

    def scan_mode_camera(self):
        print("\nScan Mode (Press 'q' to quit)")
        cap = cv2.VideoCapture(0)

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            barcodes = decode(frame)
            for barcode in barcodes:
                badge_number = barcode.data.decode('utf-8').strip()
                self.process_badge(badge_number)

            cv2.imshow("Scanner", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

    def process_badge(self, badge_number):
        # ✅ Check badge format
        if not badge_number.startswith("BarCode-"):
            print(f"Invalid badge format: {badge_number} -> Access Denied")
            self.notifier.speak("Access Denied")
            return

        if badge_number != self.badge_manager.get_active_badge():
            print(f"Scanning badge {badge_number}...")
            self.notifier.speak("Scanning")
            time.sleep(1)

            print(f"Scan complete. Active Badge: {badge_number}")
            self.notifier.speak("Scan complete")

            self.badge_manager.set_active_badge(badge_number)
            print(f"Active Badge: {self.badge_manager.get_active_badge()}")
            self.notifier.speak("Access granted")

    def add_mode_manual(self):
        badge_number = input("Enter badge number: ").strip()
        if badge_number:
            self.process_badge(badge_number)

if __name__ == "__main__":
    scanner = BadgeScanner()
    scanner.start()
