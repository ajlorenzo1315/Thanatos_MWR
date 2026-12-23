from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button


class ThanatosApp(App):

    def build(self):

        self.title = "Thanatos MWR"

        layout = BoxLayout(
            orientation="vertical",
            padding=20,
            spacing=15
        )

        title = Label(
            text="Thanatos MWR",
            font_size="28sp",
            size_hint_y=0.2
        )

        self.status = Label(
            text="Laboratorio de seguridad Android",
            font_size="18sp"
        )

        button = Button(
            text="Ejecutar prueba",
            size_hint_y=0.2
        )

        button.bind(
            on_press=self.run_test
        )

        layout.add_widget(title)
        layout.add_widget(self.status)
        layout.add_widget(button)

        return layout

    def run_test(self, instance):

        self.status.text = (
            "Prueba completada\n"
            "Python funciona correctamente"
        )

        print("[THANATOS] TEST_OK")


if __name__ == "__main__":
    ThanatosApp().run()