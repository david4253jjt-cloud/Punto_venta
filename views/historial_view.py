import customtkinter as ctk

# Importación de los modelos (Asegúrate de que las rutas coincidan con tu proyecto)
from models.producto_model import producto_model
from models.venta_model import venta_model

# ==============================================================================
# VISTA DE PRODUCTOS
# ==============================================================================
class ProductosView:
    """Vista completa del inventario: lista, búsqueda, CRUD"""

    def __init__(self, parent):
        self.parent = parent
        self.productos = []
        self.selected_id = None
        self._product_rows = {}  # Diccionario para rastrear los widgets de las filas
        self._build()
        self._cargar_productos()

    def _build(self):
        # ── BARRA SUPERIOR ──────────────────────────────────────────
        top_frame = ctk.CTkFrame(self.parent)
        top_frame.pack(fill='x', padx=5, pady=5)

        ctk.CTkLabel(top_frame, text='📋 Inventario de Productos',
                     font=ctk.CTkFont(size=20, weight='bold')).pack(side='left', padx=10)

        # Búsqueda
        self.search_var = ctk.StringVar()
        search_entry = ctk.CTkEntry(
            top_frame, textvariable=self.search_var,
            placeholder_text='🔍 Buscar por nombre, código...', width=300
        )
        search_entry.pack(side='left', padx=10)
        search_entry.bind('<KeyRelease>', lambda e: self._buscar())

        ctk.CTkButton(top_frame, text='+ Agregar', width=100,
                      command=self._abrir_formulario_nuevo).pack(side='right', padx=5)
        ctk.CTkButton(top_frame, text=' Editar', width=100,
                      command=self._editar_seleccionado,
                      fg_color='transparent', border_width=1).pack(side='right', padx=5)
        ctk.CTkButton(top_frame, text='🗑 Eliminar', width=100,
                      command=self._eliminar_seleccionado,
                      fg_color='#D32F2F').pack(side='right', padx=5)

        # ── TABLA ───────────────────────────────────────────────────
        self.table_frame = ctk.CTkScrollableFrame(self.parent)
        self.table_frame.pack(fill='both', expand=True, padx=5, pady=5)

        # Encabezados
        columns = ['Código', 'Nombre', 'Categoría', 'Costo', 'Precio', 'Stock', 'Unidad']
        col_widths = [90, 220, 120, 90, 90, 70, 70]
        
        header_row = ctk.CTkFrame(self.table_frame, fg_color='#2E7D32')
        header_row.pack(fill='x', pady=(0,2))
        for col, w in zip(columns, col_widths):
            ctk.CTkLabel(header_row, text=col, width=w,
                         font=ctk.CTkFont(weight='bold'),
                         text_color='white').pack(side='left', padx=2)

        self.rows_frame = ctk.CTkFrame(self.table_frame, fg_color='transparent')
        self.rows_frame.pack(fill='both', expand=True)

        # ── PANEL INFERIOR: ALERTA STOCK BAJO ───────────────────────
        self.alert_label = ctk.CTkLabel(
            self.parent, text='', text_color='#FF6B6B',
            font=ctk.CTkFont(size=13))
        self.alert_label.pack(side='bottom', pady=5)

    def _cargar_productos(self, termino=None):
        for w in self.rows_frame.winfo_children():
            w.destroy()
        
        self._product_rows = {}  
        
        if termino:
            self.productos = producto_model.buscar(termino)
        else:
            self.productos = producto_model.obtener_todos()

        col_widths = [90, 220, 120, 90, 90, 70, 70]

        for i, prod in enumerate(self.productos):
            bg_base = '#1E1E2E' if i % 2 == 0 else '#252535'
            row = ctk.CTkFrame(self.rows_frame, fg_color=bg_base, height=35, cursor="hand2")
            row.pack(fill='x', pady=1)

            pid = prod['id']
            self._product_rows[pid] = {'frame': row, 'bg': bg_base}

            datos = [
                prod['codigo'], prod['nombre'], prod.get('categoria_nombre', '-'),
                f"${prod['precio_costo']:.2f}", f"${prod['precio_venta']:.2f}",
                str(prod['stock']), prod['unidad']
            ]

            for val, w in zip(datos, col_widths):
                color_txt = '#FF6B6B' if val == str(prod['stock']) and prod['stock'] <= prod.get('stock_minimo', 0) else 'white'
                lbl = ctk.CTkLabel(row, text=val, width=w, text_color=color_txt)
                lbl.pack(side='left', padx=2)
                lbl.bind('<Button-1>', lambda e, p=pid: self._seleccionar(p))
            
            row.bind('<Button-1>', lambda e, p=pid: self._seleccionar(p))

        self._actualizar_alerta()

    def _seleccionar(self, producto_id):
        for pid, data in self._product_rows.items():
            data['frame'].configure(fg_color=data['bg'])

        self.selected_id = producto_id

        if producto_id in self._product_rows:
            self._product_rows[producto_id]['frame'].configure(fg_color=("#3a7ebf", "#1f538d"))

    def _eliminar_seleccionado(self):
        if not self.selected_id:
            return
        try:
            producto_model.eliminar(self.selected_id)
            self.selected_id = None
            self._cargar_productos()
        except Exception as e:
            print(f"Error al eliminar: {e}")

    def _buscar(self):
        termino = self.search_var.get().strip()
        self._cargar_productos(termino if termino else None)

    def _actualizar_alerta(self):
        stock_bajo = producto_model.obtener_stock_bajo()
        if stock_bajo:
            nombres = ', '.join(p['nombre'] for p in stock_bajo[:3])
            self.alert_label.configure(
                text=f'⚠️ Stock bajo: {nombres}{" y más..." if len(stock_bajo)>3 else ""}'
            )
        else:
            self.alert_label.configure(text='')

    def _abrir_formulario_nuevo(self):
        self._abrir_formulario(None)

    def _editar_seleccionado(self):
        if self.selected_id:
            self._abrir_formulario(self.selected_id)

    def _abrir_formulario(self, producto_id):
        dialog = ctk.CTkToplevel(self.parent)
        dialog.title('Nuevo Producto' if not producto_id else 'Editar Producto')
        dialog.geometry('500x600')  
        dialog.grab_set()  

        prod = producto_model.obtener_por_id(producto_id) if producto_id else {}

        campos = [
            ('Código *',       'codigo',       prod.get('codigo', '')),
            ('Nombre *',       'nombre',       prod.get('nombre', '')),
            ('Descripción',    'descripcion',  prod.get('descripcion', '')),
            ('Precio Costo *', 'precio_costo', prod.get('precio_costo', '0.00')),
            ('Precio Venta *', 'precio_venta', prod.get('precio_venta', '0.00')),
            ('Stock *',        'stock',        prod.get('stock', '0')),
            ('Stock Mínimo',   'stock_minimo', prod.get('stock_minimo', '5')),
            ('Unidad',         'unidad',       prod.get('unidad', 'pieza')),
        ]

        scroll_frame = ctk.CTkScrollableFrame(dialog, fg_color="transparent")
        scroll_frame.pack(fill='both', expand=True, padx=10, pady=10)

        entries = {}
        for label, key, default in campos:
            ctk.CTkLabel(scroll_frame, text=label, anchor='w').pack(fill='x', padx=10, pady=(8,0))
            entry = ctk.CTkEntry(scroll_frame)
            
            valor_seguro = str(default) if default is not None else ""
            entry.insert(0, valor_seguro)
            
            entry.pack(fill='x', padx=10, pady=2)
            entries[key] = entry

        def guardar():
            try:
                if producto_id:
                    producto_model.actualizar(
                        producto_id,
                        entries['nombre'].get(),
                        entries['descripcion'].get(),
                        1,  
                        float(entries['precio_costo'].get()),
                        float(entries['precio_venta'].get()),
                        int(entries['stock'].get()),
                        int(entries['stock_minimo'].get()),
                        entries['unidad'].get()
                    )
                else:
                    producto_model.crear(
                        entries['codigo'].get(),
                        entries['nombre'].get(),
                        entries['descripcion'].get(),
                        1, 
                        float(entries['precio_costo'].get()),
                        float(entries['precio_venta'].get()),
                        int(entries['stock'].get())
                    )
                dialog.destroy()
                self._cargar_productos()
            except ValueError:
                ctk.CTkLabel(dialog, text='Error: Verifica que los precios y stock sean números',
                             text_color='red').pack(side='bottom', pady=5)
            except Exception as e:
                ctk.CTkLabel(dialog, text=f'Error: {e}',
                             text_color='red').pack(side='bottom', pady=5)

        ctk.CTkButton(dialog, text=' Guardar', command=guardar).pack(pady=15)


# ==============================================================================
# VISTA DE HISTORIAL DE VENTAS
# ==============================================================================
class HistorialView:
    """Vista del historial de ventas con búsqueda"""

    def __init__(self, parent):
        self.parent = parent
        self.selected_id = None
        self._venta_rows = {} # Diccionario para rastrear colores y widgets
        self._build()
        self._cargar_ventas()

    def _build(self):
        top = ctk.CTkFrame(self.parent)
        top.pack(fill='x', padx=5, pady=5)

        ctk.CTkLabel(top, text='Historial de Ventas',
                     font=ctk.CTkFont(size=20, weight='bold')).pack(side='left', padx=10)

        self.folio_var = ctk.StringVar()
        entry = ctk.CTkEntry(top, textvariable=self.folio_var,
                             placeholder_text='Buscar por folio...', width=200)
        entry.pack(side='left', padx=10)
        entry.bind('<KeyRelease>', lambda e: self._buscar())

        ctk.CTkButton(top, text='Cancelar Seleccionada',
                      command=self._cancelar, fg_color='#D32F2F').pack(side='right', padx=5)

        self.lista = ctk.CTkScrollableFrame(self.parent)
        self.lista.pack(fill='both', expand=True, padx=5)

    def _cargar_ventas(self, ventas=None):
        for w in self.lista.winfo_children():
            w.destroy()
            
        self._venta_rows = {} 

        if ventas is None:
            ventas = venta_model.obtener_todas()
            
        cols  = ['Folio', 'Cliente', 'Empleado', 'Total', 'Pago', 'Estado', 'Fecha']
        widths = [120, 150, 160, 90, 90, 90, 140]

        h_row = ctk.CTkFrame(self.lista, fg_color='#1A237E')
        h_row.pack(fill='x', pady=(0,2))
        for c, w in zip(cols, widths):
            ctk.CTkLabel(h_row, text=c, width=w,
                         text_color='white', font=ctk.CTkFont(weight='bold')).pack(side='left', padx=2)

        for i, v in enumerate(ventas):
            color_bg = '#1E1E2E' if i%2==0 else '#252535'
            estado_color = '#66BB6A' if v['estado']=='completada' else '#EF5350'
            
            row = ctk.CTkFrame(self.lista, fg_color=color_bg, cursor="hand2")
            row.pack(fill='x', pady=1)

            vid = v['id']
            self._venta_rows[vid] = {'frame': row, 'bg': color_bg}

            vals = [
                v['folio'],
                v['cliente'],
                v.get('usuario_nombre', '-') or '-',
                f"${v['total']:.2f}",
                v['metodo_pago'],
                v['estado'],
                str(v['created_at'])[:19]
            ]
                    
            for val, w in zip(vals, widths):
                tc = estado_color if val == v['estado'] else 'white'
                lbl = ctk.CTkLabel(row, text=val, width=w, text_color=tc)
                lbl.pack(side='left', padx=2)
                lbl.bind('<Button-1>', lambda e, vid=vid: self._seleccionar(vid))

            row.bind('<Button-1>', lambda e, vid=vid: self._seleccionar(vid))

    def _seleccionar(self, venta_id):
        for vid, data in self._venta_rows.items():
            data['frame'].configure(fg_color=data['bg'])

        self.selected_id = venta_id

        if venta_id in self._venta_rows:
            self._venta_rows[venta_id]['frame'].configure(fg_color=("#3a7ebf", "#1f538d"))

    def _buscar(self):
        folio = self.folio_var.get().strip()
        if folio:
            ventas = venta_model.buscar_por_folio(folio)
            self._cargar_ventas(ventas)
        else:
            self._cargar_ventas(None)

    def _cancelar(self):
        if self.selected_id:
            venta_model.cancelar_venta(self.selected_id)
            self.selected_id = None
            self._buscar()