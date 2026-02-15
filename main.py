from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse
import os
import pytesseract
from PIL import Image
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

app = FastAPI()

# Pricing dictionary (updated values)
pricing = {
    "Simple": {50: (999,)},  # size 50 → 999 PKR
    "Classic": {
        50: (2850,),   # size 50 → 2850 PKR
        100: (3850,),  # size 100 → 3850 PKR
        150: (4850,)   # size 150 → 4850 PKR
    },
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

# Load SendGrid API key from environment
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")

@app.get("/")
def home():
    return {"message": "Welcome to THE PERFUME EDIT AI Fragrance Creator"}

# Pricing endpoint
@app.get("/pricing/{category}/{size}")
def get_price(category: str, size: int):
    if category not in pricing or size not in pricing[category]:
        return {"error": "Invalid category or size"}
    return {
        "category": category,
        "size": size,
        "price": [f"{p} PKR" for p in pricing[category][size]]
    }

# Serve QR code image directly (your uploaded NayaPay QR)
@app.get("/qr")
def get_qr():
    return FileResponse(f"{STATIC_FOLDER}/nayapay_qr.png")

# Upload screenshot and verify payment using OCR
@app.post("/verify-payment")
async def verify_payment(
    file: UploadFile = File(...),
    category: str = Form(...),
    size: int = Form(...)
):
    # Save screenshot in customer_payments folder
    file_path = os.path.join(CUSTOMER_FOLDER, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # OCR extraction
    img = Image.open(file_path).convert("L")  # grayscale for better accuracy
    text = pytesseract.image_to_string(img, config="--psm 6")

    # Verification: check if account + holder name appear in screenshot
    if BANK_ACCOUNT in text or ACCOUNT_HOLDER in text:
        product_info = None
        if category in pricing and size in pricing[category]:
            product_info = {
                "category": category,
                "size": size,
                "price": [f"{p} PKR" for p in pricing[category][size]]
            }

        # Safe email sending (won’t break verification if email fails)
        try:
            send_confirmation_email("customer@example.com", product_info)
            send_order_email("asjadullah74@gmail.com", product_info)
        except Exception as e:
            print("Email sending failed:", e)

        return {
            "status": "success",
            "message": "Payment verified",
            "file_saved": file_path,
            "ocr_text": text,
            "product": product_info
        }
    else:
        return {
            "status": "failed",
            "message": "Payment not verified",
            "file_saved": file_path,
            "ocr_text": text
        }

# Email functions using SendGrid
def send_confirmation_email(customer_email, product_info=None):
    product_line = f"\nYour order: {product_info}" if product_info else ""
    message = Mail(
        from_email="asjadullah74@gmail.com",
        to_emails=customer_email,
        subject="Order Confirmation",
        plain_text_content=f"Your order is confirmed! Payment received in {BANK_NAME} account {BANK_ACCOUNT}.{product_line}"
    )
    sg = SendGridAPIClient(SENDGRID_API_KEY)
    sg.send(message)

def send_order_email(owner_email, product_info=None):
    product_line = f"\nOrder details: {product_info}" if product_info else ""
    message = Mail(
        from_email="asjadullah74@gmail.com",
        to_emails=owner_email,
        subject="New Order Received",
        plain_text_content=f"A new order has been placed. Please check the customer_payments folder.\nBank: {BANK_NAME}\nAccount: {BANK_ACCOUNT}\nName: {ACCOUNT_HOLDER}{product_line}"
    )
    sg = SendGridAPIClient(SENDGRID_API_KEY)
    sg.send(message)
