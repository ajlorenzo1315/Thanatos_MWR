import json

from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout

from modules.exposure_lab import (
    run_exposure_experiment
)


def open_exposure_lab():

    layout = BoxLayout(
        orientation="vertical",
        padding=15,
        spacing=10
    )

    output = Label(
        text="Select a laboratory scenario",
        halign="left",
        valign="middle"
    )

    output.bind(
        size=lambda widget, size: setattr(
            widget, "text_size", size
        )
    )

    protected_btn = Button(
        text="Protected scenario",
        size_hint_y=0.15
    )

    exposure_btn = Button(
        text="Simulated exposure",
        size_hint_y=0.15
    )

    close_btn = Button(
        text="Close",
        size_hint_y=0.12
    )

    def render_scenario(exposed):

        result = run_exposure_experiment(exposed)

        lines = [
            "SYNTHETIC CONVERSATION",
            "",
            f"Scenario: {result['mode']}",
            ""
        ]

        for item in result["messages"]:

            lines.append(
                f"{item['sender']}: "
                f"{item['message']}"
            )

        lines.append("")
        lines.append(
            f"Exposed messages: "
            f"{result['exposed_messages']}"
        )

        output.text = "\n".join(lines)

        print(
            "[THANATOS_EXPOSURE]",
            json.dumps({
                "mode": result["mode"],
                "total": result["total_messages"],
                "sensitive": result[
                    "sensitive_messages"
                ],
                "exposed": result[
                    "exposed_messages"
                ]
            })
        )

    protected_btn.bind(
        on_press=lambda _: render_scenario(False)
    )

    exposure_btn.bind(
        on_press=lambda _: render_scenario(True)
    )

    for widget in [
        output,
        protected_btn,
        exposure_btn,
        close_btn
    ]:
        layout.add_widget(widget)

    popup = Popup(
        title="Confidentiality Laboratory",
        content=layout,
        size_hint=(0.95, 0.90)
    )

    close_btn.bind(
        on_press=lambda _: popup.dismiss()
    )

    render_scenario(False)

    popup.open()
