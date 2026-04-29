from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.core.window import Window
from kivy.core.image import Image as CoreImage
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle

import requests
import io


class AztecApp(App):
    def build(self):
        self.layout = BoxLayout(orientation='vertical', padding=20, spacing=20)

        self.input = TextInput(
            hint_text="Digite um número (ex: 42)",
            multiline=False,
            font_size=32,
            size_hint=(1, 0.15)
        )

        self.button = Button(
            text="Gerar Aztec",
            font_size=28,
            size_hint=(1, 0.15)
        )
        self.button.bind(on_press=self.generate_code)

        self.image = Image(
            size_hint=(1, 0.7),
            allow_stretch=True,
            keep_ratio=True
        )

        with self.image.canvas.before:
            Color(1, 1, 1, 1)
            self._image_bg = Rectangle(pos=self.image.pos, size=self.image.size)

        self.image.bind(pos=self._update_image_bg, size=self._update_image_bg)

        self.layout.add_widget(self.input)
        self.layout.add_widget(self.button)
        self.layout.add_widget(self.image)

        return self.layout

    def generate_code(self, instance):
        value = self.input.text.strip()

        if not value:
            return

        try:
            url = f"https://api-ztecode.vercel.app/api/aztec?text={value}"

            response = requests.get(url, timeout=10)

            print("STATUS:", response.status_code)
            print("SIZE:", len(response.content))
            print("TYPE:", response.headers.get("Content-Type"))

            if response.status_code != 200 or "image" not in response.headers.get("Content-Type", ""):
                print("Erro na API ou retorno não é imagem")
                return

            data = io.BytesIO(response.content)
            data.seek(0)

            img = CoreImage(data, ext="png")

            # 🔥 IMPORTANTE: atualização segura na thread do Kivy
            Clock.schedule_once(lambda dt: self._update_image(img.texture))

        except Exception as e:
            print("Erro ao gerar Aztec:", e)

    def _update_image(self, texture):
        if texture:
            self.image.texture = None  # limpa estado antigo
            self.image.texture = texture

    def _update_image_bg(self, *args):
        self._image_bg.pos = self.image.pos
        self._image_bg.size = self.image.size


if __name__ == "__main__":
    Window.size = (400, 700)
    AztecApp().run()