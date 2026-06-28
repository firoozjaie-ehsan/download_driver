from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile
import requests


JSON_URL = (
    "https://googlechromelabs.github.io/chrome-for-testing/"
    "known-good-versions-with-downloads.json"
)


def get_installed_chrome_version():
    commands = [
        [
            "reg",
            "query",
            r"HKCU\Software\Google\Chrome\BLBeacon",
            "/v",
            "version",
        ],
        [
            "reg",
            "query",
            r"HKLM\Software\Google\Chrome\BLBeacon",
            "/v",
            "version",
        ],
    ]

    for cmd in commands:
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True,
            )

            for line in result.stdout.splitlines():
                if "version" in line.lower():
                    return line.split()[-1]

        except subprocess.CalledProcessError:
            pass

    raise RuntimeError("Google Chrome is not installed.")


def get_driver_url(version: str):
    """
    Finds correct chromedriver download URL for a version.
    """

    r = requests.get(JSON_URL)
    r.raise_for_status()
    data = r.json()["versions"]

    # 1) exact match
    for item in data:
        if item["version"] == version:
            for d in item["downloads"]["chromedriver"]:
                if d["platform"] == "win64":
                    return d["url"]

    # 2) fallback: same major version
    major = version.split(".")[0]

    candidates = [
        v for v in data
        if v["version"].startswith(major + ".")
    ]

    if not candidates:
        raise RuntimeError(f"No driver found for version {version}")

    latest = candidates[-1]

    for d in latest["downloads"]["chromedriver"]:
        if d["platform"] == "win64":
            print(f"Exact not found → using {latest['version']}")
            return d["url"]

    raise RuntimeError("No win64 driver found")


def download_chromedriver(
    download_dir="data/drivers",
    version=None,
    overwrite=True,
):
    """
    version:
        None → detect installed Chrome
        "145.0.7632.117" → exact chromedriver version
        "145" → latest for major version
    """

    if version is None:
        version = get_installed_chrome_version()
        print("Installed Chrome:", version)

    # اگر فقط major دادی (مثل "145")
    if version.isdigit():
        major = version
        version = f"{major}.0.0.0"

    print("Target version:", version)

    download_url = get_driver_url(version)

    print("Download URL:", download_url)

    output_dir = Path(download_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    driver_path = output_dir / "chromedriver.exe"

    if driver_path.exists() and not overwrite:
        print("Already exists.")
        return driver_path

    with tempfile.TemporaryDirectory() as tmp:

        zip_path = Path(tmp) / "driver.zip"

        r = requests.get(download_url, stream=True)
        r.raise_for_status()

        with open(zip_path, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)

        with zipfile.ZipFile(zip_path) as z:
            z.extractall(tmp)

        extracted = next(Path(tmp).rglob("chromedriver.exe"))

        shutil.copy2(extracted, driver_path)

    print("Downloaded:", driver_path)

    return driver_path


if __name__ == "__main__":
    # حالت 1: نسخه نصب شده
    # download_chromedriver()

    # حالت 2: نسخه خاص
    download_chromedriver(version="145.0.7632.117")

    # حالت 3: فقط major
    # download_chromedriver(version="145")