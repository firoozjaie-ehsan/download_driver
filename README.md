# ChromeDriver Downloader

A lightweight Python utility to automatically download the correct ChromeDriver for Google Chrome.

## Features

* Detects the installed Google Chrome version automatically.
* Downloads the matching ChromeDriver.
* Supports downloading a specific ChromeDriver version.
* Supports downloading the latest ChromeDriver for a major Chrome version.
* Works on Windows.
* No Selenium dependency.

## Requirements

* Python 3.8+
* requests

Install dependencies:

```bash
pip install requests
```

## Usage

### Download the driver matching the installed Chrome

```python
from download import download_chromedriver

download_chromedriver()
```

### Download a specific ChromeDriver version

```python
download_chromedriver(
    version="145.0.7632.117"
)
```

### Download the latest driver for a major version

```python
download_chromedriver(
    version="145"
)
```

### Custom output directory

```python
download_chromedriver(
    download_dir="data/drivers"
)
```

## Function Parameters

| Parameter    | Description                                            |
| ------------ | ------------------------------------------------------ |
| version      | Chrome version (`None`, `"145"` or `"145.0.7632.117"`) |
| download_dir | Output directory                                       |
| overwrite    | Replace existing chromedriver.exe                      |

## Example

```python
from download import download_chromedriver

download_chromedriver(
    version="145.0.7632.117",
    download_dir="drivers"
)
```

## License

MIT


<!-- https://github.com/dreamshao/chromedriver                             لینک کمکی -->
<!-- https://raw.githubusercontent.com/dreamshao/chromedriver/refs/heads/main/158.0.8127.88%20chromedriver-win64.zip -->