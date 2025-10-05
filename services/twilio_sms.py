from twilio.rest import Client
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE

client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


def enviar_sms(destinatario, mensaje):
    """Envía un SMS y devuelve un dict con sid, status y error (si hubo).

    Destinatario debe incluir el prefijo de país, p.ej. +521XXXXXXXXXX
    """
    try:
        msg = client.messages.create(
            from_=TWILIO_PHONE,
            to=destinatario,
            body=mensaje
        )
        return {"sid": getattr(msg, "sid", None), "status": getattr(msg, "status", None), "error": None}
    except Exception as e:
        # Retornar estructura consistente para facilitar logging y reintentos
        return {"sid": None, "status": None, "error": str(e)}


def obtener_status_sid(sid):
    """Consulta el estado de un mensaje por SID en Twilio."""
    try:
        msg = client.messages(sid).fetch()
        return {"sid": getattr(msg, "sid", None), "status": getattr(msg, "status", None), "error": None}
    except Exception as e:
        return {"sid": sid, "status": None, "error": str(e)}
