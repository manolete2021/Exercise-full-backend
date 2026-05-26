# bring and creat the methods for apis 

import datetime
from enum import UNIQUE
import hashlib
import re
import token
import jwt
import psycopg2
from psycopg2.extensions import cursor
from psycopg2.sql import NULL
from connection import get_connected
from emailServer import send_email
import secrets # para generar contraseñas aleatorias
import string # para generar contraseñas aleatorias

loging_current = None
SECRET_KEY = "my_secret"

def encrypt_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def generate_token(user_id,email):

    now = datetime.datetime.now(datetime.timezone.utc)
    expired = now + datetime.timedelta(hours=24)


    payload = {

        "user_id":user_id,
        "email":email,
        "expired":int(expired.timestamp()),
        "date_created":int(now.timestamp())
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return token

def verify_token(token):
    try:
        payload = jwt.decode(token,SECRET_KEY, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError: #if the token is expired
        print(f"expired token")
        return False
    except jwt.InvalidTokenError: #if the token is invalid
        print(f"token invalid")
        return False

def create_table():
    cono = get_connected()
    if cono is None:
        print(f"error to connecte the database")
        return False

    cursor = cono.cursor()

    try:
        cursor.execute("""CREATE TABLE If NOT EXISTS members_worldcup (
        id SERIAL PRIMARY KEY,
        name VARCHAR(200) NOT NULL,
        email VARCHAR(200) NOT NULL UNIQUE,
        password VARCHAR(200) NOT NULL UNIQUE)""")

        cono.commit()
        print(f"table successfully created")
        return True
    except psycopg2.Error as e:
        print(f"error to create table:{e}")
        cono.rollback()
        return False
    finally:
        cono.close()
        cursor.close()

#if __name__ == "__main__":
 #  create_table()


def create_user(name,email,password):
    cono = get_connected()

    if cono is None:
        print(f"error to connecte the database")
        return False

    cursor = cono.cursor()
    pass_encrypted = encrypt_password(password)

    try:
        cursor.execute("INSERT INTO members_worldcup (name,email,password) VALUES (%s,%s,%s) returning id", (name,email,pass_encrypted))

        cono.commit()
        print(f"user successfully created")
        
# para consultar el usuario en base de datos
        cursor.execute("""SELECT id, name, email FROM members_worldcup
                         WHERE email = %s AND password = %s""", (email,pass_encrypted))
        
        user = cursor.fetchone()
        
        if user:
            user_id = user[0]
            user_name = user[1]
            email_user = user[2]
            token = generate_token(user_id,email_user)

            loging_current = {
                "user_id":user_id,
                "name":user_name,
                "email":email_user,
                "token":token
            }

            print(f"loging starting successfully")
            return loging_current
    except psycopg2.Error as e:
        print(f"error to create user:{e}")
        cono.rollback()
        return False
    finally:
        cono.close()
        cursor.close()

def start_loging(email,password):
    global loging_current
    cono = get_connected()
    if cono is None:
        print(f"error to connect to the database")
        return False
    cursor = cono.cursor()
    pass_encrypted = encrypt_password(password)

    try:
        cursor.execute("""SELECT id, name, email FROM members_worldcup
                         WHERE email = %s AND password = %s""", (email,pass_encrypted))
        
        user = cursor.fetchone()
        
        if user:
            user_id = user[0]
            name = user[1]
            email_user = user[2]
            token = generate_token(user_id,email_user)

            loging_current = {
                "user_id":user_id,
                "name":name,
                "email":email_user,
                "token":token
            }

            print(f"loging starting successfully")
            return loging_current

        else:
            print(f"email and password incorrect")
            return False
    except psycopg2.Error as e:
        print(f"error to start loging")
        cono.rollback()
        return False
    finally:
        cono.close()
        cursor.close()

def existing_email(email):
    cono = get_connected()
    if cono is None:
        print(f"error to conect to the database")
        return False
    cursor = cono.cursor()
   
    try:
        cursor.execute("""SELECT id, name, email FROM members_worldcup
                         WHERE email = %s """, (email,))
        
        user = cursor.fetchone()
        print(f"already existed email")
        return True
    except psycopg2.Error as e:
        print(f"error to verify email")
        cono.rollback()
        return False
    finally:
        cono.close()
        cursor.close()

       
    

def restore_password(email,new_password,token = None):
    cono = get_connected()
    if cono is None:
        print(f"error to conect to the database")
        return False
    cursor = cono.cursor()
   
    try:
        if token:
            user_information = verify_token(token)
            if not user_information:
                print(f"token invalid")
                return False
            if user_information["email"] != email:
                print(f"token is NOT correct as per email supplied")
                return False
        
        cursor.execute("SELECT id, email, name FROM members_worldcup WHERE email = %s", (email,))

        user = cursor.fetchone()
        pass_encrypted = encrypt_password(new_password)

        if user:
            cursor.execute(" UPDATE members_worldcup SET password = %s WHERE email = %s", (pass_encrypted, email))
            cono.commit()
            print(f"password update successfully")
            return True

        else:
            print(f"email is NOT found")
            return False
    
    except psycopg2.Error as e:
        print(f"error to recover the password")
        cono.rollback()
        return False
    finally:
        cursor.close()
        cono.close()

def close_loging(token=None):
    global loging_current

    if token:
        user_information = verify_token(token)
        if not user_information:
            print(f"token not correct")
            return False
        # Check if loging_current exists and matches the token email
        if loging_current and user_information.get("email") == loging_current.get("email"):
            loging_current = None
            print(f"closed loging successfully")
            return True
        else:
            print(f"close loging was not successful")
            return False
    else:
        # If no token provided, just clear the session
        if loging_current:
            loging_current = None
            print(f"closed loging successfully")
            return True
        else:
            print(f"no active session to close")
            return False



# update

def update_user(name, password, user_id, token=None):

    cono = get_connected()
    if cono is None:
        print("Error: No se pudo conectar a la base de datos")
        return False
    
    
    cursor = cono.cursor()
    try:
        if not token: #que no este vacio el token o enviando en el json
            print(f"required token")
            return None
            
        
        user_token = verify_token(token)
        if not user_token:
            print(f"invalid token")
            return None          

        cursor.execute(
            "SELECT id FROM members_worldcup WHERE id = %s", (user_id,)
        )

        user = cursor.fetchone()
        if not user:
            print(f"user no found")
            return None

        pass_encrypted = encrypt_password(password)    
        cursor.execute(
            "UPDATE members_worldcup SET name = %s, password = %s WHERE id = %s",
            (name, pass_encrypted, user_id)
        )
        cono.commit()
        print(f"Usuario con ID {user_id} actualizado exitosamente")
        return True
    except psycopg2.Error as e:
        print(f"Error al actualizar usuario: {e}")
        cono.rollback()
        return False
    finally:
        cursor.close()
        cono.close()



#delete

def delete_user(user_id, token=None):
    cono = get_connected()
    if cono is None:
        print("error: no connected to the database")
        return False

    cursor=cono.cursor()
    try:
        if not token: #que no este vacio el token o enviando en el json
            print(f"required token")
            return None
            
        
        user_token = verify_token(token)
        if not user_token:
            print(f"invalid token")
            return None          

        cursor.execute(
            "SELECT id FROM members_worldcup WHERE id = %s", (user_id,)
        )

        user = cursor.fetchone()
        if not user:
            print(f"user no found")
            return None



        cursor.execute("DELETE FROM members_worldcup WHERE id = %s", (user_id,))
        cono.commit()
        return True
    except psycopg2.Error as e:
        print(f"error eliminar usuario: {e}")
        cono.rollback()
        return False
    finally:
        cursor.close()
        cono.close()


def recover_password_by_email(email):
    """
    Recupera la contraseña de un usuario por su email y la envía por correo electrónico.
    Como las contraseñas están encriptadas, genera una nueva contraseña temporal.
    
    Args:
        email: Email del usuario
    
    Returns:
        bool: True si se encontró el usuario y se envió el correo, False en caso contrario
    """
    cono = get_connected()
    if cono is None:
        print("Error: no se pudo conectar a la base de datos")
        return False
    
    cursor = cono.cursor()
    
    try:
        # Buscar el usuario por email
        cursor.execute("SELECT id, name, email FROM members_worldcup WHERE email = %s", (email,))
        user = cursor.fetchone()
        
        if not user:
            print(f"Usuario con email {email} no encontrado")
            return False
        
        # Generar una nueva contraseña temporal
        # Crear una contraseña aleatoria de 12 caracteres
        alphabet = string.ascii_letters + string.digits
        new_password = ''.join(secrets.choice(alphabet) for i in range(12))
        
        # Encriptar la nueva contraseña
        pass_encrypted = encrypt_password(new_password)
        
        # Actualizar la contraseña en la base de datos
        cursor.execute("UPDATE members_worldcup SET password = %s WHERE email = %s", 
                      (pass_encrypted, email))
        cono.commit()
        
        # enviar la contraseña por correo electrónico y verificar si se envió correctamente
        email_sent = send_email(email, new_password) # enviar el correo electrónico
        
        if email_sent: # si se envió el correo electrónico
            print(f"Contraseña recuperada y enviada exitosamente a {email}") # mensaje de éxito
            return True # retornar verdadero
        else: # si no se envió el correo electrónico
            print(f"Error al enviar el correo a {email}") # mensaje de error
            return False # retornar falso
            
    except psycopg2.Error as e:
        print(f"Error al recuperar contraseña: {e}")
        cono.rollback()
        return False
    except Exception as e:
        print(f"Error inesperado: {e}")
        cono.rollback()
        return False
    finally:
        cursor.close()
        cono.close()


#consult

def get_all_users( ):

    cono = get_connected()
    if cono is None:
        print("Error: no se pudo conectar a la base de datos")
        return False
        
    cursor = cono.cursor()
    try:
        cursor.execute("SELECT id, name, email FROM members_worldcup order by id asc")
        users = cursor.fetchall()
        users_list = []
        for data in users:
            users_list.append({
                "id": data[0],
                "name": data[1],
                "email": data[2]
            })
        return users_list
    except psycopg2.Error as e:
        print(f"Error al consultar usuarios: {e}")
        cono.rollback()
        return False
    finally:
        cursor.close()   
        cono.close()














                











