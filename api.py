import token
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from users import (
    create_user,
    restore_password,
    start_loging, 
    close_loging, 
    update_user, 
    delete_user,
    recover_password_by_email,
    get_all_users)

#trabajo suministrado por jhonatan
from products import (
    crear_producto,
    obtener_todos_los_productos,
    obtener_producto_por_id,
    actualizar_producto,
    eliminar_producto,
    guardar_imagen,
    eliminar_imagen)

import os
from connection import get_connected



app = Flask(__name__)
CORS(app)


@app.route('/api/v1/sign_up', methods = ["POST"])
def sign_up():
    try:
        data = request.get_json() or {}
        name = data.get("name")
        email = data.get("email")
        password = data.get("password")

        # validation needed on both sides (backend and frontend)
        if not name or not email or not password:
            return jsonify({"error": "name, email and password are required"}), 400

        # create user
        success_user = create_user(name, email, password)
        if not success_user:
            return jsonify({"error": "registration failed"}), 400
        
        # return created user message
        return jsonify(
            {"message": "user registered successfully",
            "user":success_user}), 201

    except Exception as e:
        # log to console for easier debugging
        print(f"sign_up error: {e}")
        return jsonify({"error": "internal server error"}), 500



@app.route('/api/v1/sign_in', methods = ["POST"])
def sign_in():
    try:
        data = request.get_json() or {}
        email = data.get("email")
        password = data.get("password")

        # validation needed on both sides (backend and frontend)
        if not email or not password:
            return jsonify({"error": "email and password are required"}), 400

        # authenticate user
        success_user = start_loging(email, password)
        if not success_user:
            return jsonify({"error": "invalid credentials"}), 401
        
        # return session info
        return jsonify({"message": "user signed in successfully",
        "user":success_user}), 200

    except Exception as e:
        # log to console for easier debugging
        print(f"sign_in error: {e}")
        return jsonify({"error": "internal server error"}), 500




@app.route('/api/v1/recover-password', methods = ["POST"])
def recover_password():
    try:
        data = request.get_json() or {}
        email = data.get("email")
        new_password = data.get("new_password")

        # validation needed on both sides (backend and frontend)
        if not email or not new_password:
            return jsonify({"error": "email and password are required"}), 400

        # reset user password
        success_user = restore_password(email, new_password)
        if not success_user:
            return jsonify({"error": "could not reset password"}), 400
        
        # return password reset message
        return jsonify({"message": "password reset successfully"}), 200

    except Exception as e:
        # log to console for easier debugging
        print(f"sign_up error: {e}")
        return jsonify({"error": "internal server error"}), 500


@app.route('/api/v1/send-password', methods = ["POST"])
def send_password():
    """
    Endpoint para recuperar y enviar la contraseña por correo electrónico.
    Genera una nueva contraseña temporal y la envía al email del usuario.
    """
    try:
        data = request.get_json() or {}
        email = data.get("email")

        if not email:
            return jsonify({"error": "email is required"}), 400

        # Recuperar contraseña y enviarla por correo
        success = recover_password_by_email(email)
        
        if not success:
            return jsonify({"error": "No se pudo recuperar la contraseña. Verifica que el email sea correcto o que la configuración SMTP esté correcta."}), 400
        
        return jsonify({"message": "Contraseña enviada exitosamente a tu correo electrónico"}), 200

    except Exception as e:
        print(f"send_password error: {e}")
        return jsonify({"error": "internal server error"}), 500


@app.route("/api/v1/update_register", methods = ["PUT"])
def update_register():
    try:
        data = request.get_json() or {}
        name = data.get("name")
        password = data.get("password")
        user_id = data.get("user_id")
        token = data.get("token")

        if not name or not password or not token or not user_id:
            return jsonify({"error": "name, password and token are required"}), 400

        success = update_user(name, password, user_id, token)
        if not success:
            return jsonify({"error": "no se pudo actualizar el usuario"}), 400
        
        return jsonify({"mensaje": "usuario actualizado exitosamente"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500




@app.route('/api/v1/sign_out', methods=["POST"])
def sign_out():
    try:
        data = request.get_json() or {}
        token = data.get("token")


        success_user = close_loging(token)
        if success_user:
            return jsonify({"message": "session closed successfully"}), 200
        else:
            return jsonify({"message": "could not close session"}), 401
    except Exception as e:
        return jsonify({"message": f"Error: {str(e)}"}), 500






@app.route("/api/v1/delete_register", methods = ["DELETE"])
def delete_register():
    try:
        data = request.get_json() or {}
        user_id = data.get("user_id")
        token = data.get("token")

        if not user_id or not token:
            return jsonify({"error": "user_id and token are required"}), 400

        success = delete_user(user_id, token)
        if not success:
            return jsonify({"error": "could not delete user"}), 400
        
        return jsonify({"message": "user deleted successfully"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500



@app.route("/api/v1/consult_users", methods = ["GET"])
def consult_users():
    try:
        users = get_all_users()
        if users is False:
            return jsonify({"error": "Error al consultar usuarios"}), 500
        return jsonify({"users": users}), 200
    except Exception as e:
        print(f"consult_users error: {e}")
        return jsonify({"error": str(e)}), 500
    

#agregammos un nuevo metodo  suministrado por jhonatan

# ==================== ENDPOINTS DE PRODUCTOS ====================

@app.route('/api/products', methods=['POST'])
def crear_producto_endpoint():
    """
    Crea un nuevo producto
    Acepta form-data con los campos: name, price, description, quantity, image (archivo)
    """
    try:
        # Obtener datos del formulario (para archivos) o JSON
        if request.form:
            name = request.form.get('name')
            price = request.form.get('price')
            description = request.form.get('description')
            quantity = request.form.get('quantity', 0)
            image_file = request.files.get('image')
        else:
            data = request.get_json() or {}
            name = data.get('name')
            price = data.get('price')
            description = data.get('description')
            quantity = data.get('quantity', 0)
            image_file = None

        if not name or price is None:
            return jsonify({
                "error": "Los campos 'name' y 'price' son requeridos"
            }), 400

        # Convertir price a float
        try:
            price = float(price)
        except (ValueError, TypeError):
            return jsonify({
                "error": "El campo 'price' debe ser un número válido"
            }), 400

        # Convertir quantity a int
        try:
            quantity = int(quantity) if quantity else 0
        except (ValueError, TypeError):
            quantity = 0

        # Crear el producto primero (sin imagen)
        producto = crear_producto(name, price, description, quantity, None)
        if not producto:
            return jsonify({
                "error": "No se pudo crear el producto"
            }), 500

        # Guardar imagen si se proporcionó (después de crear el producto para tener el ID)
        if image_file and image_file.filename:
            image_path = guardar_imagen(image_file, producto['id'])
            if image_path:
                # Actualizar el producto con la ruta de la imagen
                producto_actualizado = actualizar_producto(producto['id'], image=image_path)
                if producto_actualizado:
                    producto = producto_actualizado
            else:
                # Si falló guardar la imagen, continuar sin imagen
                print("[ADVERTENCIA] No se pudo guardar la imagen, pero el producto se creó correctamente")
        
        return jsonify({
            "mensaje": "Producto creado exitosamente",
            "producto": producto
        }), 201
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/products', methods=['GET'])
def obtener_productos():
    """
    Obtiene todos los productos
    """
    try:
        productos = obtener_todos_los_productos()
        return jsonify({
            "mensaje": "Productos obtenidos exitosamente",
            "total": len(productos),
            "productos": productos
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/products/<int:product_id>', methods=['GET'])
def obtener_producto(product_id):
    """
    Obtiene un producto por su ID
    """
    try:
        producto = obtener_producto_por_id(product_id)
        if producto:
            return jsonify({
                "mensaje": "Producto obtenido exitosamente",
                "producto": producto
            }), 200
        else:
            return jsonify({
                "error": f"No se encontró un producto con ID {product_id}"
            }), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/products/<int:product_id>', methods=['PUT'])
def actualizar_producto_endpoint(product_id):
    """
    Actualiza un producto existente
    Acepta form-data con los campos: name, price, description, quantity, image (archivo)
    """
    try:
        # Verificar que el producto existe y obtener el path real de la imagen
        conexion = get_connected()
        cursor = conexion.cursor()
        old_image_path = None
        try:
            cursor.execute("SELECT image FROM productos WHERE id = %s", (product_id,))
            result = cursor.fetchone()
            if not result:
                return jsonify({
                    "error": f"No se encontró un producto con ID {product_id}"
                }), 404
            old_image_path = result[0] if result[0] else None
        except Exception as e:
            cursor.close()
            conexion.close()
            return jsonify({
                "error": f"Error al verificar el producto: {str(e)}"
            }), 500
        finally:
            cursor.close()
            conexion.close()

        # Obtener datos del formulario (para archivos) o JSON
        if request.form:
            name = request.form.get('name')
            price = request.form.get('price')
            description = request.form.get('description')
            quantity = request.form.get('quantity')
            image_file = request.files.get('image')
        else:
            data = request.get_json() or {}
            name = data.get('name')
            price = data.get('price')
            description = data.get('description')
            quantity = data.get('quantity')
            image_file = None

        # Convertir price a float si se proporcionó
        if price is not None:
            try:
                price = float(price)
            except (ValueError, TypeError):
                return jsonify({
                    "error": "El campo 'price' debe ser un número válido"
                }), 400

        # Convertir quantity a int si se proporcionó
        if quantity is not None:
            try:
                quantity = int(quantity)
            except (ValueError, TypeError):
                return jsonify({
                    "error": "El campo 'quantity' debe ser un número entero válido"
                }), 400

        # Manejar nueva imagen si se proporcionó
        image_path = None
        if image_file and image_file.filename:
            # Guardar nueva imagen
            image_path = guardar_imagen(image_file, product_id)
            if not image_path:
                return jsonify({
                    "error": "Error al guardar la imagen. Asegúrate de que sea un archivo válido (png, jpg, jpeg, gif, webp)"
                }), 400
            
            # Normalizar el path (convertir backslashes a forward slashes)
            image_path = image_path.replace('\\', '/')
            
            # Eliminar imagen anterior si existe
            if old_image_path:
                # Convertir el path normalizado a path del sistema para eliminar
                old_path = old_image_path.replace('/', '\\') if os.name == 'nt' else old_image_path
                eliminar_imagen(old_path)

        # Actualizar el producto
        producto_actualizado = actualizar_producto(
            product_id, name, price, description, quantity, image_path
        )
        
        if producto_actualizado:
            return jsonify({
                "mensaje": "Producto actualizado exitosamente",
                "producto": producto_actualizado
            }), 200
        else:
            # Si falló la actualización y se guardó una nueva imagen, eliminarla
            if image_path:
                eliminar_imagen(image_path)
            return jsonify({
                "error": f"No se pudo actualizar el producto con ID {product_id}"
            }), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def eliminar_producto_endpoint(product_id):
    """
    Elimina un producto y su imagen asociada
    """
    try:
        # Obtener el path real de la imagen desde la BD (antes de eliminar el producto)
        conexion = get_connected()
        cursor = conexion.cursor()
        try:
            cursor.execute("SELECT image FROM productos WHERE id = %s", (product_id,))
            result = cursor.fetchone()
            if result and result[0]:
                # Convertir el path normalizado a path del sistema para eliminar
                image_path = result[0].replace('/', '\\') if os.name == 'nt' else result[0]
                eliminar_imagen(image_path)
        except Exception as e:
            print(f"[ERROR] Error al obtener imagen para eliminar: {e}")
        finally:
            cursor.close()
            conexion.close()
        
        producto = obtener_producto_por_id(product_id)
        
        resultado = eliminar_producto(product_id)
        if resultado:
            return jsonify({
                "mensaje": "Producto eliminado exitosamente"
            }), 200
        else:
            return jsonify({
                "error": f"No se pudo eliminar el producto con ID {product_id}"
            }), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/products/images/<path:filename>', methods=['GET'])
def obtener_imagen(filename):
    """
    Sirve las imágenes de productos
    """
    try:
        from products import UPLOAD_FOLDER
        # Asegurar que el filename sea seguro (sin path traversal)
        filename = os.path.basename(filename)
        return send_from_directory(UPLOAD_FOLDER, filename)
    except Exception as e:
        return jsonify({"error": "Imagen no encontrada"}), 404








if __name__ == "__main__":
    print("Starting server")

    app.run(debug=True, host="0.0.0.0", port=5000)


