import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from api_python.crud_pacientes import leer_pacientes, crear_paciente, actualizar_paciente, eliminar_paciente
from datetime import datetime
from functools import wraps
import time

app = Flask(__name__)
app.secret_key = 'tu_clave_secreta_aqui'  # Necesario para flash messages

# Configuración de caché simple
cache = {}
CACHE_DURATION = 300  # 5 minutos

def cache_result(duration=CACHE_DURATION):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            cache_key = f"{f.__name__}_{str(args)}_{str(kwargs)}"
            now = time.time()
            
            if cache_key in cache:
                result, timestamp = cache[cache_key]
                if now - timestamp < duration:
                    return result
            
            result = f(*args, **kwargs)
            cache[cache_key] = (result, now)
            return result
        return decorated_function
    return decorator

@cache_result(duration=60)  # Caché de 1 minuto para estadísticas
def get_pacientes_data():
    pacientes = leer_pacientes()
    total_pacientes = len(pacientes)
    nuevos_hoy = sum(1 for p in pacientes if p[8].date() == datetime.now().date())
    casos_diabetes = sum(1 for p in pacientes if p[5] and 'diabetes' in p[5].lower())
    casos_hipertension = sum(1 for p in pacientes if p[5] and 'hipertension' in p[5].lower())
    
    return {
        'pacientes': pacientes,
        'total_pacientes': total_pacientes,
        'nuevos_hoy': nuevos_hoy,
        'casos_diabetes': casos_diabetes,
        'casos_hipertension': casos_hipertension
    }

@app.route('/')
def index():
    try:
        data = get_pacientes_data()
        return render_template('index.html', **data)
    except Exception as e:
        flash(f'Error al cargar los datos: {str(e)}', 'error')
        return render_template('index.html', pacientes=[])

# Endpoint para actualizar caché
@app.route('/api/refresh-cache')
def refresh_cache():
    global cache
    cache.clear()
    return jsonify({'status': 'success', 'message': 'Caché actualizado'})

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
        if request.method == 'POST':
            try:
                # Limpiar caché antes de actualizar
                cache.clear()
                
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
                
                # Si es una petición AJAX, devolver JSON
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return jsonify({
                        'status': 'success',
                        'message': 'Paciente actualizado exitosamente'
                    })
                else:
                    flash('Paciente actualizado exitosamente', 'success')
                    return redirect(url_for('index'))
                    
            except Exception as e:
                error_msg = f'Error al actualizar el paciente: {str(e)}'
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return jsonify({
                        'status': 'error',
                        'message': error_msg
                    }), 400
                else:
                    flash(error_msg, 'error')
                    return redirect(url_for('index'))
        else:
            # GET request - mostrar página de edición (fallback)
            pacientes = leer_pacientes()
            paciente = next((p for p in pacientes if p[0] == id), None)
            if not paciente:
                flash('Paciente no encontrado', 'error')
                return redirect(url_for('index'))
            return render_template('editar.html', paciente=paciente)
            
    except Exception as e:
        error_msg = f'Error al cargar los datos del paciente: {str(e)}'
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'status': 'error',
                'message': error_msg
            }), 500
        else:
            flash(error_msg, 'error')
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
    # Configuración para acceso en red
    import socket
    
    # Obtener la IP local automáticamente
    def get_local_ip():
        try:
            # Conectar a una dirección externa para obtener la IP local
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    local_ip = get_local_ip()
    port = 5000
    
    print("=" * 60)
    print("🏥 MediControl - Sistema de Gestión de Pacientes")
    print("=" * 60)
    print(f"📱 Acceso local:    http://localhost:{port}")
    print(f"🌐 Acceso en red:   http://{local_ip}:{port}")
    print("=" * 60)
    print("📋 Para acceder desde otros dispositivos:")
    print(f"   • Celular/Tablet: http://{local_ip}:{port}")
    print(f"   • Otra computadora: http://{local_ip}:{port}")
    print("=" * 60)
    print("⚠️  Asegúrate de que todos los dispositivos estén en la misma red WiFi")
    print("🔄 Presiona Ctrl+C para detener el servidor")
    print("=" * 60)
    
    # Ejecutar la aplicación
    app.run(
        host='0.0.0.0',  # Permite acceso desde cualquier IP
        port=port,
        debug=True,
        threaded=True  # Permite múltiples conexiones simultáneas
    )
