import re
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.recycleview import RecycleView
from kivy.uix.popup import Popup
from kivy.properties import StringProperty
from kivy.factory import Factory
from kivy.lang import Builder
import json
import os


Builder.load_string('''
<CustomRecycleView>:
    viewclass: 'ItemRow'
    RecycleBoxLayout:
        default_size: (100, 35)
        default_size_hint: (1, None)
        size_hint_y: None
        height: self.minimum_height
        orientation: 'vertical'
''')


class CustomRecycleView(RecycleView):
    pass


class Item:
    def __init__(self, name, quantity, price):
        self.name = name
        self.quantity = quantity
        self.price = price


def save_data(items, filename="data.json"):
    try:
        data = [
            {"name": item.name, "quantity": item.quantity, "price": item.price}
            for item in items
        ]
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


def load_data(filename="data.json"):
    if not os.path.exists(filename):
        return []
    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except Exception:
        return []


class StrictNumericInput(TextInput):
    def insert_text(self, substring, from_undo=False):
        cleaned = re.sub(r"[^0-9]", "", substring)
        return super().insert_text(cleaned, from_undo=from_undo)


class DecimalsInput(TextInput):
    def insert_text(self, substring, from_undo=False):
        cleaned = re.sub(r"[^0-9.]", "", substring)
        if "." in self.text and "." in substring:
            return
        return super().insert_text(cleaned, from_undo=from_undo)


class ItemRow(BoxLayout):
    text = StringProperty("")

    def __init__(self, **kwargs):
        self.cell_label = None
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.size_hint_y = None
        self.height = 35
        self.cell_label = Label(
            text=self.text, halign="left", valign="middle"
        )
        self.cell_label.bind(size=self.cell_label.setter("text_size"))
        self.add_widget(self.cell_label)

    def on_text(self, instance, value):
        if self.cell_label:
            self.cell_label.text = value


Factory.register('ItemRow', cls=ItemRow)


class MainScreen(BoxLayout):
    def __init__(self, presenter, **kwargs):
        super().__init__(**kwargs)
        self.presenter = presenter
        self.orientation = "vertical"
        self.padding = 12
        self.spacing = 8

        search_box = BoxLayout(
            orientation="horizontal", size_hint_y=None, height=40
        )
        search_box.add_widget(Label(text="Фильтр:", size_hint_x=0.15))
        self.search_input = TextInput(
            hint_text="Введите наименование для поиска...", multiline=False
        )
        self.search_input.bind(text=self.presenter.handle_search_change)
        search_box.add_widget(self.search_input)
        self.add_widget(search_box)

        self.view_table = CustomRecycleView()
        self.add_widget(self.view_table)

        input_form = BoxLayout(
            orientation="horizontal", size_hint_y=None, height=40, spacing=5
        )
        self.name_field = TextInput(hint_text="Название", multiline=False)
        self.qty_field = StrictNumericInput(
            hint_text="Количество", multiline=False
        )
        self.price_field = DecimalsInput(hint_text="Цена", multiline=False)
        input_form.add_widget(self.name_field)
        input_form.add_widget(self.qty_field)
        input_form.add_widget(self.price_field)
        self.add_widget(input_form)

        control_panel = BoxLayout(
            orientation="horizontal", size_hint_y=None, height=45, spacing=10
        )
        self.add_btn = Button(
            text="Добавить позицию", background_color=(0.2, 0.6, 0.2, 1)
        )
        self.add_btn.bind(on_release=self.presenter.handle_add_item)
        self.clear_btn = Button(text="Очистить форму")
        self.clear_btn.bind(on_release=self.reset_form_inputs)
        control_panel.add_widget(self.add_btn)
        control_panel.add_widget(self.clear_btn)
        self.add_widget(control_panel)

    def reset_form_inputs(self, instance=None):
        self.name_field.text = ""
        self.qty_field.text = ""
        self.price_field.text = ""

    def trigger_alert(self, text_message: str):
        box = BoxLayout(orientation="vertical", padding=15, spacing=10)
        box.add_widget(Label(text=text_message, halign="center"))
        dismiss_btn = Button(text="ОК", size_hint_y=None, height=40)
        box.add_widget(dismiss_btn)
        popup = Popup(
            title="Внимание: Ошибка валидации",
            content=box,
            size_hint=(0.7, 0.4),
        )
        dismiss_btn.bind(on_release=popup.dismiss)
        popup.open()


class StockKeeperApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = "StockKeeper"
        self.inventory_list = []
        self.view_ui = None

    def build(self):
        raw_data = load_data()
        self.inventory_list = []
        if raw_data:
            for element in raw_data:
                if isinstance(element, dict):
                    self.inventory_list.append(
                        Item(
                            name=element.get("name", "Без названия"),
                            quantity=int(element.get("quantity", 0)),
                            price=float(element.get("price", 0.0))
                        )
                    )
                else:
                    self.inventory_list.append(element)
        self.view_ui = MainScreen(presenter=self)
        self.refresh_ui_table()
        return self.view_ui

    def refresh_ui_table(self, query=""):
        formatted_rows = []
        for element in self.inventory_list:
            if not query or query.lower() in element.name.lower():
                display_string = (
                    f"  {element.name}  |  Количество: {element.quantity} шт."
                    f"  |  Цена: {element.price:.2f} руб."
                )
                formatted_rows.append({"text": display_string})
        self.view_ui.view_table.data = formatted_rows
        self.view_ui.view_table.refresh_from_data()

    def handle_add_item(self, instance):
        input_name = self.view_ui.name_field.text.strip()
        input_qty = self.view_ui.qty_field.text.strip()
        input_price = self.view_ui.price_field.text.strip()

        if not input_name:
            self.view_ui.trigger_alert("Заполните поле 'Название'!")
            return

        try:
            qty_val = int(input_qty) if input_qty else 0
            price_val = float(input_price) if input_price else 0.0
        except ValueError:
            self.view_ui.trigger_alert("Ошибка типов в числовых полях.")
            return

        if qty_val <= 0:
            self.view_ui.trigger_alert("Количество должно быть > 0.")
            return
        if price_val <= 0:
            self.view_ui.trigger_alert("Цена товара должна быть > 0.")
            return

        new_record = Item(name=input_name, quantity=qty_val, price=price_val)
        self.inventory_list.append(new_record)

        if save_data(self.inventory_list):
            self.refresh_ui_table(self.view_ui.search_input.text)
            self.view_ui.reset_form_inputs()
        else:
            self.view_ui.trigger_alert(
                "Не удалось записать сессию в JSON файл."
            )

    def handle_search_change(self, instance, text_value):
        self.refresh_ui_table(text_value)


if __name__ == "__main__":
    StockKeeperApp().run()
