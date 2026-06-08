import json
import os
from datetime import date
from sqlalchemy.orm import Session
from app.db.session import engine, Base, SessionLocal
from app.db.models import PatientSnapshot # Aquí sí se importa para registrarlo e

# 1. Crear las tablas en el archivo .db si no existen [4, 5]
Base.metadata.create_all(bind=engine)

def seed_data():
    # Ruta al archivo JSON (ajusta si la carpeta es diferente)
    json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data sintetica", "dataset_completo.json")
    
    if not os.path.exists(json_path):
        print(f"Error: No se encontró el archivo en {json_path}")
        return

    # Leer la lista de diccionarios
    with open(json_path, "r", encoding="utf-8") as f:
        patients_list = json.load(f)

    db: Session = SessionLocal()
    try:
        print(f"Cargando {len(patients_list)} pacientes...")
        for data in patients_list:
            # Convertir fechas de string a date
            for campo in ("fecha_nacimiento", "fecha_alta_padron"):
                if isinstance(data.get(campo), str):
                    data[campo] = date.fromisoformat(data[campo])

            # Verificar si el paciente ya existe por NSS para evitar duplicados
            exists = db.query(PatientSnapshot).filter(PatientSnapshot.nss == data["nss"]).first()
            if not exists:
                nuevo_paciente = PatientSnapshot(**data)
                db.add(nuevo_paciente)
        
        db.commit()
        print("¡Base de datos poblada exitosamente!")
    except Exception as e:
        db.rollback() 
        print(f"Error durante la carga: {e}")
    finally:
        db.close() 

if __name__ == "__main__":
    seed_data()