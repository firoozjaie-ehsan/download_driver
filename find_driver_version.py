import os
import subprocess

folder = r"C:\Users\firoo\Documents\GitHub\download_driver\data\drivers"  # مسیر پوشه را اینجا بگذار

for root, dirs, files in os.walk(folder):
    for file in files:
        if file.lower() in ("chromedriver2.exe", "chromedriver"):
            driver_path = os.path.join(root, file)

            try:
                result = subprocess.run(
                    [driver_path, "--version"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )

                print(f"ChromeDriver پیدا شد:")
                print(f"مسیر: {driver_path}")
                print(f"نسخه: {result.stdout.strip()}")

            except Exception as e:
                print(f"خطا در بررسی {driver_path}: {e}")