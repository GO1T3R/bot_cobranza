import schedule
import time
from datetime import datetime
from services.excel_service import leer_excel
from services.twilio_sms import enviar_sms
from services.twilio_whatsapp import enviar_whatsapp
import sqlite3

def obtener_canal_y_mensaje(nombre, monto, dias):
    """Define canal y mensaje según los días de adeudo"""
    if dias <= 3:
        canal = "SMS"
        mensaje = f"Hola {nombre}, le recordamos que tiene un saldo pendiente de ${monto:.2f}. Agradecemos su pronto pago."
    elif dias <= 7:
        canal = "WhatsApp"
        mensaje = f"{nombre}, su saldo de ${monto:.2f} sigue pendiente. Evite recargos comunicándose hoy mismo con cobranza."
    elif dias <= 14:
        canal = "Llamada"
        mensaje = f"Estimado {nombre}, su cuenta tiene un atraso de {dias} días. Favor de atender a la brevedad."
    else:
        canal = "Email"
        mensaje = f"URGENTE: {nombre}, su saldo vencido de ${monto:.2f} supera los {dias} días. Comuníquese con cobranza hoy mismo."
    return canal, mensaje

def registrar_envio(nombre, telefono, monto, canal, estado, error):
    conn = sqlite3.connect("db/cobranza.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notificaciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT,
            telefono TEXT,
            monto REAL,
            canal TEXT,
            fecha_envio TEXT,
            estado TEXT,
            error TEXT,
            sid TEXT
        )
    """)
    # Asegurar que la columna 'sid' exista (migración simple para tablas antiguas)
    cols = [row[1] for row in cursor.execute("PRAGMA table_info(notificaciones);").fetchall()]
    if 'sid' not in cols:
        try:
            cursor.execute("ALTER TABLE notificaciones ADD COLUMN sid TEXT;")
        except Exception:
            # Si falla, continuar: la inserción fallará más abajo y se verá el error
            pass
    cursor.execute("""
        INSERT INTO notificaciones (nombre, telefono, monto, canal, fecha_envio, estado, error, sid)
        VALUES (?, ?, ?, ?, datetime('now'), ?, ?, ?)
    """, (nombre, telefono, monto, canal, estado, error, None))
    conn.commit()
    conn.close()

def ejecutar_cobros():
    print(f"\n Iniciando cobranza automática: {datetime.now().strftime('%H:%M:%S')}")
    df = leer_excel("data/clientes.xlsx")

    for _, row in df.iterrows():
        try:
            nombre = row["Nombre"]
            telefono = str(row["Teléfono"]).strip()
            monto = float(row["Monto"])
            dias = int(row["Días_Retrasado"])

            canal, mensaje = obtener_canal_y_mensaje(nombre, monto, dias)

            if canal == "SMS":
                resultado = enviar_sms(telefono, mensaje)
            elif canal == "WhatsApp":
                resultado = enviar_whatsapp(telefono, mensaje)
            else:
                print(f"({canal}) pendiente para {nombre} ({dias} días)")
                continue

            # Normalizar teléfono: asegurar prefijo +
            if not telefono.startswith("+"):
                telefono = f"+{telefono}"

            estado = resultado.get("status")
            error = resultado.get("error")
            sid = resultado.get("sid")

            if error:
                print(f"[ERROR] Al enviar a {nombre} ({telefono}) canal={canal} \u2014 {error}")
            else:
                print(f"[OK] {canal} enviado a {nombre} ({telefono}) \u2014 SID: {sid} estado: {estado}")

            # Registrar incluyendo SID (puede ser None)
            registrar_envio(nombre, telefono, monto, canal, estado or 'unknown', str(error) if error else (f"SID:{sid}" if sid else None))

        except Exception as e:
            print(f"Error al procesar {row}: {e}")

    print("Finalizó el ciclo de cobranza.\n")

# Programación de horarios
schedule.every().day.at("13:48").do(ejecutar_cobros)
schedule.every().day.at("13:50").do(ejecutar_cobros)

print("Bot de cobranza iniciado. Esperando el horario programado...")

while True:
    schedule.run_pending()
    time.sleep(60)
