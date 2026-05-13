import smtplib
import json
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

ALERTS_CONFIG = "alerts_config.json"

def save_alert_config(
    sender_email,
    app_password,
    receiver_email,
    keywords,
    threshold
):
    """Save alert configuration"""
    config = {
        "sender_email"  : sender_email,
        "app_password"  : app_password,
        "receiver_email": receiver_email,
        "keywords"      : keywords,
        "threshold"     : threshold
    }
    with open(ALERTS_CONFIG, "w") as f:
        json.dump(config, f)
    print("✅ Alert config saved!")

def load_alert_config():
    """Load alert configuration"""
    if os.path.exists(ALERTS_CONFIG):
        with open(ALERTS_CONFIG, "r") as f:
            return json.load(f)
    return None

def send_email(
    sender_email,
    app_password,
    receiver_email,
    subject,
    body
):
    """Send email using Gmail"""
    try:
        # Create email
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = sender_email
        msg["To"]      = receiver_email

        # Add HTML body
        html_part = MIMEText(body, "html")
        msg.attach(html_part)

        # Connect to Gmail and send
        with smtplib.SMTP_SSL(
            "smtp.gmail.com", 465
        ) as server:
            server.login(sender_email, app_password)
            server.sendmail(
                sender_email,
                receiver_email,
                msg.as_string()
            )

        print(f"✅ Email sent to {receiver_email}!")
        return True

    except Exception as e:
        print(f"❌ Email error: {e}")
        return False

def build_alert_email(alerts):
    """Build beautiful HTML email for alerts"""
    alert_rows = ""
    for alert in alerts:
        color = (
            "#e74c3c" if "Hot"     in alert["status"]
            else "#f39c12" if "Rising" in alert["status"]
            else "#95a5a6"
        )
        alert_rows += f"""
        <tr>
            <td style='padding: 12px; border-bottom: 1px solid #333;
                       color: white;'>
                {alert["topic"]}
            </td>
            <td style='padding: 12px; border-bottom: 1px solid #333;
                       color: {color}; font-weight: bold;'>
                {alert["status"]}
            </td>
            <td style='padding: 12px; border-bottom: 1px solid #333;
                       color: white;'>
                {alert["trend_score"]}
            </td>
            <td style='padding: 12px; border-bottom: 1px solid #333;
                       color: #00d2ff;'>
                {alert["reason"]}
            </td>
        </tr>
        """

    html = f"""
    <html>
    <body style='background-color: #0f0f1a;
                 font-family: Arial, sans-serif;
                 padding: 20px;'>

        <div style='max-width: 600px; margin: 0 auto;
                    background: #1a1a2e; border-radius: 16px;
                    padding: 30px;
                    border: 1px solid #00d2ff33;'>

            <h1 style='color: #00d2ff; text-align: center;
                       margin-bottom: 5px;'>
                📊 Trend Alert!
            </h1>
            <p style='color: #a0a0c0; text-align: center;
                      margin-bottom: 30px;'>
                {datetime.now().strftime("%B %d, %Y at %I:%M %p")}
            </p>

            <p style='color: #ffffff; font-size: 1.1rem;'>
                🚨 The following topics are trending right now:
            </p>

            <table style='width: 100%; border-collapse: collapse;
                          margin: 20px 0;'>
                <thead>
                    <tr style='background: #00d2ff22;'>
                        <th style='padding: 12px; color: #00d2ff;
                                   text-align: left;'>Topic</th>
                        <th style='padding: 12px; color: #00d2ff;
                                   text-align: left;'>Status</th>
                        <th style='padding: 12px; color: #00d2ff;
                                   text-align: left;'>Score</th>
                        <th style='padding: 12px; color: #00d2ff;
                                   text-align: left;'>Reason</th>
                    </tr>
                </thead>
                <tbody>
                    {alert_rows}
                </tbody>
            </table>

            <div style='background: #00d2ff11; border-radius: 12px;
                        padding: 15px; margin-top: 20px;'>
                <p style='color: #a0a0c0; margin: 0; font-size: 0.9rem;'>
                    💡 Open your Social Media Trend Analyzer
                    dashboard to see full details!
                </p>
            </div>

            <p style='color: #555; text-align: center;
                      font-size: 0.8rem; margin-top: 20px;'>
                Sent by Social Media Trend Analyzer 📊
            </p>
        </div>
    </body>
    </html>
    """
    return html

def check_and_send_alerts(predictions_df):
    """Check trends and send email if threshold exceeded"""
    config = load_alert_config()

    if not config:
        print("No alert config found!")
        return False

    keywords  = config.get("keywords",  [])
    threshold = config.get("threshold", 15)
    alerts    = []

    for _, row in predictions_df.iterrows():
        topic       = str(row.get("Topic",       "")).lower()
        trend_score = float(row.get("Trend Score", 0))
        status      = str(row.get("Status",      ""))

        # Check if topic matches any keyword
        for keyword in keywords:
            if keyword.lower() in topic:
                if trend_score >= threshold:
                    alerts.append({
                        "topic"      : row.get("Topic", ""),
                        "status"     : status,
                        "trend_score": trend_score,
                        "reason"     : f"Score {trend_score} exceeded threshold {threshold}"
                    })
                    break

    # Also alert for any Hot topics
    for _, row in predictions_df.iterrows():
        status      = str(row.get("Status", ""))
        trend_score = float(row.get("Trend Score", 0))

        if "Hot" in status and trend_score >= threshold:
            topic = row.get("Topic", "")
            # Avoid duplicates
            if not any(
                a["topic"] == topic for a in alerts
            ):
                alerts.append({
                    "topic"      : topic,
                    "status"     : status,
                    "trend_score": trend_score,
                    "reason"     : "🔥 Hot topic detected!"
                })

    if alerts:
        print(f"Found {len(alerts)} alerts — sending email!")
        html_body = build_alert_email(alerts)
        success   = send_email(
            config["sender_email"],
            config["app_password"],
            config["receiver_email"],
            f"🚨 {len(alerts)} Trend Alert(s) — "
            f"{datetime.now().strftime('%I:%M %p')}",
            html_body
        )
        return success

    print("No alerts triggered!")
    return False