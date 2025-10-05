import sqlite3
from services.excel_service import leer_excel
from services.twilio_sms import enviar_sms
from services.twilio_whatsapp import enviar_whatsapp

def inicializar_bd():
    conn = sqlite3.connect("db/cobranza.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notificaciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hora_envio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            nombre TEXT,
            telefono TEXT,
            monto REAL,
            canal TEXT,
            fecha_envio TEXT,
            estado TEXT,
            error TEXT
        )
    """)
    conn.commit()
    conn.close()

def procesar_envios():
    df = leer_excel("data/clientes.xlsx")
    conn = sqlite3.connect("db/cobranza.db")
    cursor = conn.cursor()

    for _, row in df.iterrows():
        nombre = row["Nombre"]
        telefono = str(row["Teléfono"]).strip()
        telefono = telefono if telefono.startswith("+") else f"+{telefono}"
        monto = row["Monto"]
        mensaje = f"Estimado {nombre}, tiene un saldo pendiente de ${monto}. Favor de comunicarse con el área de cobranza. Gracias."

        resultado = enviar_sms(telefono, mensaje)
        r = enviar_whatsapp(telefono, mensaje)  # Prueba WhatsApp también
        estado = resultado.get("status", "fallido")
        error = resultado.get("error", None)

        cursor.execute("""
            INSERT INTO notificaciones (nombre, telefono, monto, canal, fecha_envio, estado, error)
            VALUES (?, ?, ?, ?, datetime('now'), ?, ?)
        """, (nombre, telefono, monto, "SMS", estado, error))

    conn.commit()
    conn.close()
    print("Envíos procesados y registrados.")

if __name__ == "__main__":
    inicializar_bd()
    procesar_envios()
