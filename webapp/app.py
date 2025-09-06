import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from flask import Flask, render_template, request, redirect, url_for, flash
from api_python.crud_pacientes import leer_pacientes, crear_paciente, actualizar_paciente, eliminar_paciente
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'tu_clave_secreta_aqui'  # Necesario para flash messages

@app.route('/')
def index():
    try:
        pacientes = leer_pacientes()
        # Calcular estadísticas
        total_pacientes = len(pacientes)
        nuevos_hoy = sum(1 for p in pacientes if p[8].split()[0] == datetime.now().strftime('%Y-%m-%d'))
        casos_diabetes = sum(1 for p in pacientes if p[5] and 'diabetes' in p[5].lower())
        casos_hipertension = sum(1 for p in pacientes if p[5] and 'hipertension' in p[5].lower())
        
        return render_template('index.html', 
                             pacientes=pacientes,
                             total_pacientes=total_pacientes,
                             nuevos_hoy=nuevos_hoy,
                             casos_diabetes=casos_diabetes,
                             casos_hipertension=casos_hipertension)
    except Exception as e:
        flash(f'Error al cargar los datos: {str(e)}', 'error')
        return render_template('index.html', pacientes=[])

# Ruta para agregar paciente
@app.route('/agregar', methods=['GET', 'POST'])
def agregar():
    if request.method == 'POST':
        try:
            crear_paciente(
                request.form['nombre'],
                request.form['edad'],
                request.form['genero'],
                request.form['contacto'],
                request.form['enfermedad_cronica'],
                request.form['alergias'],
                request.form['medicacion']
            )
            flash('Paciente agregado exitosamente', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            flash(f'Error al agregar el paciente: {str(e)}', 'error')
    return render_template('agregar.html')

# Ruta para editar paciente
@app.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    try:
        pacientes = leer_pacientes()
        paciente = next((p for p in pacientes if p[0] == id), None)
        if not paciente:
            flash('Paciente no encontrado', 'error')
            return redirect(url_for('index'))
        
        if request.method == 'POST':
            try:
                actualizar_paciente(
                    id,
                    request.form['nombre'],
                    request.form['edad'],
                    request.form['genero'],
                    request.form['contacto'],
                    request.form['enfermedad_cronica'],
                    request.form['alergias'],
                    request.form['medicacion']
                )
                flash('Paciente actualizado exitosamente', 'success')
                return redirect(url_for('index'))
            except Exception as e:
                flash(f'Error al actualizar el paciente: {str(e)}', 'error')
        return render_template('editar.html', paciente=paciente)
    except Exception as e:
        flash(f'Error al cargar los datos del paciente: {str(e)}', 'error')
        return redirect(url_for('index'))

# Ruta para eliminar paciente
@app.route('/eliminar/<int:id>')
def eliminar(id):
    try:
        eliminar_paciente(id)
        flash('Paciente eliminado exitosamente', 'success')
    except Exception as e:
        flash(f'Error al eliminar el paciente: {str(e)}', 'error')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
