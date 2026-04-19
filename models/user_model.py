import bcrypt
from models.database import db

class UserModel:
    """Modelo para gestión de usuarios y autenticación"""

    def crear_usuario(self, username, password, nombre, rol='usuario', current_user=None):
        """Crear un nuevo usuario con contraseña hasheada - Solo admin puede crear usuarios"""
        if current_user is None or current_user.get('rol') != 'admin':
            raise ValueError('Solo el administrador puede crear usuarios.')

        if rol == 'usuario':
            total = self.contar_usuarios_por_rol(rol)
            if total >= 5:
                raise ValueError('No se pueden crear más de 5 usuarios con el mismo rol.')

        # Hash de la contraseña
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        query = '''
            INSERT INTO usuarios (username, password_hash, nombre, rol)
            VALUES (%s, %s, %s, %s)
        '''
        params = (username, password_hash, nombre, rol)
        return db.execute_query(query, params)

    def autenticar(self, username, password):
        """Verificar credenciales de usuario"""
        query = '''
            SELECT id, username, password_hash, nombre, rol
            FROM usuarios
            WHERE username = %s AND activo = TRUE
        '''
        result = db.execute_query(query, (username,), fetch=True)

        if result and len(result) > 0:
            user = result[0]
            # Verificar contraseña
            if bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
                return {
                    'id': user['id'],
                    'username': user['username'],
                    'nombre': user['nombre'],
                    'rol': user['rol']
                }
        return None

    def obtener_por_username(self, username):
        """Obtener usuario por nombre de usuario"""
        query = '''
            SELECT id, username, nombre, rol, activo, fecha_creacion
            FROM usuarios
            WHERE username = %s
        '''
        result = db.execute_query(query, (username,), fetch=True)
        return result[0] if result else None

    def obtener_por_id(self, user_id):
        """Obtener usuario por ID"""
        query = '''
            SELECT id, username, nombre, rol, activo, fecha_creacion
            FROM usuarios
            WHERE id = %s
        '''
        result = db.execute_query(query, (user_id,), fetch=True)
        return result[0] if result else None

    def cambiar_password(self, username, nueva_password):
        """Cambiar contraseña de usuario"""
        password_hash = bcrypt.hashpw(nueva_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        query = '''
            UPDATE usuarios
            SET password_hash = %s
            WHERE username = %s
        '''
        return db.execute_query(query, (password_hash, username))

    def listar_usuarios(self):
        """Obtener lista de todos los usuarios"""
        query = '''
            SELECT id, username, nombre, rol, activo, fecha_creacion
            FROM usuarios
            ORDER BY username
        '''
        return db.execute_query(query, fetch=True)

    def contar_usuarios_por_rol(self, rol='usuario'):
        """Contar usuarios activos por rol"""
        query = '''
            SELECT COUNT(*) AS total
            FROM usuarios
            WHERE rol = %s AND activo = TRUE
        '''
        result = db.execute_query(query, (rol,), fetch=True)
        return result[0]['total'] if result else 0

    def eliminar_usuario(self, user_id, current_user=None):
        """Eliminar (desactivar o eliminar permanentemente) un usuario - Solo admin puede eliminar usuarios"""
        if current_user is None or current_user.get('rol') != 'admin':
            raise ValueError('Solo el administrador puede eliminar usuarios.')

        # No permitir que un admin se elimine a sí mismo
        if current_user.get('id') == user_id:
            raise ValueError('No puedes eliminar tu propia cuenta.')

        # Verificar si el usuario está activo
        query_check = "SELECT activo FROM usuarios WHERE id = %s"
        result = db.execute_query(query_check, (user_id,), fetch=True)

        if not result:
            raise ValueError('Usuario no encontrado.')

        is_active = result[0]['activo']

        if is_active:
            # Si está activo, marcar como inactivo
            query = '''
                UPDATE usuarios
                SET activo = FALSE
                WHERE id = %s
            '''
            return db.execute_query(query, (user_id,))
        else:
            # Si ya está inactivo, eliminar permanentemente
            query = '''
                DELETE FROM usuarios
                WHERE id = %s
            '''
            return db.execute_query(query, (user_id,))