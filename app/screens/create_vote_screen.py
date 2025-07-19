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

Builder.load_file("kivy/create_vote_screen.kv")

class CreateVoteScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.saved_locations = {}  # {town_field: (street_container, [street_fields])}
        self.start_date = ""
        self.end_date = ""
        self.topic = ""

    def on_pre_enter(self):
        user = App.get_running_app().current_user
        if not user or user.get('role') != 'admin':
            self.manager.current = 'start'

        self.ids.topic.text = ""
        self.ids.field.text = ""
        self.saved_locations = {}
        self.start_date = ""
        self.end_date = ""

        self.ids.location_container.clear_widgets()
        self.ids.location_container.height = 0

    def create(self):
        user = App.get_running_app().current_user
        admin_id = user['admin_id']
        self.topic = self.ids.topic.text

        final_locations = {}

        for town_field, (street_container, street_fields) in self.saved_locations.items():
            town_name = town_field.text.strip()
            if not town_name:
                continue

            street_names = []
            for street_field in street_fields:
                street_name = street_field.text.strip()
                if street_name:
                    street_names.append(street_name)

            final_locations[town_name] = street_names if street_names else None

        valid, message = self.check_fields(self.topic, self.start_date, self.end_date, final_locations)
        if not valid:
            self.show_popup(message)
            return
        valid, message = self.check_start_date(self.start_date)
        if not valid:
            self.show_popup(message)
            return
        valid, message = self.check_end_date(self.start_date, self.end_date)
        if not valid:
            self.show_popup(message)
            return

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
            town_box = BoxLayout(orientation='vertical', size_hint_y=None)
            town_box.bind(minimum_height=town_box.setter('height'))

            town_field = MDTextField(hint_text="Town")
            town_box.add_widget(town_field)

            street_container = BoxLayout(orientation='vertical', size_hint_y=None)
            street_container.bind(minimum_height=street_container.setter('height'))
            town_box.add_widget(street_container)

            add_street_btn = MDRaisedButton(text="Add Street")
            add_street_btn.bind(on_release=lambda x: self.add_street_field(town_field))
            town_box.add_widget(add_street_btn)

            self.ids.location_container.add_widget(town_box)
            self.saved_locations[town_field] = (street_container, [])

    def add_street_field(self, town_field):
        if town_field in self.saved_locations:
            street_container, street_fields = self.saved_locations[town_field]
            street_field = MDTextField(hint_text="Street", height="40dp")
            street_container.add_widget(street_field)
            street_fields.append(street_field)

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
