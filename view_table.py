"""
Script para ver los datos de la tabla members_worldcup en PostgreSQL
"""
from connection import get_connected
import psycopg2

def view_table_members():
    """
    Muestra todos los registros de la tabla members_worldcup
    """
    cono = get_connected()
    if cono is None:
        print("Error: No se pudo conectar a la base de datos")
        return False
    
    cursor = cono.cursor()
    
    try:
        # Consultar todos los registros
        cursor.execute("SELECT * FROM members_worldcup ORDER BY id ASC")
        rows = cursor.fetchall()
        
        # Obtener nombres de columnas
        column_names = [desc[0] for desc in cursor.description]
        
        if not rows:
            print("\nLa tabla está vacía. No hay registros en members_worldcup.\n")
            return True
        
        # Mostrar encabezados
        print("\n" + "="*80)
        print("DATOS DE LA TABLA: members_worldcup")
        print("="*80)
        print(f"{'ID':<5} | {'Nombre':<30} | {'Email':<30} | {'Password (hash)':<20}")
        print("-"*80)
        
        # Mostrar datos
        for row in rows:
            print(f"{row[0]:<5} | {row[1]:<30} | {row[2]:<30} | {row[3][:20]}...")
        
        print("="*80)
        print(f"Total de registros: {len(rows)}")
        print("="*80 + "\n")
        
        return True
        
    except psycopg2.Error as e:
        print(f"Error al consultar la tabla: {e}")
        return False
    finally:
        cursor.close()
        cono.close()

def view_table_structure():
    """
    Muestra la estructura de la tabla (columnas, tipos de datos, etc.)
    """
    cono = get_connected()
    if cono is None:
        print("Error: No se pudo conectar a la base de datos")
        return False
    
    cursor = cono.cursor()
    
    try:
        # Consultar estructura de la tabla
        cursor.execute("""
            SELECT 
                column_name, 
                data_type, 
                character_maximum_length,
                is_nullable,
                column_default
            FROM information_schema.columns 
            WHERE table_name = 'members_worldcup'
            ORDER BY ordinal_position;
        """)
        
        rows = cursor.fetchall()
        
        print("\n" + "="*80)
        print("ESTRUCTURA DE LA TABLA: members_worldcup")
        print("="*80)
        print(f"{'Columna':<20} | {'Tipo':<20} | {'Longitud':<10} | {'Nulo':<8} | {'Default'}")
        print("-"*80)
        
        for row in rows:
            col_name = row[0]
            data_type = row[1]
            max_length = row[2] if row[2] else "N/A"
            nullable = row[3]
            default = row[4] if row[4] else "N/A"
            print(f"{col_name:<20} | {data_type:<20} | {str(max_length):<10} | {nullable:<8} | {default}")
        
        print("="*80 + "\n")
        
        return True
        
    except psycopg2.Error as e:
        print(f"Error al consultar la estructura: {e}")
        return False
    finally:
        cursor.close()
        cono.close()

if __name__ == "__main__":
    print("\n=== VISUALIZADOR DE TABLA members_worldcup ===\n")
    
    # Mostrar estructura
    print("1. Estructura de la tabla:")
    view_table_structure()
    
    # Mostrar datos
    print("2. Datos de la tabla:")
    view_table_members()

