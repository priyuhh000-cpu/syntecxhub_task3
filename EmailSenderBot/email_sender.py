import smtplib
import csv
import time
import logging
from email.message import EmailMessage
from email.utils import formataddr

# -------------------------------
# CONFIGURATION
# -------------------------------

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

SENDER_EMAIL = "chawlapriyanka577@gmail.com"
APP_PASSWORD = "qyoc efzo uspq mgze"

CSV_FILE = "recipients.csv"
ATTACHMENT_FILE = "report.pdf"

RETRY_LIMIT = 3
DELAY_BETWEEN_EMAILS = 2

# -------------------------------
# LOGGING SETUP
# -------------------------------

logging.basicConfig(
    filename="email_log.txt",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# -------------------------------
# CREATE EMAIL
# -------------------------------

def create_email(receiver_name, receiver_email):

    msg = EmailMessage()

    msg["Subject"] = "📊 Your Monthly Performance Report - March 2026"
    msg["From"] = formataddr(("Automation Report Bot", SENDER_EMAIL))
    msg["To"] = receiver_email

    # Plain text version (fallback)
    plain_text = f"""
Hello {receiver_name},

Please find attached your monthly performance report.

If you have any questions or need assistance, feel free to reply to this email.

Best regards,
Automation Report Bot
"""

    # HTML version with styling
    html_content = f"""
<html>
  <body style="font-family: Arial, sans-serif; color: #333;">
    <h2 style="color: #2E86C1;">Hello {receiver_name},</h2>
    <p>We are pleased to share your <strong>Monthly Performance Report</strong> for March 2026.</p>

    <p>Please find the detailed report attached to this email.</p>

    <hr style="border:none; border-top:1px solid #ccc;" />

    <p style="font-size: 0.9em;">
      If you have any questions or need help, just reply to this email.<br />
      We're here to support you!
    </p>

    <br/>

    <p style="font-weight: bold; color: #2E86C1;">Best regards,<br/>
    Automation Report Bot</p>

    <hr style="border:none; border-top:1px solid #eee;" />

    <p style="font-size: 0.8em; color: #999;">
      This is an automated email. Please do not reply directly to this address.
    </p>
  </body>
</html>
"""

    # Add plain and HTML versions
    msg.set_content(plain_text)
    msg.add_alternative(html_content, subtype="html")

    # Attach file
    try:
        with open(ATTACHMENT_FILE, "rb") as file:
            msg.add_attachment(
                file.read(),
                maintype="application",
                subtype="octet-stream",
                filename=ATTACHMENT_FILE
            )
    except Exception as e:
        logging.error(f"Attachment error: {e}")
        print("❌ Attachment error:", e)

    return msg

# -------------------------------
# SEND EMAIL
# -------------------------------

def send_email(receiver_name, receiver_email):

    for attempt in range(1, RETRY_LIMIT + 1):

        try:

            msg = create_email(receiver_name, receiver_email)

            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(SENDER_EMAIL, APP_PASSWORD)
                server.send_message(msg)

            print(f"✅ Email sent to {receiver_name} ({receiver_email})")
            logging.info(f"Email sent to {receiver_email}")

            return True

        except Exception as e:

            print(f"⚠ Attempt {attempt} failed for {receiver_email}")
            logging.error(f"Attempt {attempt} failed: {e}")

            time.sleep(5)

    print(f"❌ Failed to send email to {receiver_email}")
    logging.error(f"Failed to send email to {receiver_email}")

    return False

# -------------------------------
# READ CSV AND SEND EMAILS
# -------------------------------

def send_bulk_emails():

    success = 0
    total = 0

    try:

        with open(CSV_FILE, newline="", encoding="utf-8") as file:

            reader = csv.DictReader(file)

            for row in reader:

                total += 1

                name = row["name"]
                email = row["email"]

                print(f"\n📨 Preparing email for {name}")

                if send_email(name, email):
                    success += 1

                time.sleep(DELAY_BETWEEN_EMAILS)

        print("\n📊 Email Sending Summary")
        print("-----------------------")
        print(f"Total Recipients : {total}")
        print(f"Emails Sent      : {success}")
        print(f"Failed Emails    : {total - success}")

        logging.info(f"Summary: Sent {success}/{total}")

    except FileNotFoundError:

        print("❌ recipients.csv file not found")
        logging.error("CSV file not found")

    except KeyError:

        print("❌ CSV must contain 'name' and 'email' columns")
        logging.error("CSV column error")

    except Exception as e:

        print("❌ Error reading CSV:", e)
        logging.error(f"CSV Read Error: {e}")

# -------------------------------
# MAIN PROGRAM
# -------------------------------

if __name__ == "__main__":

    print("🚀 Starting Email Sender Bot...\n")

    send_bulk_emails()

    print("\n✅ Process Completed.")