# keep_alive.py
import subprocess
import sys
import time
import os

def run_bot():
    """تشغيل البوت وإعادة تشغيله إذا توقف"""
    while True:
        print("🚀 بدء تشغيل البوت...")
        # تشغيل main.py
        process = subprocess.Popen([sys.executable, "main.py"])
        
        # انتظر حتى ينتهي (إذا توقف البوت)
        process.wait()
        
        print("⚠️ البوت توقف! إعادة التشغيل بعد 5 ثوان...")
        time.sleep(5)

if __name__ == "__main__":
    # التأكد من أننا في المجلد الصحيح
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run_bot()