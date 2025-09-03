from kivy.app import App
from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.textfield import MDTextField
from kivy.uix.boxlayout import BoxLayout
from kivymd.uix.button import MDRaisedButton
from database import save_create_vote
import datetime
from zoneinfo import ZoneInfo
from kivy.properties import ObjectProperty

Builder.load_file("kivy/create_vote_screen.kv")

class CreateVoteScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.start_date = ""
        self.end_date = ""
        self.topic = ""

    def on_pre_enter(self):
        self.current_user = App.get_running_app().current_user
        if not self.current_user or self.current_user.get('role') != 'admin':
            self.manager.current = 'start'

        self.ids.topic.text = ""
        self.ids.field.text = ""
        self.start_date = ""
        self.end_date = ""

        self.ids.location_container.clear_widgets()
        self.ids.location_container.height = 0

    def create(self):
        admin_id = self.current_user['admin_id']
        self.topic = self.ids.topic.text.strip()

        final_locations = {}
        for town_box in self.ids.location_container.children:
            town_name = town_box.town_field.text.strip()
            if not town_name:
                continue

            street_names = [
                sf.text.strip() for sf in town_box.street_container.children if sf.text.strip()
            ]
            final_locations[town_name] = street_names if street_names else None

        valid, message = self.check_fields(self.topic, self.start_date, self.end_date, final_locations)
        if not valid:
            return self.show_popup(message)

        valid, message = self.check_start_date(self.start_date)
        if not valid:
            return self.show_popup(message)

        valid, message = self.check_end_date(self.start_date, self.end_date)
        if not valid:
            return self.show_popup(message)

        save_create_vote(self.topic, self.start_date, self.end_date, final_locations, admin_id)

    def show_date_picker(self):
        date_picker = MDDatePicker(mode="range")
        date_picker.bind(on_save=self.on_dates_selected)
        date_picker.open()

    def on_dates_selected(self, instance, value, date_range):
        if date_range:
            self.start_date = date_range[0]
            self.end_date = date_range[-1]
            self.ids.field.text = f"{self.start_date} – {self.end_date}"

    def add_location_field(self, type):
        if type == "Town":
            town_box = TownBox()
            self.ids.location_container.add_widget(town_box)

    def add_street_field(self, town_box):
        street_field = StreetField()
        town_box.street_container.add_widget(street_field)

    def check_fields(self, topic, start_date, end_date, final_locations):
        if not (topic and start_date and end_date):
            return False, "All fields are required!"
        if not final_locations:
            return False, "Add at least one town"
        return True, ""

    def check_start_date(self, start_date):
        today = datetime.datetime.now(ZoneInfo("Europe/Warsaw")).date()
        if start_date < today:
            return False, "Start date cannot be in the past!"
        return True, ""

    def check_end_date(self, start_date, end_date):
        if end_date < start_date:
            return False, "End date cannot be earlier than start date!"
        return True, ""

    def show_popup(self, message):
        popup = Popup(title="CreateVote",
                      content=Label(text=message),
                      size_hint=(0.8, 0.3))
        popup.open()

    def back(self):
        self.manager.current = 'admin'


class TownBox(BoxLayout):
    town_field = ObjectProperty(None)
    street_container = ObjectProperty(None)


class StreetField(MDTextField):
    pass
