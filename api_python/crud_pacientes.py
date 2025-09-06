from api_python.conexion import conectar


def crear_paciente(nombre, edad, genero, contacto, enfermedad_cronica, alergias, medicacion):
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("""
        INSERT INTO pacientes (nombre, edad, genero, contacto, enfermedad_cronica, alergias, medicacion)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (nombre, edad, genero, contacto, enfermedad_cronica, alergias, medicacion))
    conexion.commit()
    cursor.close()
    conexion.close()


def leer_pacientes():
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM pacientes")
    pacientes = cursor.fetchall()
    cursor.close()
    conexion.close()
    return pacientes


def actualizar_paciente(id, nombre, edad, genero, contacto, enfermedad_cronica, alergias, medicacion):
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("""
        UPDATE pacientes SET nombre=%s, edad=%s, genero=%s, contacto=%s, enfermedad_cronica=%s, alergias=%s, medicacion=%s
        WHERE id=%s
    """, (nombre, edad, genero, contacto, enfermedad_cronica, alergias, medicacion, id))
    conexion.commit()
    cursor.close()
    conexion.close()


def eliminar_paciente(id):
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM pacientes WHERE id=%s", (id,))
    conexion.commit()
    cursor.close()
    conexion.close()


# Ejemplo de uso
if __name__ == "__main__":
    # Crear un paciente
    crear_paciente("Pedro López", 40, "Masculino", "3101112233", "Hipertensión", "Ninguna", "Losartán")

    # Leer pacientes
    for paciente in leer_pacientes():
        print(paciente)

    # Actualizar paciente con id=1
    actualizar_paciente(1, "Juan Pérez", 46, "Masculino", "3101234567", "Diabetes", "Ninguna", "Metformina")

    # Eliminar paciente con id=2
    eliminar_paciente(2)