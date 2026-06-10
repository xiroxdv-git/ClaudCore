from models.database import Database

class ServidorController:
    def __init__(self):
        self.db = Database()

    def obtener_inventario_completo(self):
        """Ejecuta el INNER JOIN para unir servidores"""
        conexion = self.db.conectar()
        if conexion:
            # dictionary=True facilita el manejo de datos en la vista posteriormente
            cursor = conexion.cursor(dictionary=True)
            query = """
                SELECT s.hostname, s.direccion_ip, s.sistema_operativo,
                       c.tipo, c.especificacion, c.capacidad_gb
                FROM servidores s
                INNER JOIN componentes c ON s.id_servidor = c.id_servidor
            """

            cursor.execute(query)
            resultados = cursor.fetchall()
            cursor.close()
            conexion.close()
            return resultados
            
        return []
    
    def obtener_solo_servidores(self):
        """Retorna una lista simple de servidores para los menús desplegables"""
        conexion = self.db.conectar()
        if conexion:
            cursor = conexion.cursor(dictionary=True)
            # Solo pedimos el ID y el nombre para no sobrecargar la memoria
            query = "SELECT id_servidor, hostname FROM servidores"
            cursor.execute(query)
            resultados = cursor.fetchall()
            cursor.close()
            conexion.close()
            return resultados
        return []
    
    def generar_reporte_csv(self):
        """Genera una estructura de texto en formato CSV a partir del inventario completo"""
        datos = self.obtener_inventario_completo()
        
        # Definimos las cabeceras de las columnas del archivo EXCEL / CSV
        csv_lineas = ["Hostname,Direccion IP,Sistema Operativo,Tipo Componente,Especificacion,Capacidad GB"]
        
        # Iteramos y limpiamos los nulos para que el archivo no se rompa
        for srv in datos:
            hostname = srv['hostname']
            ip = srv['direccion_ip']
            so = srv['sistema_operativo']
            tipo = srv['tipo'] if srv['tipo'] else 'N/A'
            espec = srv['especificacion'] if srv['especificacion'] else 'N/A'
            cap = f"{srv['capacidad_gb']} GB" if srv['capacidad_gb'] else 'N/A'
            
            # Formateamos la línea separada por comas
            linea = f"{hostname},{ip},{so},{tipo},{espec},{cap}"
            csv_lineas.append(linea)
            
        # Unimos todas las líneas con saltos de línea estándar (\n)
        return "\n".join(csv_lineas)
    
    def registrar_auditoria(self, accion, descripcion):
        """ Método privado para generar bitacora de auditoria """
        sql = "INSERT INTO auditoria (tabla_afectada, accion, descripcion) VALUES (%s, %s, %s)"
        valores = ('infraestructura', accion, descripcion)
        self.db.ejecutar_query(sql, valores)
        
    def registrar_servidor(self, datos):
        """ Registra un nuevo servidor en la base de datos de manera segura """
        sql_srv = "INSERT INTO servidores (hostname, direccion_ip, sistema_operativo) VALUES (%s, %s, %s)"
        valores_srv = (datos['hostname'], datos['ip'], datos['so'])
        
        # Ejecutamos la consulta usando tu manejador de base de datos
        if self.db.ejecutar_query(sql_srv, valores_srv):
            # Si se guarda con éxito, disparamos tu bitácora de auditoría
            self.registrar_auditoria('INSERT', f"Alta de servidor {datos['hostname']} ({datos['ip']})")
            return True
        return False
        
    def registrar_componente(self, datos):
        """ Registra un nuevo componente enlazado a un servidor """
        sql_comp = "INSERT INTO componentes (id_servidor, tipo, especificacion, capacidad_gb) VALUES (%s, %s, %s, %s)"
        valores_comp = (datos['id_servidor'], datos['tipo'], datos['especificacion'], datos['capacidad'])
    
        if self.db.ejecutar_query(sql_comp, valores_comp):
            self.registrar_auditoria('INSERT', f"Alta de componente {datos['tipo']} para Servidor ID: {datos['id_servidor']}")
            return True
        return False