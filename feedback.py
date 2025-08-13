# feedback.py
import subprocess
import threading
import queue
import time
import re

class VoiceNotifier:
    def __init__(self):
        self.audio_queue = queue.Queue()
        self.audio_device = self._find_best_audio_device()
        self.worker_thread = threading.Thread(target=self._speech_worker, daemon=True)
        self.worker_thread.start()

    def _find_best_audio_device(self):
        try:
            result = subprocess.run(['aplay', '-l'], capture_output=True, text=True)
            for line in result.stdout.splitlines():
                if 'Analog' in line and 'sof-hda-dsp' in line:
                    m = re.search(r'card (\d+):.*device (\d+):', line)
                    if m:
                        return f'plughw:{m.group(1)},{m.group(2)}'
            return None
        except:
            return None

    def _speech_worker(self):
        while True:
            message = self.audio_queue.get()
            if message is None:
                break
            self._speak_direct(message)
            self.audio_queue.task_done()

    def _speak_direct(self, message):
        if not self.audio_device:
            print(f"[AUDIO] {message}")
            return
        try:
            subprocess.run(
                f'espeak -ven+f4 -s150 -a200 -p50 "{message}" --stdout | aplay -D {self.audio_device}',
                shell=True,
                check=True
            )
            time.sleep(0.2)
        except Exception as e:
            print(f"[AUDIO] {message}")

    def speak(self, message):
        self.audio_queue.put(message)

    # Convenient commands
    def access_granted(self): self.speak("Access granted")
    def exit_granted(self): self.speak("Exit granted")
    def access_denied(self): self.speak("Access denied")
    def badge_exists(self): self.speak("Badge code already exists")
    def badge_added(self): self.speak("Badge code added")
