import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.database import db
from views.login_view import LoginWindow
from views.main_window import MainWindow

def on_login_success(user):
    """Callback cuando el login es exitoso"""
    print(f"Usuario {user['username']} ({user['nombre']}) ha iniciado sesión")
    
    def on_logout():
        """Callback para cerrar sesión"""
        app.root.destroy()
        # Mostrar ventana de login nuevamente
        login_window = LoginWindow(on_login_success)
        login_window.run()
    
    # Mostrar la ventana principal
    app = MainWindow(user, on_logout)
    app.run()

if __name__ == '__main__':
    try:
        db.connect()  # Verificar conexión al iniciar

        # Mostrar ventana de login
        login_window = LoginWindow(on_login_success)
        login_window.run()

    finally:
        db.close()
