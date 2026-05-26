# Cómo Ver la Tabla `members_worldcup` en PostgreSQL

## Método 1: Usando el Script Python (RECOMENDADO)

Ejecuta el script que acabamos de crear:

```bash
python view_table.py
```

Este script mostrará:
- La estructura de la tabla (columnas, tipos de datos)
- Todos los registros almacenados

## Método 2: Usando psql (Línea de Comandos)

1. Abre PowerShell o CMD
2. Conéctate a PostgreSQL usando:

```bash
psql -h localhost -p 5432 -U postgres -d register-world-cup
```

Cuando te pida la contraseña, ingresa: `Admin123`

3. Una vez conectado, ejecuta estos comandos SQL:

```sql
-- Ver estructura de la tabla
\d members_worldcup

-- Ver todos los registros
SELECT * FROM members_worldcup;

-- Ver solo algunos campos (sin password)
SELECT id, name, email FROM members_worldcup;

-- Contar registros
SELECT COUNT(*) FROM members_worldcup;

-- Salir de psql
\q
```

## Método 3: Usando pgAdmin (Interfaz Gráfica)

1. Abre **pgAdmin** (si lo tienes instalado)
2. Conéctate al servidor:
   - Host: `localhost`
   - Port: `5432`
   - Username: `postgres`
   - Password: `Admin123`
3. Navega a: `Databases` → `register-world-cup` → `Schemas` → `public` → `Tables` → `members_worldcup`
4. Click derecho en `members_worldcup` → `View/Edit Data` → `All Rows`

## Método 4: Usando DBeaver (Interfaz Gráfica Alternativa)

1. Descarga e instala DBeaver (gratis): https://dbeaver.io/
2. Crea una nueva conexión PostgreSQL:
   - Host: `localhost`
   - Port: `5432`
   - Database: `register-world-cup`
   - Username: `postgres`
   - Password: `Admin123`
3. Navega a la tabla y haz doble click para ver los datos

## Método 5: Desde tu Código Python Existente

Ya tienes una función `get_all_users()` en `users.py` que consulta la tabla. Puedes usarla así:

```python
from users import get_all_users

# Ver todos los usuarios
usuarios = get_all_users()
print(usuarios)
```

## Información de Conexión

Según tu archivo `config.py`:
- **Host**: localhost
- **Port**: 5432
- **User**: postgres
- **Password**: Admin123
- **Database**: register-world-cup
- **Tabla**: members_worldcup

## Estructura de la Tabla

La tabla `members_worldcup` tiene las siguientes columnas:
- `id` (SERIAL PRIMARY KEY) - ID único autoincremental
- `name` (VARCHAR(200) NOT NULL) - Nombre del usuario
- `email` (VARCHAR(200) NOT NULL UNIQUE) - Email único
- `password` (VARCHAR(200) NOT NULL UNIQUE) - Contraseña encriptada (hash SHA256)

