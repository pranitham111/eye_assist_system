import sys
import traceback

modules_to_test = [
    "ai_modules.blink_detection",
    "ai_modules.voice_command",
    "ai_modules.eye_tracking",
    "services.speech",
    "backend.main",
    "alerts.caretaker_alert",
    "entertainment.youtube_api",
    "entertainment.music_player",
    "security.encryption",
    "frontend.dashboard.dashboard_interaction"
]

print("Starting import tests...")
for mod in modules_to_test:
    try:
        __import__(mod)
        print(f"[OK] {mod}")
    except Exception as e:
        print(f"[ERROR] {mod}: {e}")
        traceback.print_exc()

print("Import tests finished.")
