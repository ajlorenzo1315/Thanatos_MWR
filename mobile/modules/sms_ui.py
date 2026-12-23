from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView

from modules.exposure_lab import load_test_messages


def open_sms_lab():

    messages = load_test_messages()

    layout = BoxLayout(
        orientation="vertical",
        padding=12,
        spacing=10
    )

    senders = {
        item["sender"] for item in messages
    }

    sensitive_count = sum(
        item["sensitive"]
        for item in messages
    )

    summary = Label(
        text=(
            f"Loaded SMS: {len(messages)}\n"
            f"Senders: {len(senders)}\n"
            f"Sensitive test SMS: {sensitive_count}"
        ),
        size_hint_y=None,
        height="90dp"
    )

    scroll = ScrollView()

    container = BoxLayout(
        orientation="vertical",
        size_hint_y=None,
        spacing=12,
        padding=10
    )

    container.bind(
        minimum_height=container.setter("height")
    )

    for item in messages:

        status = (
            "Sensitive"
            if item["sensitive"]
            else "Normal"
        )

        label = Label(
            text=(
                f"SMS #{item['id']}\n"
                f"Sender: {item['sender']}\n"
                f"Classification: {status}\n\n"
                f"{item['message']}"
            ),
            size_hint_y=None,
            halign="left",
            valign="middle"
        )

        label.bind(
            width=lambda widget, width: setattr(
                widget,
                "text_size",
                (width, None)
            )
        )

        label.bind(
            texture_size=lambda widget, size: setattr(
                widget,
                "height",
                size[1] + 30
            )
        )

        container.add_widget(label)

    scroll.add_widget(container)

    close_btn = Button(
        text="Close",
        size_hint_y=None,
        height="48dp"
    )

    layout.add_widget(summary)
    layout.add_widget(scroll)
    layout.add_widget(close_btn)

    popup = Popup(
        title="SMS Laboratory - Test Dataset",
        content=layout,
        size_hint=(0.95, 0.95)
    )

    close_btn.bind(
        on_press=lambda _: popup.dismiss()
    )

    print(
        f"[THANATOS_SMS] "
        f"Loaded={len(messages)} "
        f"Sensitive={sensitive_count}"
    )

    popup.open()

