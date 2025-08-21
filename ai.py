import requests
from groq import Groq
import time

# ---------------- CONFIG ----------------
TESTMAIL_API_KEY = '53938120-b7ba-4c76-92e4-9fb2d2c8028e'
TESTMAIL_NAMESPACE = 'zk25s'
TESTMAIL_EMAIL = 'zk25s.vortexsmp@imbox.testmail.app'

AI_API_KEY = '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'
AI_MODEL = 'openai/gpt-oss-120b'

CHECK_INTERVAL = 30  # seconds

processed_email_ids = set()

# Initialize AI client
client = Groq(api_key=AI_API_KEY)

# ---------------- FETCH EMAILS ----------------
def fetch_emails():
    url = f'https://api.testmail.app/api/json/getMessages?namespace={TESTMAIL_NAMESPACE}&apiKey={TESTMAIL_API_KEY}'
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        print("Error fetching emails:", response.status_code)
        return []

# ---------------- AI RESPONSE ----------------
def generate_ai_response(subject, body):
    prompt = f"""
You are a professional staff member of VortexSMP Minecraft server.
A user sent this message: "{subject} - {body}"
Respond responsibly, politely, and professionally.
Handle sensitive topics like bullying, rule violations, or disputes with care.
Include helpful advice, server rules, or resources if appropriate.
Make your response clear, professional, and polite.
"""
    try:
        completion = client.chat.completions.create(
            model=AI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=1,
            max_completion_tokens=8192,
            top_p=1,
            reasoning_effort="medium",
            stream=False
        )
        return completion.choices[0].message.content
    except Exception as e:
        print("AI error:", e)
        return "Hi! Thank you for contacting VortexSMP. We'll get back to you shortly."

# ---------------- SEND EMAIL VIA TESTMAIL ----------------
def send_email_via_testmail(to_email, subject, body):
    url = f'https://api.testmail.app/api/json/send'
    payload = {
        "namespace": TESTMAIL_NAMESPACE,
        "apiKey": TESTMAIL_API_KEY,
        "from": TESTMAIL_EMAIL,
        "to": to_email,
        "subject": subject,
        "body": body
    }
    response = requests.post(url, json=payload)
    if response.status_code == 200:
        print(f"Reply sent to {to_email}")
    else:
        print("Error sending reply:", response.status_code, response.text)

# ---------------- AUTO-RESPONDER ----------------
def auto_responder():
    emails = fetch_emails()
    for email in emails:
        email_id = email.get('id')
        if email_id not in processed_email_ids:
            sender = email.get('from')
            subject = email.get('subject', '')
            body = email.get('body', '')

            print(f"Processing email from {sender} - Subject: {subject}")

            # Generate AI reply
            ai_reply = generate_ai_response(subject, body)

            # Send reply back via Testmail
            send_email_via_testmail(sender, f"Re: {subject}", ai_reply)

            # Mark as processed
            processed_email_ids.add(email_id)

# ---------------- RUN BOT ----------------
if __name__ == "__main__":
    print("Starting VortexSMP AI auto-responder with Testmail replies...")
    while True:
        auto_responder()
        time.sleep(CHECK_INTERVAL)
