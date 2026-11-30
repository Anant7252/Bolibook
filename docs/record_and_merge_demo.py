"""
BoliBook Demo Video Recorder
- Triggers real voice commands through the app
- Waits for ConfirmationModal (.fixed) to appear before continuing
- Keeps modal on screen while audio explains it, then clicks confirm
- Merges with clean user audio track
"""
import os
import time
import subprocess
from playwright.sync_api import sync_playwright

AUDIO_FILE  = "d:/bolibook/Generated Audio November 30, 2026 - 2_04AM.wav"
TEMP_VIDEO_DIR = "d:/bolibook/docs/temp_recording"
FINAL_VIDEO    = "d:/bolibook/BoliBook_Demo_Video.mp4"
FFMPEG_EXE     = "d:/bolibook/backend/.venv/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"

os.makedirs(TEMP_VIDEO_DIR, exist_ok=True)

def wait_until(start_time, target_seconds, page=None):
    elapsed   = time.time() - start_time
    remaining = target_seconds - elapsed
    if remaining > 0:
        if page:
            page.wait_for_timeout(int(remaining * 1000))
        else:
            time.sleep(remaining)

def wait_for_modal(page, timeout_ms=8000):
    """Wait for confirmation modal to appear, return True if found."""
    try:
        page.wait_for_selector('.fixed', state='visible', timeout=timeout_ms)
        return page.locator('.fixed').count() > 0
    except Exception:
        return False

def close_any_modal(page):
    """Close any open modal via Escape."""
    try:
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
    except Exception:
        pass

print("Starting BoliBook Voice-First Demo Recording...")

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"]
    )
    context = browser.new_context(
        record_video_dir=TEMP_VIDEO_DIR,
        record_video_size={"width": 1280, "height": 720},
        viewport={"width": 1280, "height": 720},
        permissions=["microphone"]
    )
    page = context.new_page()

    # --- Load app and reset to clean demo data ---
    page.goto("http://127.0.0.1:5173")
    page.wait_for_timeout(2000)

    reset_btn = page.locator('button:has-text("Data Reset")')
    if reset_btn.count() > 0:
        reset_btn.first.click()
        page.wait_for_timeout(300)
    demo_btn = page.locator('button:has-text("Demo Data Load")')
    if demo_btn.count() > 0:
        demo_btn.first.click()
        page.wait_for_timeout(600)

    # ========================================================
    # MASTER CLOCK — synced to audio duration 02:22.77
    # ========================================================
    start_time = time.time()
    print(f"Master clock started at t=0.0s")

    # ----------------------------------------------------------
    # [00:00 – 00:20] Intro: Header & tagline visible
    # ----------------------------------------------------------
    wait_until(start_time, 4.0,  page)
    page.mouse.move(640, 60)   # Brand title
    wait_until(start_time, 10.0, page)
    page.mouse.move(280, 160)  # Today's Sales card
    wait_until(start_time, 16.0, page)
    page.mouse.move(640, 160)  # Udhaar Given card

    # ----------------------------------------------------------
    # [00:20 – 00:38] Problem: Paper ledgers → 13M kirana stores
    # ----------------------------------------------------------
    wait_until(start_time, 22.0, page)
    page.mouse.move(960, 160)  # Payments Received card
    wait_until(start_time, 27.0, page)
    page.evaluate("window.scrollTo({top: 420, behavior: 'smooth'})")
    wait_until(start_time, 33.0, page)
    page.mouse.move(450, 480)  # Hover customer names

    # ----------------------------------------------------------
    # [00:38 – 00:52] Rush-hour typing → voice first!
    # ----------------------------------------------------------
    wait_until(start_time, 40.0, page)
    page.mouse.move(800, 480)
    wait_until(start_time, 45.0, page)
    page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
    wait_until(start_time, 50.0, page)
    page.mouse.move(640, 310)   # Over the big Mic button

    # ==========================================================
    # [00:55.5 – 01:00.8]  VOICE COMMAND 1
    # "Ramesh ne 500 rupaye ka rashan liya, 250 nagad diye aur 250 udhaar"
    # ==========================================================
    wait_until(start_time, 54.5, page)
    page.mouse.move(640, 310)

    wait_until(start_time, 55.2, page)
    page.evaluate("window.__startVoiceRecording('Ramesh ne...')")
    print("[00:55.2] Mic activated — Command 1 starting")

    wait_until(start_time, 56.5, page)
    page.evaluate("window.__updateVoiceSpeech('Ramesh ne 500 rupaye...', 1)")
    wait_until(start_time, 58.0, page)
    page.evaluate("window.__updateVoiceSpeech('Ramesh ne 500 rupaye ka rashan liya, 250 nagad...', 2)")
    wait_until(start_time, 59.8, page)
    page.evaluate("window.__updateVoiceSpeech('Ramesh ne 500 rupaye ka rashan liya, 250 nagad diye aur 250 udhaar', 3)")

    wait_until(start_time, 60.5, page)
    page.evaluate("window.__finishVoiceRecording('Ramesh ne 500 rupaye ka rashan liya, 250 nagad diye aur 250 udhaar')")
    print("[01:00.5] Finished Command 1 — waiting for ConfirmationModal...")

    # ----------------------------------------------------------
    # [01:01.0 – 01:21.5]  EXPLANATION: Split Udhaar Breakdown
    # Keep modal visible while audio explains ₹500 / ₹250 / ₹250
    # ----------------------------------------------------------
    modal_found = wait_for_modal(page, timeout_ms=8000)
    if modal_found:
        print(f"[t={time.time()-start_time:.1f}s] ConfirmationModal visible! Highlighting breakdown...")
        # Hover slowly over modal amounts
        page.mouse.move(640, 240)   # Total ₹500
        wait_until(start_time, 65.0, page)
        page.mouse.move(640, 290)   # ₹250 cash breakdown
        wait_until(start_time, 69.0, page)
        page.mouse.move(640, 340)   # ₹250 udhaar breakdown
        wait_until(start_time, 72.5, page)
        page.mouse.move(640, 390)   # Over the confirm button

        # Click "हाँ, आंशिक उधार दर्ज करें" at t=73.0s
        wait_until(start_time, 73.0, page)
        btn = page.locator('button:has-text("आंशिक उधार")')
        if btn.count() > 0:
            btn.first.click(force=True)
            print("[01:13.0] Clicked: हाँ, आंशिक उधार दर्ज करें — confetti!")
        else:
            # Fallback: press Escape to close
            close_any_modal(page)
            print("[01:13.0] Modal button not found, closed via Escape")
    else:
        print(f"[t={time.time()-start_time:.1f}s] WARNING: Modal did not appear for Command 1")

    # Scroll down to show new ledger entry
    wait_until(start_time, 76.0, page)
    page.evaluate("window.scrollTo({top: 280, behavior: 'smooth'})")
    wait_until(start_time, 78.0, page)
    page.mouse.move(500, 380)  # Ramesh updated row

    # Back up for Command 2
    wait_until(start_time, 80.0, page)
    page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")

    # ==========================================================
    # [01:21.5 – 01:27.0]  VOICE COMMAND 2
    # "2 kilo cheeni 45 rupaye kilo aur 1 liter tel 140 rupaye nagad sale likho"
    # ==========================================================
    wait_until(start_time, 81.0, page)
    page.mouse.move(640, 310)
    wait_until(start_time, 81.5, page)
    page.evaluate("window.__startVoiceRecording('2 kilo cheeni...')")
    print("[01:21.5] Mic activated — Command 2 starting")

    wait_until(start_time, 83.0, page)
    page.evaluate("window.__updateVoiceSpeech('2 kilo cheeni 45 rupaye kilo...', 2)")
    wait_until(start_time, 85.0, page)
    page.evaluate("window.__updateVoiceSpeech('2 kilo cheeni 45 rupaye kilo aur 1 liter tel 140 rupaye...', 3)")
    wait_until(start_time, 86.5, page)
    page.evaluate("window.__updateVoiceSpeech('2 kilo cheeni 45 rupaye kilo aur 1 liter tel 140 rupaye nagad sale likho', 4)")

    wait_until(start_time, 87.0, page)
    page.evaluate("window.__finishVoiceRecording('2 kilo cheeni 45 rupaye kilo aur 1 liter tel 140 rupaye nagad sale likho')")
    print("[01:27.0] Finished Command 2 — waiting for ConfirmationModal...")

    # ----------------------------------------------------------
    # [01:27.0 – 01:44.5]  EXPLANATION: Multi-Item ₹90 + ₹140 = ₹230
    # Keep modal visible while audio explains Sugar + Oil
    # ----------------------------------------------------------
    modal_found2 = wait_for_modal(page, timeout_ms=8000)
    if modal_found2:
        print(f"[t={time.time()-start_time:.1f}s] ConfirmationModal visible for Command 2!")
        page.mouse.move(640, 260)  # Sugar 2kg = ₹90
        wait_until(start_time, 92.0, page)
        page.mouse.move(640, 300)  # Oil 1L = ₹140
        wait_until(start_time, 95.0, page)
        page.mouse.move(640, 345)  # Total ₹230
        wait_until(start_time, 97.0, page)
        page.mouse.move(640, 400)  # Over नकद मिला button

        # Click "नकद मिला (Mark as Paid)" at t=97.5s
        wait_until(start_time, 97.5, page)
        btn2 = page.locator('button:has-text("नकद मिला")')
        if btn2.count() > 0:
            btn2.first.click(force=True)
            print("[01:37.5] Clicked: नकद मिला — Cash sale confirmed!")
        else:
            close_any_modal(page)
            print("[01:37.5] नकद मिला not found, closed modal")
    else:
        print(f"[t={time.time()-start_time:.1f}s] WARNING: Modal did not appear for Command 2")

    # Scroll to show updated ledger
    wait_until(start_time, 101.0, page)
    page.evaluate("window.scrollTo({top: 150, behavior: 'smooth'})")
    page.mouse.move(450, 300)

    wait_until(start_time, 103.5, page)
    page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")

    # ==========================================================
    # [01:44.8 – 01:46.8]  VOICE COMMAND 3
    # "Ramesh ka hisaab dikhao"  → Disambiguation Card
    # ==========================================================
    wait_until(start_time, 104.5, page)
    page.mouse.move(640, 310)
    wait_until(start_time, 104.8, page)
    page.evaluate("window.__startVoiceRecording('Ramesh ka...')")
    print("[01:44.8] Mic activated — Command 3 (disambiguation)")

    wait_until(start_time, 105.8, page)
    page.evaluate("window.__updateVoiceSpeech('Ramesh ka hisaab dikhao', 1)")
    wait_until(start_time, 106.8, page)
    page.evaluate("window.__finishVoiceRecording('Ramesh ka hisaab dikhao')")
    print("[01:46.8] Finished Command 3 — waiting for Clarification Card...")

    # ----------------------------------------------------------
    # [01:47.0 – 01:58.5]  EXPLANATION: Disambiguation Card
    # Shows "Ramesh Kumar" vs "Ramesh Sahu" buttons
    # ----------------------------------------------------------
    page.wait_for_timeout(2000)
    page.mouse.move(520, 340)  # Hover Ramesh Kumar
    wait_until(start_time, 112.5, page)
    page.mouse.move(760, 340)  # Hover Ramesh Sahu

    # Click Ramesh Kumar at t=114.0s
    wait_until(start_time, 114.0, page)
    ramesh_btn = page.locator('button:has-text("Ramesh Kumar")')
    if ramesh_btn.count() > 0:
        ramesh_btn.first.click(force=True)
        print("[01:54.0] Selected: Ramesh Kumar!")
    else:
        # Try any disambiguation button
        any_btn = page.locator('.clarification-card button, [class*=clarif] button')
        if any_btn.count() > 0:
            any_btn.first.click(force=True)
        print("[01:54.0] Clicked first disambiguation button")

    # ==========================================================
    # [01:58.8 – 02:08.5]  THERMAL RECEIPT & WHATSAPP
    # ==========================================================
    wait_until(start_time, 118.5, page)
    page.evaluate("window.scrollTo({top: 280, behavior: 'smooth'})")

    wait_until(start_time, 119.2, page)
    # Look for receipt button in the table
    parchi_btn = page.locator('button:has-text("रसीद")').or_(page.locator('button:has-text("Receipt")'))
    if parchi_btn.count() > 0:
        parchi_btn.first.click(force=True)
        print("[01:59.2] Opened Digital Thermal Receipt!")
    else:
        print("[01:59.2] Receipt button not found, continuing...")

    wait_until(start_time, 122.0, page)
    page.mouse.move(640, 340)  # Hover over receipt items
    wait_until(start_time, 125.0, page)
    page.mouse.move(540, 480)  # WhatsApp Share button

    # Close receipt modal at t=127.5s
    wait_until(start_time, 127.5, page)
    try:
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)
        print("[02:07.5] Closed Receipt Modal")
    except Exception:
        pass

    # ==========================================================
    # [02:08.5 – 02:22.7]  CONCLUSION — Full Dashboard
    # ==========================================================
    wait_until(start_time, 129.0, page)
    page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
    wait_until(start_time, 134.0, page)
    page.mouse.move(640, 160)  # Updated summary cards
    wait_until(start_time, 138.0, page)
    page.evaluate("window.scrollTo({top: 250, behavior: 'smooth'})")
    page.mouse.move(640, 400)
    wait_until(start_time, 140.5, page)
    page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
    page.mouse.move(640, 80)

    wait_until(start_time, 143.0, page)
    elapsed = time.time() - start_time
    print(f"Recording complete at t={elapsed:.1f}s")

    context.close()
    browser.close()

# ============================================================
# FIND RAW WebM VIDEO
# ============================================================
webm_files = [f for f in os.listdir(TEMP_VIDEO_DIR) if f.endswith(".webm")]
if not webm_files:
    raise FileNotFoundError("No .webm recorded file found in " + TEMP_VIDEO_DIR)

raw_video_path = os.path.join(TEMP_VIDEO_DIR, sorted(webm_files)[-1])
print(f"\nRaw video: {raw_video_path}")

# ============================================================
# MERGE VIDEO + AUDIO with FFmpeg
# ============================================================
print("Merging video + audio with FFmpeg...")
cmd = [
    FFMPEG_EXE, "-y",
    "-i", raw_video_path,
    "-i", AUDIO_FILE,
    "-c:v", "libx264",
    "-preset", "fast",
    "-crf", "18",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    FINAL_VIDEO
]

result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
if result.returncode == 0:
    size_mb = os.path.getsize(FINAL_VIDEO) / (1024 * 1024)
    print(f"\nSUCCESS! Video saved: {FINAL_VIDEO}")
    print(f"File size: {size_mb:.2f} MB")
else:
    print("FFmpeg FAILED:", result.stderr[-600:])
