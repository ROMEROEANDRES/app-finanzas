# main.py
import os
# Establecer variables de entorno para Kivy antes de importar cualquier otro módulo de Kivy
# Esto previene problemas con la configuración de la ventana en algunos sistemas
os.environ['KIVY_EXIT_ON_ESCAPE'] = '0'

from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.properties import StringProperty, ListProperty, ObjectProperty, NumericProperty
from datetime import datetime, timedelta
import json
from collections import defaultdict
import locale

# --- Configuración Regional ---
try:
    locale.setlocale(locale.LC_ALL, 'es_CO.UTF-8')
except locale.Error:
    try:
        locale.setlocale(locale.LC_ALL, 'Spanish_Colombia')
    except locale.Error:
        print("Advertencia: No se pudo configurar el locale colombiano.")

# --- Lógica de la Aplicación (Adaptada del script original) ---
class FinanzasLogic:
    def __init__(self):
        self.archivo_datos = "finanzas_personales_v9.json"
        self.datos = self.cargar_datos()
        self.inicializar_datos()

    def inicializar_datos(self):
        self.datos.setdefault('categorias', {'Alimentación': {'Desayuno': {'limite': 200000}, 'Almuerzo': {'limite': 400000}, 'Cena': {'limite': 300000}}})
        self.datos.setdefault('fuentes_ahorro', ['Salario'])
        self.datos.setdefault('ahorros', [])
        self.datos.setdefault('gastos', [])
        self.datos.setdefault('presupuestos_mensuales', {})
        self.datos.setdefault('meses_cerrados', [])
        self.datos.setdefault('prestamos', [])
        self.datos.setdefault('deudas', [])

    def cargar_datos(self):
        if os.path.exists(self.archivo_datos):
            try:
                with open(self.archivo_datos, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}

    def guardar_datos(self):
        try:
            with open(self.archivo_datos, 'w', encoding='utf-8') as f:
                json.dump(self.datos, f, ensure_ascii=False, indent=4)
        except IOError as e:
            print(f"Error al guardar datos: {e}")

    def formatear_moneda(self, monto):
        if monto is None:
            monto = 0
        return f"${int(monto):,}".replace(',', '.')

    def guardar_gasto(self, fecha, hora, categoria, subcategoria, descripcion, monto):
        if not all([fecha, hora, categoria, descripcion, monto]):
            return "Por favor complete todos los campos."
        try:
            monto_float = float(str(monto).replace('.', ''))
            gasto = {
                'id': datetime.now().isoformat() + "_gasto", 'fecha': fecha, 'hora': hora,
                'categoria': categoria, 'subcategoria': subcategoria, 'descripcion': descripcion,
                'monto': monto_float, 'timestamp': datetime.now().isoformat()
            }
            self.datos['gastos'].append(gasto)
            self.guardar_datos()
            return f"Gasto de {self.formatear_moneda(monto_float)} registrado."
        except ValueError:
            return "El monto debe ser un número válido."

    def guardar_ahorro(self, fecha, hora, fuente, descripcion, monto):
        if not all([fecha, hora, fuente, descripcion, monto]):
            return "Complete todos los campos."
        try:
            monto_float = float(str(monto).replace('.', ''))
            ahorro = {
                'id': datetime.now().isoformat() + "_ahorro", 'fecha': fecha, 'hora': hora,
                'fuente': fuente, 'descripcion': descripcion, 'monto': monto_float,
                'timestamp': datetime.now().isoformat()
            }
            self.datos['ahorros'].append(ahorro)
            self.guardar_datos()
            return f"Ingreso de {self.formatear_moneda(monto_float)} guardado."
        except ValueError:
            return "El monto debe ser un número válido."

    def get_total_ahorrado(self):
        return sum(a.get('monto', 0) for a in self.datos.get('ahorros', []))

    def get_gastos_recientes(self, limit=10):
        gastos = sorted(self.datos.get('gastos', []), key=lambda x: x['timestamp'], reverse=True)
        return gastos[:limit]
        
    def get_ahorros_recientes(self, limit=20):
        ahorros = sorted(self.datos.get('ahorros', []), key=lambda x: x['timestamp'], reverse=True)
        return ahorros[:limit]

    def get_prestamos(self):
        return sorted(self.datos.get('prestamos', []), key=lambda x: x['fecha'], reverse=True)

    def get_deudas(self):
        return sorted(self.datos.get('deudas', []), key=lambda x: x['fecha'], reverse=True)

# --- Definición de la Interfaz Gráfica con Kivy Builder ---
KV = '''
#:import Factory kivy.factory.Factory

<CustomPopup@Popup>:
    size_hint: .8, .4
    title: 'Información'
    auto_dismiss: True
    BoxLayout:
        orientation: 'vertical'
        padding: '10dp'
        spacing: '10dp'
        Label:
            id: popup_label
            text: ''
            size_hint_y: 0.8
        Button:
            text: 'Cerrar'
            size_hint_y: 0.2
            on_release: root.dismiss()

<NavButton@Button>:
    size_hint_y: None
    height: '48dp'
    background_color: 0.2, 0.6, 0.8, 1

<BaseScreen>:
    BoxLayout:
        orientation: 'vertical'
        # Barra de Título (Opcional, se puede quitar si se prefiere un look más nativo)
        BoxLayout:
            size_hint_y: None
            height: '56dp'
            canvas.before:
                Color:
                    rgba: 0.2, 0.6, 0.8, 1
                Rectangle:
                    pos: self.pos
                    size: self.size
            Label:
                text: root.title
                bold: True
                font_size: '20sp'

        # Contenido Principal de la Pantalla
        ScreenManager:
            id: screen_manager
            DashboardScreen:
                name: 'dashboard'
                title: '📊 Panel Principal'
            GastosScreen:
                name: 'gastos'
                title: '➕ Nuevo Gasto'
            AhorrosScreen:
                name: 'ahorros'
                title: '💰 Ahorros'
            PrestamosScreen:
                name: 'prestamos'
                title: '💸 Préstamos'
            DeudasScreen:
                name: 'deudas'
                title: '💳 Deudas'

        # Barra de Navegación Inferior
        BoxLayout:
            size_hint_y: None
            height: '56dp'
            NavButton:
                text: 'Panel'
                on_release: screen_manager.current = 'dashboard'
            NavButton:
                text: 'Gasto'
                on_release: screen_manager.current = 'gastos'
            NavButton:
                text: 'Ahorro'
                on_release: screen_manager.current = 'ahorros'
            NavButton:
                text: 'Préstamos'
                on_release: screen_manager.current = 'prestamos'
            NavButton:
                text: 'Deudas'
                on_release: screen_manager.current = 'deudas'

# --- Pantallas de la Aplicación ---

<DashboardScreen(Screen)>:
    BoxLayout:
        orientation: 'vertical'
        padding: '10dp'
        spacing: '10dp'
        Label:
            text: 'Resumen del Mes'
            font_size: '24sp'
            size_hint_y: None
            height: '40dp'
        Label:
            id: total_ahorrado_label
            text: 'Total Ahorrado: $0'
            font_size: '18sp'
        Label:
            text: 'Próximamente más estadísticas aquí...'
            font_size: '16sp'

<GastosScreen(Screen)>:
    ScrollView:
        BoxLayout:
            orientation: 'vertical'
            padding: '10dp'
            spacing: '10dp'
            size_hint_y: None
            height: self.minimum_height

            Label:
                text: 'Registrar Nuevo Gasto'
                font_size: '24sp'
                size_hint_y: None
                height: '40dp'
            
            TextInput:
                id: gasto_desc
                hint_text: 'Descripción (Ej: Almuerzo en restaurante)'
                size_hint_y: None
                height: '48dp'
            TextInput:
                id: gasto_monto
                hint_text: 'Monto (Ej: 15000)'
                input_filter: 'float'
                size_hint_y: None
                height: '48dp'
            Spinner:
                id: gasto_categoria
                text: 'Seleccione Categoría'
                values: app.get_categorias()
                size_hint_y: None
                height: '48dp'
            
            Button:
                text: 'Guardar Gasto'
                size_hint_y: None
                height: '48dp'
                on_release: app.guardar_gasto()

            Label:
                text: 'Gastos Recientes'
                font_size: '20sp'
                size_hint_y: None
                height: '30dp'
                padding_y: '10dp'

            BoxLayout:
                id: gastos_recientes_lista
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height

<AhorrosScreen(Screen)>:
    ScrollView:
        BoxLayout:
            orientation: 'vertical'
            padding: '10dp'
            spacing: '10dp'
            size_hint_y: None
            height: self.minimum_height

            Label:
                text: 'Registrar Nuevo Ingreso/Ahorro'
                font_size: '24sp'
                size_hint_y: None
                height: '40dp'
            
            TextInput:
                id: ahorro_desc
                hint_text: 'Descripción (Ej: Salario Quincena)'
                size_hint_y: None
                height: '48dp'
            TextInput:
                id: ahorro_monto
                hint_text: 'Monto (Ej: 1000000)'
                input_filter: 'float'
                size_hint_y: None
                height: '48dp'
            Spinner:
                id: ahorro_fuente
                text: 'Seleccione Fuente'
                values: app.get_fuentes_ahorro()
                size_hint_y: None
                height: '48dp'
            
            Button:
                text: 'Guardar Ingreso'
                size_hint_y: None
                height: '48dp'
                on_release: app.guardar_ahorro()

            Label:
                text: 'Ingresos/Egresos Recientes'
                font_size: '20sp'
                size_hint_y: None
                height: '30dp'
                padding_y: '10dp'

            BoxLayout:
                id: ahorros_recientes_lista
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height

<PrestamosScreen(Screen)>:
    BoxLayout:
        orientation: 'vertical'
        padding: '10dp'
        Label:
            text: 'Gestión de Préstamos (Próximamente)'
            font_size: '20sp'
        ScrollView:
            BoxLayout:
                id: prestamos_lista
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height

<DeudasScreen(Screen)>:
    BoxLayout:
        orientation: 'vertical'
        padding: '10dp'
        Label:
            text: 'Gestión de Deudas (Próximamente)'
            font_size: '20sp'
        ScrollView:
            BoxLayout:
                id: deudas_lista
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height

'''

# --- Pantallas (Clases de Python) ---

class BaseScreen(Screen):
    title = StringProperty('')

class DashboardScreen(BaseScreen):
    pass

class GastosScreen(BaseScreen):
    pass

class AhorrosScreen(BaseScreen):
    pass

class PrestamosScreen(BaseScreen):
    pass

class DeudasScreen(BaseScreen):
    pass

# --- Aplicación Principal ---
class FinanzasApp(App):
    def build(self):
        self.logic = FinanzasLogic()
        self.sm = Builder.load_string(KV)
        return self.sm

    def on_start(self):
        self.actualizar_dashboard()
        self.actualizar_gastos_recientes()
        self.actualizar_ahorros_recientes()
        self.actualizar_prestamos()
        self.actualizar_deudas()

    def show_popup(self, message):
        popup = Factory.CustomPopup()
        popup.ids.popup_label.text = message
        popup.open()

    def get_categorias(self):
        return sorted(self.logic.datos['categorias'].keys())

    def get_fuentes_ahorro(self):
        return sorted(self.logic.datos['fuentes_ahorro'])

    def guardar_gasto(self):
        gastos_screen = self.sm.get_screen('gastos')
        desc = gastos_screen.ids.gasto_desc.text
        monto = gastos_screen.ids.gasto_monto.text
        categoria = gastos_screen.ids.gasto_categoria.text

        if categoria == 'Seleccione Categoría':
            self.show_popup("Debe seleccionar una categoría.")
            return

        now = datetime.now()
        fecha = now.strftime("%d/%m/%Y")
        hora = now.strftime("%H:%M")
        
        # Asumimos una subcategoría genérica por simplicidad en la UI móvil
        subcategoria = list(self.logic.datos['categorias'].get(categoria, {}).keys())
        subcategoria = subcategoria[0] if subcategoria else ""

        message = self.logic.guardar_gasto(fecha, hora, categoria, subcategoria, desc, monto)
        self.show_popup(message)
        
        # Limpiar campos y actualizar
        gastos_screen.ids.gasto_desc.text = ""
        gastos_screen.ids.gasto_monto.text = ""
        self.actualizar_gastos_recientes()
        self.actualizar_dashboard()

    def guardar_ahorro(self):
        ahorros_screen = self.sm.get_screen('ahorros')
        desc = ahorros_screen.ids.ahorro_desc.text
        monto = ahorros_screen.ids.ahorro_monto.text
        fuente = ahorros_screen.ids.ahorro_fuente.text

        if fuente == 'Seleccione Fuente':
            self.show_popup("Debe seleccionar una fuente.")
            return

        now = datetime.now()
        fecha = now.strftime("%d/%m/%Y")
        hora = now.strftime("%H:%M")

        message = self.logic.guardar_ahorro(fecha, hora, fuente, desc, monto)
        self.show_popup(message)

        # Limpiar campos y actualizar
        ahorros_screen.ids.ahorro_desc.text = ""
        ahorros_screen.ids.ahorro_monto.text = ""
        self.actualizar_ahorros_recientes()
        self.actualizar_dashboard()

    def actualizar_dashboard(self):
        dashboard_screen = self.sm.get_screen('dashboard')
        total_ahorrado = self.logic.get_total_ahorrado()
        dashboard_screen.ids.total_ahorrado_label.text = f"Total Ahorrado: {self.logic.formatear_moneda(total_ahorrado)}"

    def actualizar_gastos_recientes(self):
        gastos_screen = self.sm.get_screen('gastos')
        lista = gastos_screen.ids.gastos_recientes_lista
        lista.clear_widgets()
        recientes = self.logic.get_gastos_recientes()
        for gasto in recientes:
            texto = f"{gasto['fecha']} - {gasto['descripcion']}: {self.logic.formatear_moneda(gasto['monto'])}"
            lista.add_widget(Label(text=texto, size_hint_y=None, height='30dp'))

    def actualizar_ahorros_recientes(self):
        ahorros_screen = self.sm.get_screen('ahorros')
        lista = ahorros_screen.ids.ahorros_recientes_lista
        lista.clear_widgets()
        recientes = self.logic.get_ahorros_recientes()
        for ahorro in recientes:
            color = (0.1, 0.8, 0.1, 1) if ahorro['monto'] >= 0 else (0.9, 0.2, 0.2, 1)
            texto = f"{ahorro['fecha']} - {ahorro['descripcion']}: {self.logic.formatear_moneda(ahorro['monto'])}"
            lista.add_widget(Label(text=texto, color=color, size_hint_y=None, height='30dp'))

    def actualizar_prestamos(self):
        prestamos_screen = self.sm.get_screen('prestamos')
        lista = prestamos_screen.ids.prestamos_lista
        lista.clear_widgets()
        prestamos = self.logic.get_prestamos()
        for p in prestamos:
            texto = f"{p['fecha']} a {p['persona']}: {self.logic.formatear_moneda(p['saldo_pendiente'])} ({p['estado']})"
            lista.add_widget(Label(text=texto, size_hint_y=None, height='30dp'))

    def actualizar_deudas(self):
        deudas_screen = self.sm.get_screen('deudas')
        lista = deudas_screen.ids.deudas_lista
        lista.clear_widgets()
        deudas = self.logic.get_deudas()
        for d in deudas:
            texto = f"{d['fecha']} con {d['acreedor']}: {self.logic.formatear_moneda(d['saldo_pendiente'])} ({d['estado']})"
            lista.add_widget(Label(text=texto, size_hint_y=None, height='30dp'))


if __name__ == '__main__':
    FinanzasApp().run()
