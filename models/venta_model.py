from models.database import db
from models.producto_model import producto_model
import datetime

class VentaModel:
    """CRUD de ventas con descuento automático de stock"""

    def __init__(self):
        self._asegurar_campos_usuario()

    def _asegurar_campos_usuario(self):
        """Asegura que la tabla de ventas tenga campos para el usuario/empleado"""
        try:
            usuario_id = db.execute_query("SHOW COLUMNS FROM ventas LIKE 'usuario_id'", fetch=True)
            if not usuario_id:
                db.execute_query("ALTER TABLE ventas ADD COLUMN usuario_id INT NULL AFTER notas")

            usuario_nombre = db.execute_query("SHOW COLUMNS FROM ventas LIKE 'usuario_nombre'", fetch=True)
            if not usuario_nombre:
                db.execute_query("ALTER TABLE ventas ADD COLUMN usuario_nombre VARCHAR(100) NULL AFTER usuario_id")
        except Exception as e:
            print(f'No se pudo actualizar esquema de ventas con datos de usuario: {e}')

    def _generar_folio(self):
        """Genera folio único: VNT-YYYYMMDD-NNNN"""
        hoy = datetime.date.today().strftime('%Y%m%d')
        query = "SELECT COUNT(*) as c FROM ventas WHERE folio LIKE %s"
        res = db.execute_query(query, (f'VNT-{hoy}%',), fetch=True)
        n = res[0]['c'] + 1 if res else 1
        return f'VNT-{hoy}-{n:04d}'

    def crear_venta(self, items, cliente='Público General',
                    metodo_pago='efectivo', descuento=0.0, notas='', usuario_id=None,
                    usuario_nombre=None):
        """
        Crea una venta completa con sus detalles.
        items = lista de dicts: {producto_id, cantidad, precio_unit}
        """
        # Calcular total
        total = sum(i['cantidad'] * i['precio_unit'] for i in items)
        total -= descuento
        folio = self._generar_folio()

        # Insertar venta
        try:
            query_venta = '''
                INSERT INTO ventas (folio, cliente, total, descuento, metodo_pago, notas, usuario_id, usuario_nombre)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            '''
            venta_id = db.execute_query(query_venta, (
                folio, cliente, total, descuento, metodo_pago, notas,
                usuario_id, usuario_nombre
            ))
        except Exception as e:
            if 'Unknown column' in str(e):
                query_venta = '''
                    INSERT INTO ventas (folio, cliente, total, descuento, metodo_pago, notas)
                    VALUES (%s, %s, %s, %s, %s, %s)
                '''
                venta_id = db.execute_query(query_venta,
                    (folio, cliente, total, descuento, metodo_pago, notas))
            else:
                raise

        # Insertar detalles y descontar stock
        for item in items:
            query_det = '''
                INSERT INTO detalle_ventas (venta_id, producto_id, cantidad,precio_unit)
                VALUES (%s, %s, %s, %s)
            '''
            db.execute_query(query_det, (
                venta_id, item['producto_id'], item['cantidad'], item['precio_unit']
            ))
            # ← DESCUENTA EL STOCK AUTOMÁTICAMENTE
            producto_model.descontar_stock(item['producto_id'], item['cantidad'])

        return venta_id, folio

    def obtener_todas(self):
        query = 'SELECT * FROM ventas ORDER BY created_at DESC'
        return db.execute_query(query, fetch=True)

    def buscar_por_folio(self, folio):
        query = "SELECT * FROM ventas WHERE folio LIKE %s"
        return db.execute_query(query, (f'%{folio}%',), fetch=True)

    def buscar_por_fecha(self, fecha_inicio, fecha_fin):
        query = '''
            SELECT * FROM ventas
            WHERE DATE(created_at) BETWEEN %s AND %s
            ORDER BY created_at DESC
        '''
        return db.execute_query(query, (fecha_inicio, fecha_fin), fetch=True)

    def obtener_detalle(self, venta_id):
        query = '''
            SELECT dv.*, p.nombre AS producto_nombre, p.codigo
            FROM detalle_ventas dv
            JOIN productos p ON dv.producto_id = p.id
            WHERE dv.venta_id = %s
        '''
        return db.execute_query(query, (venta_id,), fetch=True)

    def cancelar_venta(self, venta_id):
        """Cancela la venta y restaura el stock"""
        # Obtener detalles antes de cancelar
        detalles = self.obtener_detalle(venta_id)

        # Restaurar stock
        for det in detalles:
            query = 'UPDATE productos SET stock = stock + %s WHERE id = %s'
            db.execute_query(query, (det['cantidad'], det['producto_id']))

        # Marcar como cancelada
        query = "UPDATE ventas SET estado='cancelada' WHERE id=%s"
        db.execute_query(query, (venta_id,))

venta_model = VentaModel()
