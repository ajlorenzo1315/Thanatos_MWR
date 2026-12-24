"""Thanatos MWR – consent-first, foreground-only academic security lab."""
import json
from pathlib import Path
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.progressbar import ProgressBar
from kivy.uix.textinput import TextInput

from modules.storage import create_demo_files, analyze_demo_files, compress_demo_files
from modules.system_info import get_system_info
from modules.exposure_lab import load_test_messages, run_exposure_experiment
from modules.privacy_lab import run_privacy_experiment
from modules.lab import performance
from modules.integrity_lab import integrity_lab, equivalence_lab, android_aes_selftest
from modules.session import ReportSession, STEPS, family_demo

BG = (0.055, 0.085, 0.12, 1)
SURFACE = (0.10, 0.15, 0.20, 1)
TEAL = (0.23, 0.77, 0.64, 1)
LIGHT = (0.92, 0.96, 0.98, 1)
MUTED = (0.67, 0.75, 0.81, 1)

NOTICE = (
    "Este laboratorio solo inicia pruebas cuando lo autorizas.\n\n"
    "Se mide el espacio del sistema de archivos, se analizan cinco documentos "
    "sintéticos de la propia aplicación, se cuentan los SMS ficticios incluidos "
    "en el paquete y se mide el tiempo de procesamiento. También hay ejemplos "
    "simulados de privacidad y protección familiar.\n\n"
    "Los informes parciales contienen métricas y resultados agregados, "
    "y se guardan en la carpeta privada de la aplicación. No se exportan "
    "textos de SMS ni remitentes. No se accede a SMS reales, historial de "
    "búsquedas, ubicación, pantalla, micrófono ni otras aplicaciones. "
    "Las pruebas de integridad, AES y equivalencia usan muestras públicas fijas. No hay transmisiones de red. Al salir a segundo plano se cancela "
    "la ejecución activa."
)

LABELS = {
    "storage": "Almacenamiento", "duplicates": "Duplicados",
    "privacy": "Privacidad", "sms": "SMS de prueba",
    "performance": "Rendimiento", "family_demo": "Protección familiar",
    "integrity": "Integridad", "equivalence": "Equivalencia"
}

class Surface(BoxLayout):
    def __init__(self, fill=SURFACE, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(*fill)
            self.background_shape = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(14)])
        self.bind(pos=self._update_bg, size=self._update_bg)

    def _update_bg(self, *_):
        self.background_shape.pos = self.pos
        self.background_shape.size = self.size

def label(text, size=14, height=28, color=LIGHT):
    item = Label(text=text, font_size=f"{size}sp", color=color, halign="left",
                 valign="middle", size_hint_y=None, height=dp(height))
    item.bind(size=lambda obj, value: setattr(obj, "text_size", (value[0], None)))
    return item

def button(text, color=SURFACE, height=48):
    return Button(text=text, background_normal="", background_down="",
                  background_color=color, color=LIGHT, font_size="14sp",
                  size_hint_y=None, height=dp(height))

class ThanatosApp(App):
    def build(self):
        self.title = "Thanatos MWR | Laboratorio de seguridad"
        Window.clearcolor = BG
        self.demo_dir = Path(self.user_data_dir) / "demo_files"
        self.report_dir = Path(self.user_data_dir) / "reports"
        self.authorized = False
        self.session = None
        self.pending = None
        self.action_buttons = []
        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        header = Surface(orientation="vertical", padding=dp(12), size_hint_y=None,
                         height=dp(85), spacing=dp(4))
        header.add_widget(label("THANATOS / MWR", 23, 33, TEAL))
        header.add_widget(label("Laboratorio académico  •  v1.8", 13, 25, MUTED))
        root.add_widget(header)
        run_card = Surface(orientation="vertical", padding=dp(12), spacing=dp(5),
                           size_hint_y=None, height=dp(166))
        self.status = label("Esperando autorización", 15, 32, TEAL)
        run_card.add_widget(self.status)
        self.progress = ProgressBar(max=len(STEPS), value=0, size_hint_y=None, height=dp(12))
        run_card.add_widget(self.progress)
        self.step_label = label(f"0 de {len(STEPS)} pruebas", 12, 22, MUTED)
        run_card.add_widget(self.step_label)
        controls = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(46))
        self.run_button = button("Iniciar experimento", (0.10, 0.45, 0.37, 1), 46)
        self.run_button.bind(on_release=lambda *_: self.start_run())
        self.action_buttons.append(self.run_button)
        self.stop_button = button("Detener", (0.45, 0.21, 0.24, 1), 46)
        self.stop_button.disabled = True
        self.stop_button.bind(on_release=lambda *_: self.stop_run())
        controls.add_widget(self.run_button)
        controls.add_widget(self.stop_button)
        run_card.add_widget(controls)
        root.add_widget(run_card)
        scroll = ScrollView(do_scroll_x=False)
        content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        content.add_widget(label("Herramientas", 17, 26))
        actions = [
            ("SMS de prueba", self.sms), ("Duplicados", self.duplicates),
            ("Comprimir muestras", self.compress), ("Versión Android", get_system_info),
            ("Privacidad", run_privacy_experiment), ("SMS protegidos", lambda: self.sms(False)),
            ("Exposición simulada", lambda: self.sms(True)),
            ("Rendimiento", performance), ("Protección familiar", self.family),
            ("Integridad HMAC", integrity_lab), ("AES: prueba fija", android_aes_selftest),
            ("Equivalencia", equivalence_lab), ("Último informe", self.show_report)
        ]
        grid = GridLayout(cols=2, spacing=dp(7), size_hint_y=None,
                          row_default_height=dp(49), row_force_default=True)
        grid.bind(minimum_height=grid.setter("height"))
        for title, action in actions:
            btn = button(title, height=49)
            btn.bind(on_release=lambda _, f=action: self.invoke(f))
            self.action_buttons.append(btn)
            grid.add_widget(btn)
        content.add_widget(grid)
        content.add_widget(label("Resultados", 17, 27))
        self.output = TextInput(readonly=True, multiline=True, font_size="13sp",
                                background_color=SURFACE, foreground_color=LIGHT,
                                text="Autoriza el laboratorio para comenzar.",
                                size_hint_y=None, height=dp(280))
        content.add_widget(self.output)
        about = button("Ver aviso de privacidad / revocar", height=45)
        about.bind(on_release=lambda *_: self.show_notice())
        content.add_widget(about)
        scroll.add_widget(content)
        root.add_widget(scroll)
        self.update_controls()
        Clock.schedule_once(lambda *_: self.show_notice(), 0)
        return root

    def update_controls(self):
        running = self.session is not None and self.session.report["state"] == "running"
        for item in self.action_buttons:
            item.disabled = not self.authorized or running
        self.stop_button.disabled = not running

    def show_notice(self):
        if self.session and self.session.report["state"] == "running":
            self.stop_run()
        body = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        text = TextInput(text=NOTICE, readonly=True, multiline=True,
                         font_size="15sp", background_color=SURFACE, foreground_color=LIGHT)
        body.add_widget(text)
        buttons = BoxLayout(size_hint_y=None, height=dp(49), spacing=dp(8))
        yes = button("Aceptar", (0.10, 0.45, 0.37, 1), 49)
        no = button("No autorizar", height=49)
        buttons.add_widget(no)
        buttons.add_widget(yes)
        body.add_widget(buttons)
        popup = Popup(title="Antes de comenzar: privacidad", content=body,
                      size_hint=(0.95, 0.88), auto_dismiss=False)
        def decide(allowed):
            self.authorized = allowed
            self.status.text = "Autorizado • sin recopilar en segundo plano" if allowed else "Sin autorización"
            self.output.text = "Laboratorio listo." if allowed else "No se ejecutarán pruebas."
            self.update_controls()
            popup.dismiss()
        yes.bind(on_release=lambda *_: decide(True))
        no.bind(on_release=lambda *_: decide(False))
        popup.open()

    def invoke(self, action):
        if not self.authorized:
            return
        try:
            result = action()
            self.display(result)
        except Exception as error:
            self.display("Error: " + type(error).__name__ + ": " + str(error))

    def display(self, result):
        self.output.text = result if isinstance(result, str) else json.dumps(
            result, ensure_ascii=False, indent=2)
        self.output.cursor = (0, 0)

    def start_run(self):
        if not self.authorized:
            return
        if self.session and self.session.report["state"] == "running":
            return
        try:
            self.session = ReportSession(self.demo_dir, self.report_dir)
            self.progress.value = 0
            self.status.text = "Ejecutando • informe local"
            self.step_label.text = f"0 de {len(STEPS)} pruebas"
            self.update_controls()
            self.display("Informe iniciado.\n" + str(self.session.path))
            self.pending = Clock.schedule_once(self.advance, 0.15)
        except Exception as error:
            self.status.text = "No se pudo iniciar"
            self.display(str(error))
            self.update_controls()

    def advance(self, _dt):
        self.pending = None
        if not self.authorized or not self.session:
            return
        try:
            more = self.session.advance()
            n = self.session.report["completed_steps"]
            self.progress.value = n
            self.step_label.text = f"{n} de {len(STEPS)}  •  Guardado local"
            lines = [f"{LABELS[event['step']]}: {event['status']}"
                     for event in self.session.report["events"]]
            self.display("\n".join(lines) + "\n\n" + str(self.session.path))
            if more:
                self.pending = Clock.schedule_once(self.advance, 0.15)
            else:
                self.status.text = "Pruebas terminadas • informe guardado"
                self.update_controls()
        except Exception as error:
            self.stop_run()
            self.status.text = "Error al guardar informe"
            self.display(str(error))

    def stop_run(self):
        if self.pending is not None:
            self.pending.cancel()
            self.pending = None
        if self.session and self.session.report["state"] == "running":
            try:
                self.session.cancel()
                self.status.text = "Detenido • informe parcial guardado"
                self.display(str(self.session.path))
            except Exception:
                self.status.text = "Detenido • error de guardado"
        self.update_controls()

    def on_pause(self):
        self.stop_run()
        return True

    def on_stop(self):
        self.stop_run()

    def sms(self, exposed=None):
        messages = load_test_messages() if exposed is None else run_exposure_experiment(exposed)["messages"]
        lines = [f"SMS SINTÉTICOS DE LABORATORIO: {len(messages)}", ""]
        for item in messages:
            lines += [f"SMS #{item['id']}  |  {item['sender']}", item["message"], ""]
        return "\n".join(lines)

    def duplicates(self):
        create_demo_files(self.demo_dir)
        return analyze_demo_files(self.demo_dir)

    def compress(self):
        create_demo_files(self.demo_dir)
        return compress_demo_files(self.demo_dir)

    def family(self):
        return "EJEMPLOS FICTICIOS DE PROTECCIÓN FAMILIAR\nNo se lee historial real.\n\n" + "\n\n".join(
            e["example"] + "\nDecisión: " + e["decision"] for e in family_demo())

    def show_report(self):
        if not self.session:
            return "Ejecuta una prueba para generar un informe."
        return self.session.report

if __name__ == "__main__":
    ThanatosApp().run()
