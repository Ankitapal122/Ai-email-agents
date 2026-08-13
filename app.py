from flask import Flask, request, jsonify
import os
from dotenv import load_dotenv

from ai_processor import analyze_email
from sheets_writer import log_to_sheet
from email_sender import send_reply

load_dotenv()

app = Flask(__name__)

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/process-email", methods=["POST"])
def process_email():
    if WEBHOOK_SECRET:
        incoming_secret = request.headers.get("X-Webhook-Secret", "")
        if incoming_secret != WEBHOOK_SECRET:
            return jsonify({"error": "unauthorized"}), 401

    data = request.get_json(silent=True) or {}

    sender = data.get("from", "").strip()
    subject = data.get("subject", "").strip()
    body = data.get("body", "").strip()
    message_id = data.get("message_id", "")

    if not sender or not body:
        return jsonify({"error": "missing 'from' or 'body' in request"}), 400

    try:
        result = analyze_email(sender=sender, subject=subject, body=body)
    except Exception as e:
        return jsonify({"error": f"AI processing failed: {e}"}), 500

    category = result.get("category", "Uncategorized")
    priority = result.get("priority", "Medium")
    suggested_reply = result.get("reply", "")
    should_auto_reply = result.get("auto_reply", False)

    try:
        log_to_sheet(
            sender=sender,
            subject=subject,
            body=body,
            category=category,
            priority=priority,
            reply=suggested_reply,
            message_id=message_id,
        )
    except Exception as e:
        print(f"[WARN] Google Sheets logging failed: {e}")

    email_sent = False
    if should_auto_reply and suggested_reply:
        try:
            send_reply(to=sender, subject=f"Re: {subject}", body=suggested_reply)
            email_sent = True
        except Exception as e:
            print(f"[WARN] Auto-reply send failed: {e}")

    return jsonify({
        "category": category,
        "priority": priority,
        "reply": suggested_reply,
        "auto_replied": email_sent,
    }), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)