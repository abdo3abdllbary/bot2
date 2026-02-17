# launcher.py
import subprocess
import sys
import time
import os
import logging
from datetime import datetime

# إعداد تسجيل الأخطاء
logging.basicConfig(
    filename='bot.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)

def log(message):
    """طباعة في الطرفية وتسجيل في ملف"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}")
    logging.info(message)

def run_bot():
    """تشغيل البot وإعادة تشغيله إذا توقف"""
    log("🚀 بدء تشغيل البوت...")
    
    while True:
        try:
            # تشغيل main.py
            process = subprocess.Popen(
                [sys.executable, "main.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8'
            )
            
            # قراءة الإخراج مباشرة
            for line in process.stdout:
                print(line, end='')  # عرض في الطرفية
            
            # انتظر انتهاء العملية
            return_code = process.wait()
            
            if return_code != 0:
                log(f"⚠️ البوت توقف مع كود خطأ: {return_code}. إعادة التشغيل بعد 5 ثوان...")
            else:
                log("⚠️ البوت توقف بشكل طبيعي. إعادة التشغيل بعد 5 ثوان...")
            
            time.sleep(5)
            
        except Exception as e:
            log(f"❌ خطأ غير متوقع: {e}. إعادة المحاولة بعد 10 ثوان...")
            time.sleep(10)

if __name__ == "__main__":
    # التأكد من أننا في المجلد الصحيح
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    log("📁 مجلد العمل: " + os.getcwd())
    run_bot()
