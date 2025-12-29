# Gemini-GUI-in-a-CLI

A lightweight Python wrapper that pipes the Google Gemini web interface directly to your terminal. It runs a headless Chrome instance in the background to handle authentication and message routing, allowing for a free chat experience without API keys. This only supports **Gemini 3 Fast** (Or whatever Gemini Web uses as the default free model at the time).

## >_ What is this?

This tool is a browser automation script, not an official API client. It functions by:
1.  Launching a hidden (headless) instance of **Google Chrome**.
2.  Navigating to `gemini.google.com`.
3.  Injecting your terminal input into the web chat.
4.  Scraping the DOM for changes and streaming the AI's response back to your console in real-time.

## [?] Requirements

* **OS:** Windows, macOS, or Linux
* **Python:** 3.x
* **Browser:** Google Chrome (Must be installed on the system)
* **Dependencies:** `selenium`, `rich`, `undetected-chromedriver`
* **OS:** Any operating system you can install Chrome and Python on.

## $ Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/JackWazza/Gemini-GUI-in-a-CLI.git
    cd Gemini-GUI-in-a-CLI
    ```

2.  **Install dependencies:**
    You can use the provided batch file (Windows) or pip directly.
    ```bash
    pip install -r requirements.txt
    ```
    *(Windows Users: You can simply run `Install_Requirements.bat`)*


## > Run

Execute the wrapper script from within a terminal session to start chatting.

```bash
python Gemini_Wrapper.py
```

**First Run & Authentication
Headless Mode:** The script defaults to --headless=new for an invisible browser.

**Login:** If you are not logged in, the script **may** hang or fail to find the input box.

**Fix:** Temporarily comment out options.add_argument("--headless=new") in Gemini_Wrapper.py, run the script, log in to your Google account manually, and then restart the script in headless mode.

**⚙️ How it Works**
The core logic resides in **Gemini_Wrapper.py**:

**Bot Detection Bypass:** Uses undetected_chromedriver to navigate Google's bot checks.

**DOM Observation:** Instead of waiting for the entire response, the script monitors the chat container. It calculates the difference (diff) between the current text and the previous text frame-by-frame, printing only the new characters to create a smooth "typing" effect in your terminal.

**Windows Support:** Includes ctypes overrides to force ENABLE_VIRTUAL_TERMINAL_PROCESSING, ensuring ANSI colors and animations render correctly on cmd.exe and PowerShell.

**! Disclaimer
This project is for educational purposes. It interacts with the Google Gemini web application via automation, which may be subject to Google's Terms of Service. Please use responsibly.**

***MIT License | Copyright (c) 2025 Jack Warren***