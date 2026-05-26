import os

#setting data from postgrey

db_config = {
    "host":"localhost",
    "port":5432,
    "user":"postgres",
    "password":"Admin123",
    "database":"register-world-cup"
    
}

# Configuración de Email para recuperación de contraseña
# Lee valores desde variables de entorno para no exponer credenciales en el código.
# Para Gmail: crea una "Contraseña de aplicación" en tu cuenta de Google:
# https://myaccount.google.com/apppasswords
EMAIL_CONFIG = {
    "SMTP_SERVER": os.getenv("SMTP_SERVER", "smtp.gmail.com"),  # Para Gmail, usa "smtp.gmail.com"
    "SMTP_PORT": int(os.getenv("SMTP_PORT", "587")),  # Puerto TLS (587) o SSL (465)
    "EMAIL_SENDER": os.getenv("EMAIL_SENDER", ""),  # Email remitente
    "EMAIL_PASSWORD": os.getenv("EMAIL_PASSWORD", "")  # Contraseña de aplicación
}
