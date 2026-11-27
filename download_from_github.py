
import re
import io
import zipfile
import urllib.request
import urllib.parse
import json
from pathlib import Path


GITHUB_API = "https://api.github.com/repos/dreamshao/chromedriver/contents"
RAW_URL = "https://raw.githubusercontent.com/dreamshao/chromedriver/refs/heads/main"


def get_installed_chrome_version():
    """تشخیص نسخه Chrome نصب‌شده در ویندوز."""

    import winreg

    registry_paths = [
        (winreg.HKEY_CURRENT_USER, r"Software\Google\Chrome\BLBeacon"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\Google\Chrome\BLBeacon"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\WOW6432Node\Google\Chrome\BLBeacon"),
    ]

    for root, path in registry_paths:
        try:
            with winreg.OpenKey(root, path) as key:
                return winreg.QueryValueEx(key, "version")[0]
        except OSError:
            continue

    raise RuntimeError("نسخه Chrome نصب‌شده پیدا نشد.")


def resolve_chromedriver_version(version):
    """پیدا کردن نسخه کامل در مخزن GitHub."""

    if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", version):
        return version

    if not re.fullmatch(r"\d+", version):
        raise ValueError("فرمت نسخه نامعتبر است.")

    request = urllib.request.Request(
        GITHUB_API,
        headers={"User-Agent": "ChromeDriver-Downloader"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        files = json.loads(response.read().decode("utf-8"))

    pattern = re.compile(
        rf"^{re.escape(version)}\.\d+\.\d+\.\d+ chromedriver-win64\.zip$"
    )

    versions = []

    for item in files:
        match = pattern.match(item["name"])

        if match:
            full_version = item["name"].split(" ")[0]
            versions.append(full_version)

    if not versions:
        raise RuntimeError(
            f"نسخه {version} در مخزن GitHub پیدا نشد."
        )

    return max(
        versions,
        key=lambda v: tuple(map(int, v.split(".")))
    )


def download_chromedriver(version=None):
    """
    دانلود ChromeDriver ویندوز 64 بیتی

    version=None              -> نسخه Chrome نصب‌شده
    version="158.0.8127.88"   -> نسخه کامل
    version="158"             -> جدیدترین نسخه Major
    """

    try:
        # تعیین نسخه
        if version is None:
            version = get_installed_chrome_version()

        full_version = resolve_chromedriver_version(str(version))
        major_version = full_version.split(".")[0]

        # مسیر ذخیره فایل
        output_dir = Path(__file__).resolve().parent / "data" / "drivers"
        output_dir.mkdir(parents=True, exist_ok=True)

        exe_path = output_dir / f"chromedriver_{major_version}.exe"

        # آدرس دانلود
        zip_name = f"{full_version} chromedriver-win64.zip"

        download_url = (
            f"{RAW_URL}/{urllib.parse.quote(zip_name)}"
        )

        print(f"ChromeDriver version: {full_version}")
        print(f"Download URL: {download_url}")
        print(f"Output: {exe_path}")
        print("\nStarting download...\n")

        request = urllib.request.Request(
            download_url,
            headers={"User-Agent": "ChromeDriver-Downloader"}
        )

        # دانلود با نمایش پیشرفت
        chunks = []
        downloaded = 0

        with urllib.request.urlopen(request, timeout=120) as response:

            total_size = int(response.headers.get("Content-Length", 0))

            while True:
                chunk = response.read(256 * 1024)

                if not chunk:
                    break

                chunks.append(chunk)
                downloaded += len(chunk)

                downloaded_mb = downloaded / (1024 * 1024)

                if total_size:
                    total_mb = total_size / (1024 * 1024)
                    percent = downloaded * 100 / total_size

                    print(
                        f"\rDownloaded: {downloaded_mb:.2f} MB "
                        f"/ {total_mb:.2f} MB "
                        f"({percent:.1f}%)",
                        end="",
                        flush=True
                    )
                else:
                    print(
                        f"\rDownloaded: {downloaded_mb:.2f} MB",
                        end="",
                        flush=True
                    )

        print("\n\nDownload completed.")

        zip_data = b"".join(chunks)

        # بررسی ZIP
        with zipfile.ZipFile(io.BytesIO(zip_data)) as archive:

            bad_file = archive.testzip()

            if bad_file:
                raise RuntimeError(f"فایل ZIP خراب است: {bad_file}")

            driver_file = next(
                (
                    name for name in archive.namelist()
                    if name.endswith("/chromedriver.exe")
                    or name == "chromedriver.exe"
                ),
                None
            )

            if driver_file is None:
                raise RuntimeError(
                    "chromedriver.exe داخل فایل ZIP پیدا نشد."
                )

            exe_data = archive.read(driver_file)

        # ذخیره فایل
        exe_path.write_bytes(exe_data)

        print("\n" + "=" * 45)
        print("Download successful!")
        print(f"Version : {full_version}")
        print(f"File    : {exe_path}")
        print(f"Size    : {len(exe_data) / (1024 * 1024):.2f} MB")
        print("=" * 45)

        return exe_path

    except Exception as e:
        print(f"\nDownload failed: {e}")
        return None


if __name__ == "__main__":

    # حالت 1: نسخه نصب شده
    # download_chromedriver()

    # حالت 2: نسخه خاص
    download_chromedriver(version="157.0.8103.78")

    # حالت 3: فقط Major
    # download_chromedriver(version="158")
