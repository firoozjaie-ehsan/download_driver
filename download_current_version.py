from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile
import requests


def get_installed_chrome_version():
    """Returns installed Google Chrome version on Windows."""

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


def download_chromedriver(
    download_dir="data/drivers",
    version=None,
    overwrite=True,
):
    """
    Download matching ChromeDriver.

    version:
        None -> installed Chrome version
        "138" -> latest driver for Chrome 138
        "138.0.7204.183" -> exact version
    """

    if version is None:
        version = get_installed_chrome_version()
        print("Installed Chrome:", version)

    if version.count(".") >= 3:
        driver_version = version
    else:
        major = version.split(".")[0]

        url = (
            "https://googlechromelabs.github.io/"
            f"chrome-for-testing/LATEST_RELEASE_{major}"
        )

        r = requests.get(url)
        r.raise_for_status()

        driver_version = r.text.strip()

    print("ChromeDriver:", driver_version)

    download_url = (
        "https://storage.googleapis.com/"
        f"chrome-for-testing-public/{driver_version}"
        "/win64/chromedriver-win64.zip"
    )

    output_dir = Path(download_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    driver_path = output_dir / "chromedriver.exe"

    if driver_path.exists() and not overwrite:
        print("chromedriver already exists.")
        return driver_path

    with tempfile.TemporaryDirectory() as tmp:

        zip_file = Path(tmp) / "chromedriver.zip"

        r = requests.get(download_url, stream=True)
        r.raise_for_status()

        with open(zip_file, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)

        with zipfile.ZipFile(zip_file) as z:
            z.extractall(tmp)

        extracted = (
            Path(tmp)
            / "chromedriver-win64"
            / "chromedriver.exe"
        )

        shutil.copy2(extracted, driver_path)

    print("Downloaded:", driver_path)

    return driver_path


if __name__ == "__main__":
    download_chromedriver()