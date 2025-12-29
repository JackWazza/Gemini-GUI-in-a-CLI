import time
import sys
import platform
import ctypes
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from rich.console import Console, Theme
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich.spinner import Spinner

# Configs
CUSTOM_THEME = Theme({
    "info": "dim cyan",
    "warning": "yellow",
    "error": "bold red",
    "prompt": "bold bright_green",
    "user_box": "green",
    "gemini_box": "purple",
    "gemini_title": "bold italic purple",
})

class GeminiCLI:
    def __init__(self):
        if platform.system() == "Windows":
            try:
                kernel32 = ctypes.windll.kernel32
                hOut = kernel32.GetStdHandle(-11)
                out_mode = ctypes.c_ulong()
                kernel32.GetConsoleMode(hOut, ctypes.byref(out_mode))
                out_mode.value |= 0x0004 
                kernel32.SetConsoleMode(hOut, out_mode)
            except Exception:
                pass 

        self.console = Console(theme=CUSTOM_THEME, force_terminal=True, color_system="truecolor")
        self.driver = None
        
        self.SEL_RESPONSE = "model-response"
        self.SEL_INPUT = "div[contenteditable='true']"
        self.SEL_CLOSE_BTNS = "button[aria-label='Close'], button[data-test-id='close-button']"
        
    def _print_banner(self):
        self.console.clear()
        banner_text = Text(" GEMINI CLI ", style="bold black on white", justify="center")
        sub_text = Text(f" OS: {platform.system()} | Python: {platform.python_version()}", style="dim white")
        
        self.console.print(Panel(
            Align.center(Text.assemble(banner_text, "\n", sub_text)),
            border_style="blue",
            padding=(1, 2)
        ))

    def start_browser(self):
        options = uc.ChromeOptions()
        options.add_argument("--no-first-run")
        options.add_argument("--headless=new") 
        options.add_argument("--disable-gpu") 
        
        with self.console.status("[bold yellow]Initializing Neural Link...[/bold yellow]", spinner="bouncingBall"):
            try:
                self.driver = uc.Chrome(options=options)
                self.driver.get("https://gemini.google.com/app")
                self._handle_initial_popups()
                self.console.print("[bold green]✔  System Online.[/bold green]")
            except Exception as e:
                self.console.print(f"[error]Startup Failed:[/error] {e}")
                self.shutdown()

    def _handle_initial_popups(self):
        try:
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, self.SEL_INPUT))
            )
            try:
                buttons = self.driver.find_elements(By.TAG_NAME, "button")
                for btn in buttons:
                    text = btn.text.lower()
                    if "agree" in text or "chat" in text or "close" in text:
                        self.driver.execute_script("arguments[0].click();", btn)
                        break
            except:
                pass
        except TimeoutException:
            raise Exception("Timed out waiting for Gemini to load.")

    def _get_response_count(self):
        if not self.driver: return 0
        return len(self.driver.find_elements(By.CSS_SELECTOR, self.SEL_RESPONSE))

    def _get_specific_response(self, index):
        try:
            responses = self.driver.find_elements(By.CSS_SELECTOR, self.SEL_RESPONSE)
            if len(responses) > index:
                return responses[index].text.strip()
            return None
        except:
            return None

    def _send_message(self, text):
        try:
            try:
                overlays = self.driver.find_elements(By.CSS_SELECTOR, self.SEL_CLOSE_BTNS)
                for btn in overlays:
                    self.driver.execute_script("arguments[0].click();", btn)
            except: pass

            chat_box = self.driver.find_element(By.CSS_SELECTOR, self.SEL_INPUT)
            self.driver.execute_script("arguments[0].focus();", chat_box)
            chat_box.clear()
            chat_box.send_keys(text)
            chat_box.send_keys(Keys.ENTER)
            return True
        except Exception as e:
            self.console.print(f"[error]Failed to send:[/error] {e}")
            return False

    def shutdown(self):
        if self.driver:
            try: self.driver.quit()
            except: pass
        sys.exit(0)

    def run(self):
        self._print_banner()
        self.start_browser()

        while True:
            try:
                self.console.print("\n[user_box]┌── User ──────────────────────────────────────[/user_box]")
                user_input = self.console.input("[user_box]│[/user_box] [prompt]>[/prompt] ")
                self.console.print("[user_box]└────────────────────────────────────────────[/user_box]")
                
                if user_input.lower() in ['exit', 'quit']:
                    break

                if not user_input.strip():
                    continue

                current_count = self._get_response_count()
                
                if not self._send_message(user_input):
                    continue

                try:
                    with self.console.status("[bold purple]Thinking...[/bold purple]", spinner="dots"):
                        WebDriverWait(self.driver, 20).until(
                            lambda d: self._get_response_count() > current_count
                        )
                except TimeoutException:
                    self.console.print("[error]No response received (Timeout).[/error]")
                    continue

                self._stream_response(target_index=current_count)

            except KeyboardInterrupt:
                self.console.print("\n[bold yellow]Interrupted.[/bold yellow]")
                break
        
        self.shutdown()

    def _stream_response(self, target_index):
        """
        Streams the response by calculating the difference (diff) between
        the current text and the previous text, and appending only the new characters.
        """
        full_text = ""
        is_generating = True
        last_change_time = time.time()
        
        self.console.print(f"\n[gemini_title]Gemini[/gemini_title]")
        self.console.print(f"[gemini_box]┌──────────────────────────────────────────────[/gemini_box]")
        
        sys.stdout.write("│ ") 

        while is_generating:
            new_text = self._get_specific_response(target_index)
            
            if new_text and len(new_text) > len(full_text):
                diff = new_text[len(full_text):]
                
                formatted_diff = diff.replace("\n", "\n│ ")
                
                sys.stdout.write(formatted_diff)
                sys.stdout.flush()
                
                full_text = new_text
                last_change_time = time.time()
            
            if full_text and (time.time() - last_change_time > 2.5):
                is_generating = False
            
            if time.time() - last_change_time > 60:
                is_generating = False

            time.sleep(0.1)
        
        print()
        self.console.print(f"[gemini_box]└──────────────────────────────────────────────[/gemini_box]")

if __name__ == "__main__":
    app = GeminiCLI()
    app.run()