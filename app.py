import psutil # Librería para la telemetría
from controls.srv_controller import ServidorController
from flask import Flask, render_template, request, redirect
from flask import Response

# Inicializamos el servidor web e indicamos que nuestras vistas están en la carpeta 'views'
app = Flask(__name__, template_folder='views')
controlador = ServidorController()

# Creamos nuestra primera ruta web (La página principal)
@app.route('/')

def index():
    # 1. El controlador pide los datos al modelo (MySQL)
    datos = controlador.obtener_inventario_completo()

    # 2. Datos en Tiempo Real (Telemetría de la Clase 4)
    telemetria = {
        'cpu': psutil.cpu_percent(interval=1),
        'ram': psutil.virtual_memory().percent,
        'disco': psutil.disk_usage('/').percent
    }

    # 3. Si 'datos' es None o hay error, enviamos una lista vacía
    # para que el HTML muestre el mensaje "No hay datos"
    if datos is None:
        datos = []
            
    return render_template('index.html', servidores=datos, monitoreo=telemetria)

# Nuevas rutas
#Servidores
@app.route('/registroservidor')

def vista_registro():
    """ Muestra el formulario de registro de servidores """
    return render_template('registroservidor.html')

@app.route('/guardar_servidor', methods=['POST'])

def guardar_servidor():
    """ Recibe el formulario y lo envia al controlador """
    datos_formulario = {
        'hostname': request.form['hostname'],
        'ip': request.form['ip'],
        'so': request.form['so']
    }
    
    controlador.registrar_servidor(datos_formulario)
    return redirect('/')

#Componentes
@app.route('/registrocomp')
def vista_registrocomp():
    """Muestra el formulario de registro de componentes con los servidores disponibles"""
    # Buscamos los servidores activos en la BD
    lista_servidores = controlador.obtener_solo_servidores()
    
    # Se los enviamos al HTML mediante la variable 'servidores'
    return render_template('registrocomp.html', servidores=lista_servidores)

@app.route('/guardar_comp', methods=['POST'])
def guardar_componentes():
    datos_formulario = {
        'id_servidor': request.form['id_servidor'], # <-- Capturamos la FK del formulario
        'tipo': request.form['tipo'],
        'especificacion': request.form['especificacion'],
        'capacidad': request.form['capacidad']
    }
    
    controlador.registrar_componente(datos_formulario)
    return redirect('/')

@app.route('/descargar_reporte')
def descargar_reporte():
    """Genera y descarga el inventario actual en un archivo CSV"""
    # 1. Obtenemos el string largo con el formato CSV del controlador
    contenido_csv = controlador.generar_reporte_csv()
    
    # 2. Retornamos la respuesta HTTP configurando el tipo de archivo
    # y forzamos la descarga asignándole un nombre al archivo adjunto
    return Response(
        contenido_csv,
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=inventario_cloudcore.csv"}
    )

if __name__ == "__main__":
    # Arrancamos el servidor en el puerto 5000
    print("Iniciando servidor web en http://127.0.0.1:5000")
    app.run(debug=True, port=5000)