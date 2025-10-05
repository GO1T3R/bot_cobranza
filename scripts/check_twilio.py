from twilio.rest import Client
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN

client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

print('Consultando últimos 20 mensajes en Twilio...')
messages = client.messages.list(limit=20)
for m in messages:
    print(f"SID: {m.sid} | From: {getattr(m, 'from_', '')} | To: {m.to} | Status: {getattr(m, 'status', '')} | ErrorCode: {getattr(m, 'error_code', '')} | DateSent: {getattr(m, 'date_sent', '')}")
