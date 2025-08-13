# management.py
from feedback import VoiceNotifier
import threading
import time

class BadgeManager:
    def __init__(self):
        self.voice = VoiceNotifier()
        self.valid_badges = set(range(100000))   
        self.active_badges = set()              
        self.lock = threading.Lock()

    def validate_badge(self, badge_code):
        try:
            badge_int = int(badge_code)
            return 0 <= badge_int <= 99999
        except ValueError:
            return False

    def scan_badge(self, badge_code):
        """Process a badge scan for entry"""
        if not self.validate_badge(badge_code):
            self.voice.access_denied()
            return False

        badge_code = int(badge_code)

        if badge_code not in self.valid_badges:
            self.voice.access_denied()
            return False

        with self.lock:
            if badge_code not in self.active_badges:
                self.active_badges.add(badge_code)
                self.voice.access_granted()
            # if badge is already active, we don't repeat notification
        return True

    def remove_active_badge(self, badge_code):
        """Call this when a badge is no longer detected"""
        badge_code = int(badge_code)
        with self.lock:
            if badge_code in self.active_badges:
                self.active_badges.remove(badge_code)
                self.voice.exit_granted()

    def add_badge(self, badge_code):
        """Add a new valid badge"""
        if not self.validate_badge(badge_code):
            print("Invalid badge code format")
            return False

        badge_code = int(badge_code)
        if badge_code in self.valid_badges:
            self.voice.badge_exists()
            return False

        self.valid_badges.add(badge_code)
        self.voice.badge_added()
        return True

    def get_active_badges(self):
        """Return badges currently being scanned"""
        with self.lock:
            return sorted(str(badge) for badge in self.active_badges)
