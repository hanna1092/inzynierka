from kivy.app import App
from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.textfield import MDTextField
from kivy.uix.boxlayout import BoxLayout
from database import save_create_vote
from functions import show_popup, verify_location
import datetime
from zoneinfo import ZoneInfo
from kivy.properties import ObjectProperty, StringProperty
import re

Builder.load_file("kivy/create_vote_screen.kv")


class CreateVoteScreen(Screen):
    start_date = ObjectProperty()
    end_date = ObjectProperty()
    topic = StringProperty("")
    description = StringProperty("")

    def on_pre_enter(self):
        self.current_user = App.get_running_app().current_user
        if not self.current_user or self.current_user.get('role') != 'admin':
            self.manager.current = 'start'

        self.ids.topic.text = ""
        self.ids.field.text = ""
        self.ids.description.text=""
        self.start_date = ""
        self.end_date = ""

        self.ids.location_container.clear_widgets()
        self.ids.location_container.height = 0

        self.ids.create_vote.disabled = True

    def on_enter(self, *args):
        self.ids.main_scroll.scroll_y = 1

    def create(self):
        admin_id = self.current_user['admin_id']
        self.topic = self.ids.topic.text.strip()
        self.description = self.ids.description.text.strip()
        title = 'Create Vote'

        final_locations = []
        for town_box in self.ids.location_container.children:
            town_name = town_box.town_field.text.strip()
            postal_code = town_box.postal_code_field.text.strip()
            if not town_name:
                continue

            streets = [sf.street_field.text.strip() for sf in town_box.street_container.children if hasattr(sf, "street_field") and sf.street_field.text.strip()]

            final_locations.append({
                "town": town_name,
                "postal_code": postal_code,
                "streets": streets if streets else None
            })

        valid, message = self.check_fields(self.topic, self.start_date, self.end_date, final_locations, self.description)
        if not valid:
            return show_popup(title, message)

        valid, message = self.check_start_date(self.start_date)
        if not valid:
            return show_popup(title, message)

        valid, message = self.check_end_date(self.start_date, self.end_date)
        if not valid:
            return show_popup(title, message)

        for loc in final_locations:
            town = loc["town"]
            postal = loc["postal_code"]
            streets = loc["streets"] or []

            valid, message = verify_location(town, postal)
            if not valid:
                return show_popup(title, message)

            valid, message = verify_location(town, postal, streets)
            if not valid:
                return show_popup(title, message)

        save_create_vote(self.topic, self.description, self.start_date, self.end_date, final_locations, admin_id)
        show_popup("Create Vote", "Vote created successfully!")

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
            town_box = TownBox(parent_screen=self)
            self.ids.location_container.add_widget(town_box)

    def add_street_field(self, town_box):
        street_row = StreetRow()
        town_box.street_container.add_widget(street_row)

    def check_fields(self, topic, start_date, end_date, final_locations, description):
        if not (topic and description and start_date and end_date):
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
    
    def remove_town(self, town_box):
        self.ids.location_container.remove_widget(town_box)

    def remove_street(self, street_row):
        parent = street_row.parent
        parent.remove_widget(street_row)

    def back(self):
        self.manager.current = 'admin'


class TownBox(BoxLayout):
    town_field = ObjectProperty(None)
    postal_code_field = ObjectProperty(None)
    street_container = ObjectProperty(None)
    parent_screen = ObjectProperty(None)

    def check_postal_code(self):
        postal_code = self.postal_code_field.text
        pattern = r"^\d{2}-\d{3}$"

        create_vote_btn = self.parent_screen.ids.create_vote

        if re.match(pattern, postal_code):
            self.postal_code_field.error = False
            create_vote_btn.disabled = False
        else:
            self.postal_code_field.error = True
            create_vote_btn.disabled = True


class StreetRow(BoxLayout):
    pass
