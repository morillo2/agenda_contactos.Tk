import tkinter as tk
from tkinter import ttk, messagebox
from uuid import UUID


class AppWindow(tk.Tk):
    def __init__(self, grupo_service, contacto_service):
        super().__init__()
        self.title("Agenda de Contactos")
        self.geometry("1000x520")

        self._grupo_service = grupo_service
        self._contacto_service = contacto_service
        self._grupo_editando = None
        self._contacto_editando = None
        self._filtro_grupo = None
        self._grupos_combo = []

        self._crear_panel_grupos()
        self._crear_panel_contactos()
        self._refrescar_grupos()
        self._refrescar_contactos()

    def _crear_tabla(self, padre, columnas):
        marco = ttk.Frame(padre)
        tree = ttk.Treeview(marco, columns=[c for c, _ in columnas],
                            show="headings")
        for col, titulo in columnas:
            tree.heading(col, text=titulo)
        scroll = ttk.Scrollbar(marco, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return marco, tree

    def _crear_panel_grupos(self):
        marco = ttk.LabelFrame(self, text="Grupos")
        marco.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        marco.columnconfigure(1, weight=1)
        marco.rowconfigure(2, weight=1)

        ttk.Label(marco, text="Nombre:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_grupo = ttk.Entry(marco)
        self.entry_grupo.grid(row=0, column=1, sticky="ew", padx=5)

        botones = ttk.Frame(marco)
        botones.grid(row=1, column=0, columnspan=2, pady=5)
        ttk.Button(botones, text="Guardar",
                   command=self._guardar_grupo).pack(side="left", padx=3)
        ttk.Button(botones, text="Eliminar",
                   command=self._eliminar_grupo).pack(side="left", padx=3)
        ttk.Button(botones, text="Limpiar",
                   command=self._limpiar_grupo).pack(side="left", padx=3)

        tabla, self.tree_grupos = self._crear_tabla(
            marco, [("nombre", "Nombre")])
        tabla.grid(row=2, column=0, columnspan=2, sticky="nsew",
                   padx=5, pady=5)
        self.tree_grupos.bind("<<TreeviewSelect>>", self._seleccionar_grupo)

    def _crear_panel_contactos(self):
        marco = ttk.LabelFrame(self, text="Contactos")
        marco.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        marco.columnconfigure(1, weight=1)
        marco.rowconfigure(5, weight=1)

        ttk.Label(marco, text="Nombre:").grid(row=0, column=0, padx=5, pady=3)
        self.entry_nombre = ttk.Entry(marco)
        self.entry_nombre.grid(row=0, column=1, sticky="ew", padx=5)

        ttk.Label(marco, text="Telefono:").grid(row=1, column=0, padx=5, pady=3)
        self.entry_telefono = ttk.Entry(marco)
        self.entry_telefono.grid(row=1, column=1, sticky="ew", padx=5)

        ttk.Label(marco, text="Grupo:").grid(row=2, column=0, padx=5, pady=3)
        self.combo_grupo = ttk.Combobox(marco, state="readonly")
        self.combo_grupo.grid(row=2, column=1, sticky="ew", padx=5)

        botones = ttk.Frame(marco)
        botones.grid(row=3, column=0, columnspan=2, pady=5)
        ttk.Button(botones, text="Guardar",
                   command=self._guardar_contacto).pack(side="left", padx=3)
        ttk.Button(botones, text="Eliminar",
                   command=self._eliminar_contacto).pack(side="left", padx=3)
        ttk.Button(botones, text="Limpiar",
                   command=self._limpiar_contacto).pack(side="left", padx=3)

        busqueda = ttk.Frame(marco)
        busqueda.grid(row=4, column=0, columnspan=2, sticky="ew", padx=5)
        self.entry_buscar = ttk.Entry(busqueda)
        self.entry_buscar.pack(side="left", fill="x", expand=True)
        ttk.Button(busqueda, text="Buscar",
                   command=self._buscar).pack(side="left", padx=3)
        ttk.Button(busqueda, text="Mostrar todos",
                   command=self._mostrar_todos).pack(side="left")

        tabla, self.tree_contactos = self._crear_tabla(
            marco, [("nombre", "Nombre"), ("telefono", "Telefono"),
                    ("grupo", "Grupo")])
        tabla.grid(row=5, column=0, columnspan=2, sticky="nsew",
                   padx=5, pady=5)
        self.tree_contactos.bind("<<TreeviewSelect>>",
                                 self._seleccionar_contacto)

    def _refrescar_grupos(self):
        self._grupos_combo = self._grupo_service.listar()
        self.tree_grupos.delete(*self.tree_grupos.get_children())
        for g in self._grupos_combo:
            self.tree_grupos.insert("", "end", iid=str(g.uuid),
                                    values=(g.nombre,))
        self.combo_grupo["values"] = [g.nombre for g in self._grupos_combo]

    def _refrescar_contactos(self):
        if self._filtro_grupo:
            lista = self._contacto_service.listar_por_grupo(self._filtro_grupo)
        else:
            lista = self._contacto_service.listar()
        self._mostrar_contactos(lista)

    def _mostrar_contactos(self, lista):
        nombres = {g.uuid: g.nombre for g in self._grupo_service.listar()}
        self.tree_contactos.delete(*self.tree_contactos.get_children())
        for c in lista:
            self.tree_contactos.insert(
                "", "end", iid=str(c.uuid),
                values=(c.nombre, c.telefono, nombres.get(c.grupo_uuid, "")))
            
    def _guardar_grupo(self):
        nombre = self.entry_grupo.get()
        try:
            if self._grupo_editando:
                self._grupo_service.actualizar(self._grupo_editando, nombre)
            else:
                self._grupo_service.crear(nombre)
        except ValueError as error:
            messagebox.showwarning("Datos invalidos", str(error))
            return
        self._refrescar_grupos()
        self._limpiar_grupo()

    def _eliminar_grupo(self):
        seleccion = self.tree_grupos.selection()
        if not seleccion:
            messagebox.showinfo("Aviso", "Selecciona un grupo primero")
            return
        uuid = UUID(seleccion[0])
        if not messagebox.askyesno(
               "Confirmar",
               "Se eliminarA el grupo y todos sus contactos. ¿Quieres continuar?"):
            return
        try:
            self._grupo_service.eliminar(uuid)
        except ValueError as error:
            messagebox.showwarning("Error", str(error))
            return
        self._refrescar_grupos()
        self._limpiar_grupo()
        self._limpiar_contacto()

    def _seleccionar_grupo(self, _evento=None):
        seleccion = self.tree_grupos.selection()
        if not seleccion:
            return
        uuid = UUID(seleccion[0])
        grupo = self._grupo_service.obtener(uuid)
        if grupo is None:
            return
        self._grupo_editando = uuid
        self.entry_grupo.delete(0, "end")
        self.entry_grupo.insert(0, grupo.nombre)
        self._filtro_grupo = uuid
        self._refrescar_contactos()

    def _limpiar_grupo(self):
        self._grupo_editando = None
        self._filtro_grupo = None
        self.entry_grupo.delete(0, "end")
        self.tree_grupos.selection_remove(self.tree_grupos.selection())
        self._refrescar_contactos()

    def _guardar_contacto(self):
        indice = self.combo_grupo.current()
        if indice < 0:
            messagebox.showwarning("Datos invalidos", "Elige un grupo")
            return
        grupo_uuid = self._grupos_combo[indice].uuid
        nombre = self.entry_nombre.get()
        telefono = self.entry_telefono.get()
        try:
            if self._contacto_editando:
                self._contacto_service.actualizar(
                    self._contacto_editando, nombre, telefono, grupo_uuid)
            else:
                self._contacto_service.crear(nombre, telefono, grupo_uuid)
        except ValueError as error:
            messagebox.showwarning("Datos invalidos", str(error))
            return
        self._limpiar_contacto()
        self._refrescar_contactos()

    def _eliminar_contacto(self):
        seleccion = self.tree_contactos.selection()
        if not seleccion:
            messagebox.showinfo("Aviso", "Selecciona un contacto primero")
            return
        try:
            self._contacto_service.eliminar(UUID(seleccion[0]))
        except ValueError as error:
            messagebox.showwarning("Error", str(error))
            return
        self._limpiar_contacto()
        self._refrescar_contactos()
        
            
    def _seleccionar_contacto(self, _evento=None):
        seleccion = self.tree_contactos.selection()
        if not seleccion:
            return
        uuid = UUID(seleccion[0])
        contacto = self._contacto_service.obtener(uuid)
        if contacto is None:
            return
        self._contacto_editando = uuid
        self.entry_nombre.delete(0, "end")
        self.entry_nombre.insert(0, contacto.nombre)
        self.entry_telefono.delete(0, "end")
        self.entry_telefono.insert(0, contacto.telefono)
        for i, g in enumerate(self._grupos_combo):
            if g.uuid == contacto.grupo_uuid:
                self.combo_grupo.current(i)
                break

    def _limpiar_contacto(self):
        self._contacto_editando = None
        self.entry_nombre.delete(0, "end")
        self.entry_telefono.delete(0, "end")
        self.combo_grupo.set("")
        self.tree_contactos.selection_remove(self.tree_contactos.selection())

    def _buscar(self):
        try:
            resultados = self._contacto_service.buscar(self.entry_buscar.get())
        except ValueError as error:
            messagebox.showinfo("Búsqueda", str(error))
            return
        self._mostrar_contactos(resultados)

    def _mostrar_todos(self):
        self.entry_buscar.delete(0, "end")
        self._limpiar_grupo()