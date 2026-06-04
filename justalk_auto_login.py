"""
JusTalk Auto Login - v3 (Robust)
================================
Automates JusTalk login on MuMu emulator via uiautomator2.
Handles already-logged-in state by signing out first.
"""
import uiautomator2 as u2
import time
import os
import sys

ID = os.environ.get("JUSTALK_ID", "huqiaomu")
PW = os.environ.get("JUSTALK_PASSWORD", "qazwsx")


class JusTalkLogin:
    def __init__(self):
        self.d = u2.connect("127.0.0.1:16384")
        self.d.implicitly_wait(6)

    def is_logged_in(self):
        """Check if already logged in (on main screen)."""
        # If on main screen, EditTexts are not visible
        # and we can see chat/contact elements
        try:
            # Login screen has "JusTalk ID" label or "登录" button
            login = self.d(text="JusTalk ID").exists(timeout=1)
            landing = self.d(text="登录", clickable=True).exists(timeout=1)
            return not login and not landing
        except:
            return True  # Assume logged in

    def logout_if_needed(self):
        """Sign out if already logged in."""
        if not self.is_logged_in():
            print("  Already on login screen")
            return

        print("  Already logged in - signing out...")
        # Navigate to settings
        try:
            # First, look for settings/profile icon (usually top-right gear or avatar)
            for desc in ["Settings", "More options", "Menu"]:
                el = self.d(description=desc)
                if el.exists:
                    el.click()
                    time.sleep(1)
                    break

            # Look for "Sign Out" or "Log Out" or "退出登录"
            signout = self.d(textMatches="(?i)(sign out|log out|logout|退出登录|退出)")
            if signout.exists:
                signout.click()
                time.sleep(1)

                # Confirm dialog
                confirm = self.d(textMatches="(?i)(确认|confirm|ok|yes|确定)")
                if confirm.exists:
                    confirm.click()
                    time.sleep(2)
                print("  Signed out")
                return
        except Exception as e:
            print(f"  Sign out failed: {e}")

        # Force restart as fallback
        print("  Force restarting...")
        self.d.app_stop("com.juphoon.justalk")
        time.sleep(1)

    def run(self):
        print("=" * 50)
        print("JusTalk Auto Login v3")
        print("=" * 50)
        print(f"Account: {ID}")

        # Step 0: Ensure logged out
        print("\n[0] Ensuring logged out state...")
        self.logout_if_needed()

        # Step 1: Start JusTalk
        print("\n[1] Starting JusTalk...")
        self.d.app_start("com.juphoon.justalk")
        time.sleep(6)

        # Step 2: Click "登录" on landing page
        print("\n[2] Looking for login entry...")
        clicked = False
        for attempt in range(8):
            btn = self.d(text="登录", clickable=True)
            if btn.exists:
                btn.click()
                print("  Clicked '登录'")
                clicked = True
                break
            # Also try at known coordinates if button not found by text
            self.d.click(960, 900)  # Bottom area of landing page
            time.sleep(1)
            btn = self.d(text="登录", clickable=True)
            if btn.exists:
                btn.click()
                print("  Clicked '登录' (coord)")
                clicked = True
                break
            time.sleep(1)

        if not clicked:
            print("  WARNING: '登录' button not found")

        time.sleep(3)

        # Step 3: Check we're on login screen
        print("\n[3] On login screen...")
        edit_texts = self.d(className="android.widget.EditText")
        if edit_texts.count < 2:
            print(f"  WARNING: Only {edit_texts.count} EditText fields found")
            # Dump current UI for debugging
            for el in self.d(clickable=True):
                txt = (el.get_text() or "").strip()
                if txt:
                    print(f"    UI: '{txt}'")

        # Step 4: Enter ID
        print(f"\n[4] Entering ID: {ID}")
        time.sleep(1)
        et = self.d(className="android.widget.EditText")
        if et.count > 0:
            et[0].click()
            time.sleep(0.3)
            et[0].set_text(ID)
            print("  OK")
        else:
            # Fallback: click at known ID field position
            self.d.click(960, 340)
            time.sleep(0.3)
            self.d.send_keys(ID)
            print("  OK (coord fallback)")

        # Step 5: Enter password
        print(f"\n[5] Entering password...")
        et = self.d(className="android.widget.EditText")
        if et.count > 1:
            et[1].click()
            time.sleep(0.3)
            et[1].set_text(PW)
            print("  OK")
        else:
            self.d.click(960, 460)
            time.sleep(0.3)
            self.d.send_keys(PW)
            print("  OK (coord fallback)")

        # Step 6: Hide keyboard and submit
        print("\n[6] Hiding keyboard and submitting...")
        self.d.press("back")
        time.sleep(1.5)

        # Click login button (try multiple methods)
        btn_found = False
        # Method 1: text match
        for label in ["登录", "Sign In", "Log In", "Login"]:
            el = self.d(text=label)
            if el.exists:
                b = el.bounds()
                cx = (b[0] + b[2]) // 2
                cy = (b[1] + b[3]) // 2
                self.d.click(cx, cy)
                print(f"  Clicked '{label}' at ({cx},{cy})")
                btn_found = True
                break

        if not btn_found:
            # Method 2: known position
            self.d.click(960, 622)
            print("  Clicked at known button position (960,622)")

        # Wait for response
        time.sleep(5)

        # Step 7: Verify
        print("\n[7] Verifying...")
        time.sleep(2)

        # Success: no longer on login screen
        is_login = (
            self.d(text="JusTalk ID").exists(timeout=1) or
            self.d(text="登录", clickable=True).exists(timeout=1)
        )

        if not is_login:
            print("\n  SUCCESS - Login completed!")
            print(f"  Logged in as: {ID}")
            print("=" * 50)
            return True
        else:
            print("\n  Still on login screen - may have failed")
            # Check errors
            for kw in ["错误", "失败", "error", "fail"]:
                try:
                    if self.d(textMatches=f"(?i){kw}").exists(timeout=1):
                        print(f"  Found error: {self.d(textMatches='(?i){kw}').get_text()}")
                        break
                except:
                    pass
            return False


if __name__ == "__main__":
    bot = JusTalkLogin()
    success = bot.run()
    sys.exit(0 if success else 1)
