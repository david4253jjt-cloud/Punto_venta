import customtkinter as ctk
from views.productos_view import ProductosView
from views.ventas_view import VentasView
from views.historial_view import HistorialView
from views.usuarios_view import UsuariosView
from config import APP_CONFIG

class MainWindow:
    """Ventana principal con navegación lateral"""

    def __init__(self, user=None, on_logout=None):
        self.user = user  # Usuario autenticado
        self.on_logout = on_logout  # Callback para cerrar sesión

        ctk.set_appearance_mode(APP_CONFIG['theme'])
        ctk.set_default_color_theme(APP_CONFIG['color'])

        self.root = ctk.CTk()
        self.root.title(APP_CONFIG['title'])
        self.root.geometry('1200x700')
        self.root.minsize(900, 600)

        self._build_layout()
        self._show_section('inventario')

    def _build_layout(self):
        """Construye el layout de 2 columnas: sidebar + contenido"""
        # Sidebar izquierdo
        self.sidebar = ctk.CTkFrame(self.root, width=200, corner_radius=0)
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)

        # Área de contenido principal
        self.content = ctk.CTkFrame(self.root)
        self.content.pack(side='right', fill='both', expand=True, padx=10, pady=10)

        # Logo / Título en sidebar
        ctk.CTkLabel(self.sidebar, text=' InvSys',
                     font=ctk.CTkFont(size=22, weight='bold')).pack(pady=20)

        # Información del usuario
        if self.user:
            user_frame = ctk.CTkFrame(self.sidebar, fg_color='transparent')
            user_frame.pack(fill='x', padx=10, pady=(0, 20))

            ctk.CTkLabel(
                user_frame,
                text=f"👤 {self.user['nombre']}",
                font=ctk.CTkFont(size=12, weight='bold')
            ).pack(anchor='w')

            ctk.CTkLabel(
                user_frame,
                text=f"Rol: {self.user['rol'].title()}",
                font=ctk.CTkFont(size=10),
                text_color='gray'
            ).pack(anchor='w')

        # Botones de navegación
        nav_items = [
            ('Inventario',  'inventario'),
            ('Nueva Venta', 'venta'),
            ('Historial',   'historial'),
        ]
        if self.user and self.user.get('rol') == 'admin':
            nav_items.append(('Usuarios', 'usuarios'))
        self.nav_buttons = {}
        for label, key in nav_items:
            btn = ctk.CTkButton(
                self.sidebar, text=label, width=180,
                command=lambda k=key: self._show_section(k),
                corner_radius=8, height=45,
                font=ctk.CTkFont(size=14)
            )
            btn.pack(pady=5, padx=10)
            self.nav_buttons[key] = btn

        # Botón de cerrar sesión
        if self.on_logout:
            ctk.CTkButton(
                self.sidebar, text=' Cerrar Sesión',
                command=self.on_logout, width=180, height=35,
                fg_color='transparent', border_width=1, text_color='red'
            ).pack(pady=(20, 5), padx=10)

        # Botón de tema en la parte inferior del sidebar
        ctk.CTkButton(
            self.sidebar, text=' Cambiar Tema',
            command=self._toggle_theme, width=180, height=35,
            fg_color='transparent', border_width=1
        ).pack(side='bottom', pady=15, padx=10)

    def _show_section(self, key):
        """Muestra la sección seleccionada en el área de contenido"""
        # Limpiar contenido actual
        for widget in self.content.winfo_children():
            widget.destroy()

        # Cargar la vista correspondiente
        if key == 'inventario':
            ProductosView(self.content)
        elif key == 'venta':
            VentasView(self.content, self.user)
        elif key == 'historial':
            HistorialView(self.content)
        elif key == 'usuarios':
            UsuariosView(self.content, self.user)

    def _toggle_theme(self):
        """Alterna entre tema oscuro y claro"""
        current = ctk.get_appearance_mode()
        new_mode = 'Light' if current == 'Dark' else 'Dark'
        ctk.set_appearance_mode(new_mode)

    def run(self):
        self.root.mainloop()
