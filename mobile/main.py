import json
import time

from pathlib import Path

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.progressbar import ProgressBar

from modules.system_info import get_system_info
from modules.privacy_lab import run_privacy_experiment
from modules.storage import (
    storage_information,
    create_demo_files,
    analyze_demo_files
)
from modules.exposure_ui import open_exposure_lab
from modules.sms_ui import open_sms_lab
import traceback

class ThanatosApp(App):

    def build(self):

        self.title = "Thanatos MWR"

        self.demo_directory = (
            Path(self.user_data_dir) / "demo_files"
        )

        layout = BoxLayout(
            orientation="vertical",
            padding=20,
            spacing=15
        )

        title = Label(
            text="THANATOS",
            font_size="30sp",
            color=(0.35, 0.85, 0.70, 1),
            size_hint_y=0.15
        )

        subtitle = Label(
            text="Storage & Security Laboratory",
            size_hint_y=0.1
        )

        self.storage_label = Label(
            text="Storage information",
            size_hint_y=0.2
        )

        self.progress = ProgressBar(
            max=100,
            value=0,
            size_hint_y=0.05
        )

        self.result = Label(
            text="Press Analyze to begin",
            size_hint_y=0.3
        )

        button = Button(
            text="Analyze laboratory files",
            background_color=(0.1, 0.6, 0.45, 1),
            size_hint_y=0.2
        )

        button.bind(on_press=self.analyze)

        for widget in [
            title,
            subtitle,
            self.storage_label,
            self.progress,
            self.result,
            button
        ]:
            layout.add_widget(widget)

        self.refresh_storage()
        system_button = Button(
            text="System information",
            background_color=(0.2, 0.4, 0.65, 1),
            size_hint_y=0.15
        )

        system_button.bind(
            on_press=self.show_system_info
        )

        layout.add_widget(system_button)

        privacy_button = Button(
            text="Privacy laboratory",
            background_color=(0.5, 0.3, 0.7, 1),
            size_hint_y=0.15
        )

        privacy_button.bind(
            on_press=self.show_privacy_lab
        )

        layout.add_widget(privacy_button)

        exposure_button = Button(
            text="Confidentiality laboratory",
            background_color=(0.65, 0.3, 0.25, 1),
            size_hint_y=0.15
        )

        exposure_button.bind(
            on_press=lambda _: open_exposure_lab()
        )

        layout.add_widget(exposure_button)

        sms_button = Button(
            text="View laboratory SMS",
            background_color=(0.1, 0.6, 0.45, 1),
            size_hint_y=0.15
        )

        sms_button.bind(
        on_release=self.show_sms_lab
        )

        layout.add_widget(sms_button)

        return layout


    def refresh_storage(self):

        info = storage_information(self.user_data_dir)

        total = info["total"] / 1024**3
        free = info["free"] / 1024**3

        self.storage_label.text = (
            f"Total: {total:.2f} GiB\n"
            f"Available: {free:.2f} GiB\n"
            f"Used: {info['percentage']}%"
        )

        self.progress.value = info["percentage"]

    def show_system_info(self, instance):

        try:

            info = get_system_info()

            self.result.text = (
                f"Platform: {info['platform']}\n"
                f"Android: {info['android_version']}\n"
                f"API level: {info['api_level']}\n"
                f"Python: {info['python_version']}"
            )

            print(
                "[THANATOS_SYSTEM]",
                json.dumps(info)
            )

        except Exception as error:

            self.result.text = str(error)

            print("[THANATOS_ERROR]", str(error))

    def show_privacy_lab(self, instance):

        result = run_privacy_experiment()

        self.result.text = (
            "Privacy laboratory\n"
            f"Resources: {result['total']}\n"
            f"Allowed: {result['allowed']}\n"
            f"Denied: {result['denied']}"
        )

        print(
            "[THANATOS_PRIVACY]",
            json.dumps(result)
        )
        
    def analyze(self, instance):

        try:

            start = time.perf_counter()

            create_demo_files(self.demo_directory)

            result = analyze_demo_files(
                self.demo_directory
            )

            result["elapsed_ms"] = round(
                (time.perf_counter() - start) * 1000,
                3
            )

            self.result.text = (
                f"Files analyzed: {result['files']}\n"
                f"Duplicate groups: "
                f"{len(result['duplicate_groups'])}\n"
                f"Recoverable: "
                f"{result['recoverable_bytes']} bytes\n"
                f"Time: {result['elapsed_ms']} ms"
            )

            print(
                "[THANATOS_STORAGE]",
                json.dumps(result)
            )

        except Exception as error:

            self.result.text = str(error)

            print("[THANATOS_ERROR]", str(error))

    def show_sms_lab(self, instance):

        try:

            open_sms_lab()

        except Exception as error:

            self.result.text = (
                "Unable to open SMS laboratory\n"
                f"{type(error).__name__}:\n"
                f"{error}"
            )

            print("[THANATOS_SMS_ERROR]", str(error))

            traceback.print_exc()

if __name__ == "__main__":
    ThanatosApp().run()