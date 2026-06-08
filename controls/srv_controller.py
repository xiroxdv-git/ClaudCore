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
    
    def registrar_auditoria(self, accion, descripcion):
        """ Método privado para generar bitacora de auditoria """
        sql = "INSERT INTO auditoria (tabla_afectada, accion, descripcion) VALUES (%s, %s, %s)"
        valores = ('infraestructura', accion, descripcion)
        self.db.ejecutar_query(sql, valores)
        
    def registrar_servidor(self, datos):
        """ Registra un nuevo servidor en la base de datos """
        sql_srv = "INSERT INTO servidores (hostname, direccion_ip, sistema_operativo) VALUES (%s, %s, %s)"
        valores_srv = (datos['hostname'], datos['ip'], datos['so'])
    
        if self.db.ejecutar_query(sql_srv, valores_srv):
            # Si el servidor se registra correctamente, también registramos la aud
            self.registrar_auditoria('INSERT', f"Alta de servidor {datos['hostname']} ({datos['ip']})")
            return True
        return False