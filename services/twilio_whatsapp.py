from twilio.rest import Client
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP

client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

def enviar_whatsapp(destinatario, mensaje):
    """
    Envía un mensaje de WhatsApp usando Twilio
    destinatario debe tener formato: +521xxxxxxxxxx
    """
    try:
        msg = client.messages.create(
            from_=TWILIO_WHATSAPP,
            to=f"whatsapp:{destinatario}",
            body=mensaje
        )
        return {"sid": msg.sid, "status": msg.status}
    except Exception as e:
        return {"error": str(e)}
