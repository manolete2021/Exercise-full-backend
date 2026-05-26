import smtplib # para enviar correos electrónicos
from config import EMAIL_CONFIG # para configurar el servidor de correo
from email.mime.text import MIMEText # para crear el mensaje
from email.mime.multipart import MIMEMultipart # para crear el mensaje multipart


def send_email(email_destination, password):
    """
    Envía un correo electrónico con la contraseña al destinatario.
    
    Args:
        email_destination: Email del destinatario
        password: Contraseña a enviar
    
    Returns:
        bool: True si se envió correctamente, False en caso contrario
    """
    try:
        if not EMAIL_CONFIG["EMAIL_SENDER"] or not EMAIL_CONFIG["EMAIL_PASSWORD"]:
            raise ValueError("Falta configurar EMAIL_SENDER o EMAIL_PASSWORD en variables de entorno.")

        # Crear el mensaje
        msg = MIMEMultipart()
        msg['From'] = EMAIL_CONFIG["EMAIL_SENDER"]
        msg['To'] = email_destination
        msg['Subject'] = "Recuperación de Contraseña"
        
        # Cuerpo del mensaje en HTML
        body_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .container {{
                    background-color: #f9f9f9;
                    border-radius: 10px;
                    padding: 30px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                .header {{
                    background-color: #4CAF50;
                    color: white;
                    padding: 20px;
                    border-radius: 10px 10px 0 0;
                    text-align: center;
                    margin: -30px -30px 20px -30px;
                }}
                .password-box {{
                    background-color: #fff;
                    border: 2px solid #4CAF50;
                    border-radius: 5px;
                    padding: 15px;
                    text-align: center;
                    margin: 20px 0;
                    font-size: 18px;
                    font-weight: bold;
                    color: #4CAF50;
                    letter-spacing: 2px;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #ddd;
                    color: #666;
                    font-size: 14px;
                }}
                .warning {{
                    background-color: #fff3cd;
                    border-left: 4px solid #ffc107;
                    padding: 15px;
                    margin: 20px 0;
                    border-radius: 4px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔐 Recuperación de Contraseña</h1>
                </div>
                
                <p>Hola,</p>
                
                <p>Hemos recibido una solicitud para recuperar tu contraseña. Tu nueva contraseña temporal es:</p>
                
                <div class="password-box">
                    {password}
                </div>
                
                <div class="warning">
                    <strong>⚠️ Importante:</strong> Por favor, guárdala en un lugar seguro y cámbiala después de iniciar sesión.
                </div>
                
                <p>Si no solicitaste este cambio, por favor contacta a soporte inmediatamente.</p>
                
                <div class="footer">
                    <p>Saludos,<br>
                    <strong>Equipo de Soporte</strong></p>
                </div>
            </div>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(body_html, 'html'))
        
        # Conectar al servidor SMTP y enviar el correo
        server = smtplib.SMTP(EMAIL_CONFIG["SMTP_SERVER"], EMAIL_CONFIG["SMTP_PORT"]) # servidor SMTP y puerto
        server.starttls() # para encriptar la conexión
        server.login(EMAIL_CONFIG["EMAIL_SENDER"], EMAIL_CONFIG["EMAIL_PASSWORD"]) # email y contraseña
        text = msg.as_string() # convertir el mensaje a string
        server.sendmail(EMAIL_CONFIG["EMAIL_SENDER"], email_destination, text) # email y contraseña
        server.quit() # cerrar la conexión
        
        print(f"Correo enviado exitosamente a {email_destination}")
        return True
        
    except Exception as e:
        print(f"Error al enviar correo: {e}")
        return False


