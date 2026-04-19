import customtkinter as ctk
import os # NUEVO
from utils.generador_tickets import generar_ticket_pdf # NUEVO
from models.producto_model import producto_model
from models.venta_model import venta_model

class VentasView:
    """Interfaz para registrar una nueva venta"""

    def __init__(self, parent, user=None):
        self.parent = parent
        self.user = user
        self.carrito = []
        self._product_rows = {}
        self._selected_product = None
        self._build()

    def _build(self):
        ctk.CTkLabel(self.parent, text='🛒 Nueva Venta',
                     font=ctk.CTkFont(size=20, weight='bold')).pack(pady=10)

        main = ctk.CTkFrame(self.parent)
        main.pack(fill='both', expand=True, padx=5)
        main.columnconfigure(0, weight=2)
        main.columnconfigure(1, weight=1)

        # ── PANEL IZQUIERDO: BÚSQUEDA Y SELECCIÓN ──
        left = ctk.CTkFrame(main)
        left.grid(row=0, column=0, sticky='nsew', padx=5)

        ctk.CTkLabel(left, text='Buscar Producto:').pack(anchor='w', padx=5, pady=5)
        self.buscar_var = ctk.StringVar()
        
        # Guardamos el entry en una variable de clase (self.buscar_entry) para poder hacerle 'focus' más adelante
        self.buscar_entry = ctk.CTkEntry(left, textvariable=self.buscar_var, placeholder_text='Nombre o código...')
        self.buscar_entry.pack(fill='x', padx=5)
        self.buscar_entry.bind('<KeyRelease>', lambda e: self._buscar_producto())

        self.lista_productos = ctk.CTkScrollableFrame(left, height=300)
        self.lista_productos.pack(fill='both', expand=True, padx=5, pady=5)

        # Controles inferiores del panel izquierdo
        bottom_left = ctk.CTkFrame(left, fg_color="transparent")
        bottom_left.pack(fill='x', pady=5)

        ctk.CTkLabel(bottom_left, text='Cantidad:').pack(side='left', padx=5)
        self.cant_var = ctk.StringVar(value='1')
        ctk.CTkEntry(bottom_left, textvariable=self.cant_var, width=60).pack(side='left', padx=5)
        
        self.msg_izq = ctk.CTkLabel(bottom_left, text='', text_color='#FF6B6B')
        self.msg_izq.pack(side='left', padx=10)

        # Botón original para agregar el producto actual al carrito
        ctk.CTkButton(left, text='➕ Agregar al carrito',
                      command=self._agregar_al_carrito).pack(pady=(8, 4), padx=5, fill='x')

        # --- NUEVO BOTÓN SOLICITADO ---
        ctk.CTkButton(left, text='🔄 Agregar otro objeto a la venta',
                      command=self._preparar_nuevo_articulo,
                      fg_color='#1976D2', hover_color='#1565C0').pack(pady=(4, 8), padx=5, fill='x')
        # ------------------------------

        # ── PANEL DERECHO: CARRITO Y COBRO ──
        right = ctk.CTkFrame(main)
        right.grid(row=0, column=1, sticky='nsew', padx=5)

        ctk.CTkLabel(right, text='Carrito de Compras',
                     font=ctk.CTkFont(weight='bold')).pack(pady=5)
        self.carrito_frame = ctk.CTkScrollableFrame(right, height=280)
        self.carrito_frame.pack(fill='both', expand=True, padx=5)

        self.total_label = ctk.CTkLabel(right, text='Total: $0.00',
                                        font=ctk.CTkFont(size=22, weight='bold'), text_color="#66BB6A")
        self.total_label.pack(pady=10)

        if self.user:
            ctk.CTkLabel(right, text=f'Empleado: {self.user["nombre"]}', anchor='w').pack(fill='x', padx=5, pady=(0, 5))

        ctk.CTkLabel(right, text='Cliente:').pack(anchor='w', padx=5)
        self.cliente_var = ctk.StringVar(value='Público General')
        ctk.CTkEntry(right, textvariable=self.cliente_var).pack(fill='x', padx=5)

        ctk.CTkLabel(right, text='Método de pago:').pack(anchor='w', padx=5)
        self.pago_var = ctk.StringVar(value='efectivo')
        ctk.CTkOptionMenu(right, values=['efectivo','tarjeta','transferencia'],
                          variable=self.pago_var).pack(fill='x', padx=5, pady=3)

        self.msg_der = ctk.CTkLabel(right, text='', text_color='#FF6B6B')
        self.msg_der.pack(pady=(5,0))

        ctk.CTkButton(right, text='💰 COBRAR',
                      command=self._cobrar,
                      height=45, font=ctk.CTkFont(size=16, weight='bold'),
                      fg_color='#2E7D32', hover_color='#1B5E20').pack(fill='x', padx=5, pady=8)

        self._buscar_producto()

    # --- NUEVA FUNCIÓN PARA EL BOTÓN ---
    def _preparar_nuevo_articulo(self):
        """Limpia el buscador y prepara la vista para agregar el siguiente producto."""
        self.buscar_var.set('')           # Limpia el texto de búsqueda
        self._buscar_producto()           # Recarga la lista completa
        self.cant_var.set('1')            # Reinicia la cantidad a 1
        self.buscar_entry.focus()         # Pone el cursor en la barra de búsqueda automáticamente
        self.msg_izq.configure(text="🔍 Listo para el siguiente artículo", text_color="#1976D2")
    # -----------------------------------

    def _buscar_producto(self):
        termino = self.buscar_var.get().strip()
        prods = producto_model.buscar(termino) if termino else producto_model.obtener_todos()

        for w in self.lista_productos.winfo_children():
            w.destroy()
        
        self._product_rows = {}
        self._selected_product = None 
        
        # Solo limpiar el mensaje si no estamos viniendo del botón de "preparar nuevo"
        if self.msg_izq.cget("text") != "🔍 Listo para el siguiente artículo":
            self.msg_izq.configure(text="") 

        for prod in prods:
            row = ctk.CTkFrame(self.lista_productos, fg_color="transparent", cursor="hand2")
            row.pack(fill='x', pady=1)
            
            color_stock = "#FF6B6B" if prod['stock'] <= 0 else "white"
            texto = f"[{prod['codigo']}] {prod['nombre']}  -  Stock: {prod['stock']}  -  ${prod['precio_venta']:.2f}"
            
            lbl = ctk.CTkLabel(row, text=texto, anchor='w', text_color=color_stock)
            lbl.pack(side='left', padx=5, fill='x', expand=True)
            
            pid = prod['id']
            self._product_rows[pid] = row
            
            row.bind('<Button-1>', lambda e, p=prod: self._seleccionar_producto(p))
            lbl.bind('<Button-1>', lambda e, p=prod: self._seleccionar_producto(p))

    def _seleccionar_producto(self, prod):
        for row in self._product_rows.values():
            row.configure(fg_color="transparent")
        
        self._selected_product = prod
        self._product_rows[prod['id']].configure(fg_color="#1f538d") 
        self.cant_var.set('1') 
        self.msg_izq.configure(text="")

    def _agregar_al_carrito(self):
        if not self._selected_product:
            self.msg_izq.configure(text="⚠️ Selecciona un producto", text_color="#FF6B6B")
            return
        
        try:
            cantidad = int(self.cant_var.get())
        except ValueError:
            self.msg_izq.configure(text="⚠️ Cantidad inválida", text_color="#FF6B6B")
            return

        if cantidad <= 0:
            self.msg_izq.configure(text="⚠️ Cantidad debe ser mayor a 0", text_color="#FF6B6B")
            return
            
        if cantidad > self._selected_product['stock']:
            self.msg_izq.configure(text=f"⚠️ Solo hay {self._selected_product['stock']} en stock", text_color="#FF6B6B")
            return

        producto_existente = next((item for item in self.carrito if item['producto_id'] == self._selected_product['id']), None)

        if producto_existente:
            nueva_cantidad = producto_existente['cantidad'] + cantidad
            if nueva_cantidad > self._selected_product['stock']:
                self.msg_izq.configure(text=f"⚠️ Límite de stock excedido en carrito.", text_color="#FF6B6B")
                return
            producto_existente['cantidad'] = nueva_cantidad
        else:
            item = {
                'producto_id': self._selected_product['id'],
                'nombre':      self._selected_product['nombre'],
                'cantidad':    cantidad,
                'precio_unit': float(self._selected_product['precio_venta'])
            }
            self.carrito.append(item)
            
        self.msg_izq.configure(text="✅ Agregado al carrito", text_color="#66BB6A")
        self._actualizar_carrito()

    def _quitar_del_carrito(self, producto_id):
        self.carrito = [item for item in self.carrito if item['producto_id'] != producto_id]
        self._actualizar_carrito()

    def _actualizar_carrito(self):
        for w in self.carrito_frame.winfo_children():
            w.destroy()

        total = 0
        for item in self.carrito:
            sub = item['cantidad'] * item['precio_unit']
            total += sub
            
            row = ctk.CTkFrame(self.carrito_frame, fg_color="transparent")
            row.pack(fill='x', pady=2)
            
            ctk.CTkLabel(row, text=f"{item['cantidad']}x {item['nombre']} = ${sub:.2f}", anchor='w').pack(side='left', padx=5)
            
            pid = item['producto_id']
            ctk.CTkButton(row, text="X", width=25, height=25, fg_color="#D32F2F", 
                          command=lambda p=pid: self._quitar_del_carrito(p)).pack(side='right', padx=2)

        self.total_label.configure(text=f'Total: ${total:.2f}')

    def _cobrar(self):
        if not self.carrito:
            self.msg_der.configure(text="⚠️ El carrito está vacío", text_color="#FF6B6B")
            return
            
        try:
            # 1. Tu código original para guardar en la BD (Aquí obtienes el folio)
            cliente_actual = self.cliente_var.get().strip() or 'Público General'
            metodo_pago_actual = self.pago_var.get()
            
            venta_id, folio = venta_model.crear_venta(
                self.carrito,
                cliente=cliente_actual,
                metodo_pago=metodo_pago_actual,
                usuario_id=self.user['id'] if self.user else None,
                usuario_nombre=self.user['nombre'] if self.user else None
            )
            
            # 2. NUEVO: Generar el PDF del ticket justo antes de limpiar el carrito
            try:
                ruta_pdf = generar_ticket_pdf(
                    folio=folio,
                    carrito=self.carrito,
                    cliente=cliente_actual,
                    metodo_pago=metodo_pago_actual
                )
                os.startfile(ruta_pdf) # Esto abre el PDF automáticamente en Windows
            except Exception as e_pdf:
                print(f"Error interno al crear PDF: {e_pdf}") # Evita que un fallo en el PDF cancele la vista
            
            # 3. Limpiar la interfaz (Tu código original)
            self.carrito = []
            self.cliente_var.set('Público General')
            self._actualizar_carrito()
            self._buscar_producto() 
            
            self.msg_der.configure(text=f"✅ Venta {folio} registrada", text_color="#66BB6A")
            
        except Exception as e:
            self.msg_der.configure(text=f"❌ Error: {e}", text_color="#FF6B6B")