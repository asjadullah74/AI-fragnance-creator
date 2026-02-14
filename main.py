from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
import os
import pytesseract
from PIL import Image
import smtplib

app = FastAPI()

# Pricing dictionary
pricing = {
    "Simple": {50: (750, 1000)},
    "Classic": {50: (1500, 2850), 100: (2200, 3850), 150: (3500, 5000)},
    "Luxe": {50: (3500,), 100: (4500,), 150: (6000,)}
}

# Bank details
BANK_ACCOUNT = "03159700312"
BANK_NAME = "NayaPay"
ACCOUNT_HOLDER = "Asjad Ullah Khan"

# Folders
STATIC_FOLDER = "static"
CUSTOMER_FOLDER = "customer_payments"
os.makedirs(STATIC_FOLDER, exist_ok=True)
os.makedirs(CUSTOMER_FOLDER, exist_ok=True)

@app.get("/")
def home():
    return {"message": "Welcome to THE PERFUME EDIT AI Fragrance Creator"}

# Pricing endpoint
@app.get("/pricing/{category}/{size}")
def get_price(category: str, size: int):
    if category not in pricing or size not in pricing[category]:
        return {"error": "Invalid category or size"}
    return {"category": category, "size": size, "price": pricing[category][size]}

# Serve QR code image directly (your uploaded NayaPay QR)
@app.get("/qr")
def get_qr():
    return FileResponse(f"{STATIC_FOLDER}/nayapay_qr.png")

# Upload screenshot and verify payment using OCR
@app.post("/verify-payment")
async def verify_payment(file: UploadFile = File(...)):
    # Save screenshot in customer_payments folder
    file_path = os.path.join(CUSTOMER_FOLDER, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # OCR extraction
    img = Image.open(file_path)
    text = pytesseract.image_to_string(img)

    # Verification: check if account + holder name appear in screenshot
    if BANK_ACCOUNT in text or ACCOUNT_HOLDER in text:
        # Send confirmation emails
        # send_confirmation_email("customer@example.com")
         #send_order_email("asjadullah74@gmail.com")
        return {
            "status": "success",
            "message": "Payment verified",
            "file_saved": file_path,
            "ocr_text": text
        }
    else:
        return {
            "status": "failed",
            "message": "Payment not verified",
            "file_saved": file_path,
            "ocr_text": text
        }

# Email functions (use Gmail App Password, not normal password)
def send_confirmation_email(customer_email):
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login("asjadullah74@gmail.com", "your_app_password")
    message = f"""Subject: Order Confirmation

Your order is confirmed! Payment received in {BANK_NAME} account {BANK_ACCOUNT}.
Thank you for choosing THE PERFUME EDIT."""
    server.sendmail("asjadullah74@gmail.com", customer_email, message)
    server.quit()

def send_order_email(owner_email):
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login("asjadullah74@gmail.com", "your_app_password")
    message = f"""Subject: New Order Received

A new order has been placed. Please check the customer_payments folder.
Bank: {BANK_NAME}
Account: {BANK_ACCOUNT}
Name: {ACCOUNT_HOLDER}"""
    server.sendmail("asjadullah74@gmail.com", owner_email, message)
    server.quit()
