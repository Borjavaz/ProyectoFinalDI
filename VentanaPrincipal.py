import gi

gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Pango
from conexionBD.ConexionBD import ConexionBD

class VentanaPrincipal(Gtk.Window):
    """
    Fiestra principal da aplicación de xestión de inventario.
    Amosa unha árbore de datos (TreeView) e as opcións principais.
    """

    def __init__(self):
        super().__init__(title="Xestión de Inventario - Informática")
        self.set_default_size(800, 500)
        self.set_border_width(10)
        self.db = ConexionBD()

        # Contedor principal
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(vbox)

        # --- Título e Cabeceira ---
        label_titulo = Gtk.Label(label="<b>Panel de Control de Produtos</b>", use_markup=True)
        label_titulo.set_halign(Gtk.Align.START)
        vbox.pack_start(label_titulo, False, False, 0)

        # --- Táboa de Datos (TreeView) ---
        self.modelo = Gtk.ListStore(int, str, float, int, str)  # ID, Nome, Prezo, Stock, Categoría
        self.actualizar_taboa()

        self.treeview = Gtk.TreeView(model=self.modelo)
        for i, titulo in enumerate(["ID", "Produto", "Prezo (€)", "Stock", "Categoría"]):
            renderer = Gtk.CellRendererText()
            columna = Gtk.TreeViewColumn(titulo, renderer, text=i)
            columna.set_sort_column_id(i)
            self.treeview.append_column(columna)

        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        scroll.add(self.treeview)
        vbox.pack_start(scroll, True, True, 0)

        # --- Botonera CRUD ---
        hbox_botones = Gtk.ButtonBox(spacing=10, layout_style=Gtk.ButtonBoxStyle.START)

        btn_novo = Gtk.Button(label="Engadir Novo")
        btn_novo.connect("clicked", self.on_btn_novo_clicked)

        self.btn_editar = Gtk.Button(label="Editar Seleccionado")
        self.btn_editar.connect("clicked", self.on_btn_editar_clicked)

        btn_eliminar = Gtk.Button(label="Eliminar")
        btn_eliminar.connect("clicked", self.on_btn_eliminar_clicked)

        hbox_botones.add(btn_novo)
        hbox_botones.add(self.btn_editar)
        hbox_botones.add(btn_eliminar)
        vbox.pack_start(hbox_botones, False, False, 0)

    def actualizar_taboa(self):
        """Limpa e volve cargar os datos dende a BD."""
        self.modelo.clear()
        produtos = self.db.obter_datos("SELECT id_produto, nome, prezo_unitario, stock, categoria FROM produtos")
        for p in produtos:
            self.modelo.append(list(p))

    def on_btn_novo_clicked(self, widget):
        """Abre o formulario para crear un novo produto."""
        dialogo = FormularioProduto(self)
        res = dialogo.run()
        if res == Gtk.ResponseType.OK:
            self.actualizar_taboa()
        dialogo.destroy()

    def on_btn_eliminar_clicked(self, widget):
        """Borra o rexistro seleccionado previa confirmación."""
        seleccion = self.treeview.get_selection()
        modelo, iterador = seleccion.get_selected()
        if iterador:
            id_prod = modelo[iterador][0]
            confirmar = Gtk.MessageDialog(
                transient_for=self,
                flags=0,
                message_type=Gtk.MessageType.QUESTION,
                buttons=Gtk.ButtonsType.YES_NO,
                text="Confirmar eliminación"
            )
            confirmar.format_secondary_text(f"¿Estás seguro de que queres eliminar o produto ID {id_prod}?")
            resposta = confirmar.run()
            if resposta == Gtk.ResponseType.YES:
                self.db.executar_consulta("DELETE FROM produtos WHERE id_produto=?", (id_prod,))
                self.actualizar_taboa()
            confirmar.destroy()

    def on_btn_editar_clicked(self, widget):
        """Abre o formulario con datos cargados para editar."""
        seleccion = self.treeview.get_selection()
        modelo, iterador = seleccion.get_selected()
        if iterador:
            datos = list(modelo[iterador])
            dialogo = FormularioProduto(self, datos)
            if dialogo.run() == Gtk.ResponseType.OK:
                self.actualizar_taboa()
            dialogo.destroy()


class FormularioProduto(Gtk.Dialog):
    """
    Segunda fiestra: Formulario para entrada de datos.
    Utiliza Entry, ComboBox e CheckButtons.
    """

    def __init__(self, parent, datos_edit=None):
        super().__init__(title="Detalles do Produto", transient_for=parent, flags=0)
        self.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, Gtk.STOCK_SAVE, Gtk.ResponseType.OK)
        self.db = ConexionBD()
        self.id_edit = datos_edit[0] if datos_edit else None

        box = self.get_content_area()
        grid = Gtk.Grid(column_spacing=10, row_spacing=10, margin=15)
        box.add(grid)

        # Widgets
        self.txt_nome = Gtk.Entry(placeholder_text="Nome do produto")
        self.txt_prezo = Gtk.Entry(placeholder_text="0.00")
        self.spin_stock = Gtk.SpinButton(adjustment=Gtk.Adjustment(0, 0, 9999, 1, 10, 0))

        self.combo_cat = Gtk.ComboBoxText()
        for cat in ["Periférico", "Compoñente", "Portátil", "Sobremesa"]:
            self.combo_cat.append_text(cat)
        self.combo_cat.set_active(0)

        # Colocación
        grid.attach(Gtk.Label(label="Nome:"), 0, 0, 1, 1)
        grid.attach(self.txt_nome, 1, 0, 1, 1)
        grid.attach(Gtk.Label(label="Categoría:"), 0, 1, 1, 1)
        grid.attach(self.combo_cat, 1, 1, 1, 1)
        grid.attach(Gtk.Label(label="Prezo:"), 0, 2, 1, 1)
        grid.attach(self.txt_prezo, 1, 2, 1, 1)
        grid.attach(Gtk.Label(label="Stock dispoñible:"), 0, 3, 1, 1)
        grid.attach(self.spin_stock, 1, 3, 1, 1)

        if datos_edit:
            self.txt_nome.set_text(datos_edit[1])
            self.txt_prezo.set_text(str(datos_edit[2]))
            self.spin_stock.set_value(datos_edit[3])

        self.connect("response", self.ao_gardar)
        self.show_all()

    def ao_gardar(self, dialogo, resposta):
        """Valida e garda os datos na BD."""
        if resposta == Gtk.ResponseType.OK:
            nome = self.txt_nome.get_text()
            prezo = self.txt_prezo.get_text()
            stock = self.spin_stock.get_value_as_int()
            cat = self.combo_cat.get_active_text()

            if not nome or not prezo:
                print("Erro: Campos obrigatorios baleiros.")
                self.set_response_sensitive(Gtk.ResponseType.OK, False)  # Exemplo de prevención de erro
                return

            if self.id_edit:
                query = "UPDATE produtos SET nome=?, prezo_unitario=?, stock=?, categoria=? WHERE id_produto=?"
                self.db.executar_consulta(query, (nome, float(prezo), stock, cat, self.id_edit))
            else:
                query = "INSERT INTO produtos (nome, prezo_unitario, stock, categoria) VALUES (?,?,?,?)"
                self.db.executar_consulta(query, (nome, float(prezo), stock, cat))


if __name__ == "__main__":
    win = VentanaPrincipal()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()