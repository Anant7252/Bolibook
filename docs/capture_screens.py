import os
import time
from playwright.sync_api import sync_playwright

os.makedirs('d:/bolibook/docs/screenshots', exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width': 1366, 'height': 768})
    
    # 1. Main Dashboard (Hindi default)
    page.goto('http://localhost:5173')
    page.wait_for_timeout(1500)
    page.screenshot(path='d:/bolibook/docs/screenshots/dashboard_hindi.png')
    print('1. Dashboard (Hindi) captured')

    # 2. English Mode
    try:
        page.get_by_text('English', exact=True).click()
        page.wait_for_timeout(600)
        page.screenshot(path='d:/bolibook/docs/screenshots/dashboard_english.png')
        print('2. Dashboard (English) captured')
    except Exception as e:
        print('Error clicking English:', e)

    # 3. Enter a realistic split transaction
    try:
        textarea = page.locator('textarea').first
        textarea.fill('Ramesh ne 500 rupaye ka rashan liya, 250 nagad diye aur 250 udhaar')
        page.wait_for_timeout(500)
        # Click the submit button inside voice bar
        submit_btn = page.locator('button').filter(has=page.locator('svg')).all()
        # Find the one that submits
        for btn in submit_btn:
            box = btn.bounding_box()
            tbox = textarea.bounding_box()
            if box and tbox and abs(box['y'] - tbox['y']) < 60 and box['x'] > tbox['x']:
                btn.click()
                print('Clicked submit button!')
                break
        page.wait_for_timeout(2500)
        page.screenshot(path='d:/bolibook/docs/screenshots/voice_transaction_result.png')
        print('3. Voice transaction result captured')
    except Exception as e:
        print('Error processing voice transaction:', e)

    # 4. Scroll down to show Customer Ledger & Recent Transactions
    try:
        page.evaluate('window.scrollTo(0, 500)')
        page.wait_for_timeout(800)
        page.screenshot(path='d:/bolibook/docs/screenshots/ledger_table.png')
        print('4. Ledger table captured')
    except Exception as e:
        print('Error capturing ledger:', e)

    # 5. Check if there is a thermal receipt or receipt button
    try:
        receipt_btn = page.get_by_role('button', name='Parchi').or_(page.get_by_role('button', name='Receipt')).or_(page.locator('button:has-text("रसीद")')).or_(page.locator('button:has-text("Receipt")'))
        if receipt_btn.count() > 0:
            receipt_btn.first.click()
            page.wait_for_timeout(800)
            page.screenshot(path='d:/bolibook/docs/screenshots/thermal_receipt.png')
            print('5. Thermal receipt captured')
    except Exception as e:
        print('Receipt check:', e)

    browser.close()
    print('All screenshots completed!')
