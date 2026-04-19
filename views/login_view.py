import customtkinter as ctk
from tkinter import messagebox
from models.user_model import UserModel
from config import APP_CONFIG

class LoginWindow:
    """Ventana de inicio de sesión"""

    def __init__(self, on_login_success):
        self.on_login_success = on_login_success
        self.user_model = UserModel()

        # Configurar apariencia
        ctk.set_appearance_mode(APP_CONFIG['theme'])
        ctk.set_default_color_theme(APP_CONFIG['color'])

        # Crear ventana
        self.root = ctk.CTk()
        self.root.title('Inicio de Sesión - Sistema de Inventario')
        self.root.geometry('400x500')
        self.root.resizable(False, False)

        # Centrar ventana
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

        self._build_ui()

    def _build_ui(self):
        """Construir la interfaz de usuario"""
        # Frame principal
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Título
        title_label = ctk.CTkLabel(
            main_frame,
            text='Sistema de Inventario\ny Ventas',
            font=ctk.CTkFont(size=24, weight='bold')
        )
        title_label.pack(pady=(30, 40))

        # Frame para el formulario
        form_frame = ctk.CTkFrame(main_frame, fg_color='transparent')
        form_frame.pack(fill='x', padx=30)

        # Usuario
        user_label = ctk.CTkLabel(form_frame, text='Usuario:', font=ctk.CTkFont(size=14))
        user_label.pack(anchor='w', pady=(0, 5))

        self.user_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text='Ingrese su usuario',
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.user_entry.pack(fill='x', pady=(0, 20))
        self.user_entry.focus()  # Enfocar el campo de usuario

        # Contraseña
        pass_label = ctk.CTkLabel(form_frame, text='Contraseña:', font=ctk.CTkFont(size=14))
        pass_label.pack(anchor='w', pady=(0, 5))

        self.pass_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text='Ingrese su contraseña',
            show='•',
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.pass_entry.pack(fill='x', pady=(0, 30))

        # Botón de iniciar sesión
        login_btn = ctk.CTkButton(
            form_frame,
            text='Iniciar Sesión',
            command=self._login,
            height=45,
            font=ctk.CTkFont(size=16, weight='bold')
        )
        login_btn.pack(fill='x', pady=(0, 20))

        # Información de usuario por defecto
        info_frame = ctk.CTkFrame(form_frame, fg_color='transparent')
        info_frame.pack(fill='x', pady=(20, 0))

        info_label = ctk.CTkLabel(
            info_frame,
            text='Usuario por defecto:\nUsuario: admin\nContraseña: admin123',
            font=ctk.CTkFont(size=12),
            text_color='gray'
        )
        info_label.pack()

        # Bind para Enter
        self.root.bind('<Return>', lambda e: self._login())

    def _login(self):
        """Procesar el inicio de sesión"""
        username = self.user_entry.get().strip()
        password = self.pass_entry.get()

        if not username or not password:
            messagebox.showerror('Error', 'Por favor ingrese usuario y contraseña')
            return

        # Intentar autenticar
        user = self.user_model.autenticar(username, password)

        if user:
            # Login exitoso
            self.root.destroy()
            self.on_login_success(user)
        else:
            # Login fallido
            messagebox.showerror('Error', 'Usuario o contraseña incorrectos')
            self.pass_entry.delete(0, 'end')
            self.pass_entry.focus()

    def run(self):
        """Ejecutar la ventana"""
        self.root.mainloop()