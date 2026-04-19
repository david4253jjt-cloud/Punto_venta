import customtkinter as ctk
from tkinter import messagebox
from models.user_model import UserModel


class UsuariosView:
    """Vista para crear y listar usuarios de trabajo"""

    def __init__(self, parent, current_user=None):
        self.parent = parent
        self.current_user = current_user
        self.user_model = UserModel()
        self._build()
        self._cargar_usuarios()

    def _build(self):
        top = ctk.CTkFrame(self.parent)
        top.pack(fill='x', padx=5, pady=5)

        ctk.CTkLabel(top, text='👥 Gestión de Usuarios',
                     font=ctk.CTkFont(size=20, weight='bold')).pack(side='left', padx=10)

        self.info_label = ctk.CTkLabel(top, text='', font=ctk.CTkFont(size=12), text_color='gray')
        self.info_label.pack(side='right', padx=10)

        main = ctk.CTkFrame(self.parent)
        main.pack(fill='both', expand=True, padx=5, pady=5)
        main.columnconfigure(0, weight=2)
        main.columnconfigure(1, weight=1)

        # Lista de usuarios
        left = ctk.CTkFrame(main)
        left.grid(row=0, column=0, sticky='nsew', padx=5, pady=5)
        ctk.CTkLabel(left, text='Usuarios existentes', font=ctk.CTkFont(size=16, weight='bold')).pack(anchor='w', padx=10, pady=(10, 5))
        self.usuarios_frame = ctk.CTkScrollableFrame(left)
        self.usuarios_frame.pack(fill='both', expand=True, padx=10, pady=5)

        # Formulario de creación
        right = ctk.CTkFrame(main)
        right.grid(row=0, column=1, sticky='nsew', padx=5, pady=5)
        ctk.CTkLabel(right, text='Crear trabajador', font=ctk.CTkFont(size=16, weight='bold')).pack(anchor='w', padx=10, pady=(10, 5))

        campos = [
            ('Usuario', 'username'),
            ('Contraseña', 'password'),
            ('Nombre completo', 'nombre'),
        ]

        self.entries = {}
        for label_text, key in campos:
            ctk.CTkLabel(right, text=label_text).pack(anchor='w', padx=10, pady=(10, 0))
            entry = ctk.CTkEntry(right, show='•' if key == 'password' else None)
            entry.pack(fill='x', padx=10, pady=5)
            self.entries[key] = entry

        ctk.CTkButton(right, text='Crear usuario', command=self._crear_usuario).pack(fill='x', padx=10, pady=15)
        ctk.CTkButton(right, text='Actualizar lista', command=self._cargar_usuarios, fg_color='transparent', border_width=1).pack(fill='x', padx=10)

    def _cargar_usuarios(self):
        for child in self.usuarios_frame.winfo_children():
            child.destroy()

        usuarios = self.user_model.listar_usuarios()
        total_activos = self.user_model.contar_usuarios_por_rol('usuario')
        self.info_label.configure(text=f'Usuarios de trabajo: {total_activos}/5')

        if not usuarios:
            ctk.CTkLabel(self.usuarios_frame, text='No hay usuarios registrados aún.', text_color='gray').pack(pady=10)
            return

        for usuario in usuarios:
            # Crear un frame para cada usuario
            user_frame = ctk.CTkFrame(self.usuarios_frame)
            user_frame.pack(fill='x', padx=5, pady=2)

            estado = 'Activo' if usuario['activo'] else 'Inactivo'
            texto = f"{usuario['username']} - {usuario['nombre'] or '-'} ({usuario['rol']}) - {estado}"

            # Label con info del usuario
            label = ctk.CTkLabel(user_frame, text=texto, anchor='w')
            label.pack(side='left', fill='x', expand=True, padx=10, pady=5)

            # Botón de eliminar (para usuarios inactivos y activos, excepto el usuario actual)
            if usuario['id'] != self.current_user.get('id'):
                button_text = 'Desactivar' if usuario['activo'] else 'Eliminar'
                delete_btn = ctk.CTkButton(
                    user_frame, text=button_text, width=80, height=30,
                    fg_color='red', command=lambda uid=usuario['id']: self._eliminar_usuario(uid)
                )
                delete_btn.pack(side='right', padx=5, pady=5)

    def _crear_usuario(self):
        username = self.entries['username'].get().strip()
        password = self.entries['password'].get().strip()
        nombre = self.entries['nombre'].get().strip()

        if not username or not password or not nombre:
            messagebox.showerror('Error', 'Completa todos los campos para crear el usuario')
            return

        try:
            self.user_model.crear_usuario(username, password, nombre, rol='usuario', current_user=self.current_user)
            messagebox.showinfo('Éxito', 'Usuario creado correctamente')
            self.entries['username'].delete(0, 'end')
            self.entries['password'].delete(0, 'end')
            self.entries['nombre'].delete(0, 'end')
            self._cargar_usuarios()
        except ValueError as err:
            messagebox.showerror('Error', str(err))
        except Exception as err:
            messagebox.showerror('Error', f'No se pudo crear el usuario: {err}')

    def _eliminar_usuario(self, user_id):
        """Eliminar un usuario con confirmación"""
        # Obtener información del usuario
        usuario = self.user_model.obtener_por_id(user_id)
        if not usuario:
            messagebox.showerror('Error', 'Usuario no encontrado')
            return

        # Determinar el tipo de eliminación
        if usuario['activo']:
            mensaje = f'¿Estás seguro de que quieres desactivar al usuario "{usuario["username"]}"?\n\nEl usuario podrá ser reactivado posteriormente.'
            accion = 'desactivar'
        else:
            mensaje = f'¿Estás seguro de que quieres eliminar permanentemente al usuario "{usuario["username"]}"?\n\nEsta acción no se puede deshacer.'
            accion = 'eliminar permanentemente'

        if messagebox.askyesno('Confirmar eliminación', mensaje):
            try:
                self.user_model.eliminar_usuario(user_id, current_user=self.current_user)
                mensaje_exito = f'Usuario {accion} correctamente'
                messagebox.showinfo('Éxito', mensaje_exito)
                self._cargar_usuarios()
            except ValueError as err:
                messagebox.showerror('Error', str(err))
            except Exception as err:
                messagebox.showerror('Error', f'No se pudo eliminar el usuario: {err}')
