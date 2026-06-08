import sqlite3

# Conectar al archivo de base de datos
conn = sqlite3.connect('analyt_ia.db')
cursor = conn.cursor()

# 1. Verificar si la tabla existe
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='clinical_snapshots';")
if not cursor.fetchone():
    print("Error: La tabla 'clinical_snapshots' NO existe en la base de datos.")
else:
    # 2. Contar cuántos registros hay
    cursor.execute("SELECT COUNT(*) FROM clinical_snapshots")
    count = cursor.fetchone()
    print(f"Total de pacientes en la base de datos: {count}")

    # 3. Listar los primeros 5 NSS para comparar formatos
    if count > 0:
        print("\nPrimeros 5 NSS registrados:")
        cursor.execute("SELECT nss FROM clinical_snapshots LIMIT 5")
        for row in cursor.fetchall():
            print(f"- '{row}'") 