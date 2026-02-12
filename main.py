from fastapi import FastAPI, UploadFile, Form
import qrcode
import smtplib
import os

app = FastAPI()

# Pricing dictionary
pricing = {
    "Simple": {50: (750, 1000)},
    "Classic": {50: (1500, 2850), 100: (2200, 3850), 150: (3500, 5000)},
    "Luxe": {50: (3500,), 100: (4500,), 150: (6000,)}
}

# Your bank details
BANK_ACCOUNT = "03159700312"
BANK_NAME = "NayaPay"
ACCOUNT_HOLDER = "Asjad Ullah Khan"

@app.get("/")
def home():
    return {"message": "Welcome to THE PERFUME EDIT AI Fragrance Creator"}

@app.get("/pricing/{category}/{size}")
def get_price(category: str, size: int):
    if category not in pricing or size not in pricing[category]:
        return {"error": "Invalid category or size"}
    return {"category": category, "size": size, "price": pricing[category][size]}

@app.get("/generate_qr")
def generate_qr():
    # Generate QR code with NayaPay details
    payment_info = f"Bank: {BANK_NAME}\nAccount: {BANK_ACCOUNT}\nName: {ACCOUNT_HOLDER}"
    img = qrcode.make(payment_info)
    os.makedirs("static", exist_ok=True)
    file_path = "static/payment_qr.png"
    img.save(file_path)
    return {"message": "QR code generated", "file": file_path}

@app.post("/verify_payment")
async def verify_payment(file: UploadFile, amount: int = Form(...)):
    os.makedirs("screenshots", exist_ok=True)
    file_path = f"screenshots/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())

    if amount > 0:
        send_confirmation_email("customer@example.com")
        send_order_email("asjadullah74@gmail.com")
        return {"status": "Payment Verified", "file_saved": file_path}
    return {"status": "Payment Failed"}

def send_confirmation_email(customer_email):
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    # ⚠️ Use your Gmail App Password here, not your normal password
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

A new order has been placed. Please check the payment screenshots folder.
Bank: {BANK_NAME}
Account: {BANK_ACCOUNT}
Name: {ACCOUNT_HOLDER}"""
    server.sendmail("asjadullah74@gmail.com", owner_email, message)
    server.quit()

