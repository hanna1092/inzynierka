from kivy.app import App
from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.textfield import MDTextField
from kivy.uix.boxlayout import BoxLayout
from database import save_create_vote
import datetime
from zoneinfo import ZoneInfo

Builder.load_file("kivy/create_vote_screen.kv")

class CreateVoteScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.saved_town = []
        self.saved_street = []
        self.start_date = ""
        self.end_date = ""
        self.topic = ""


    def on_pre_enter(self):
        user = App.get_running_app().current_user
        #print(datetime.datetime.now(ZoneInfo("Europe/Warsaw")).date())
        if not user or user.get('role') != 'admin':
            self.manager.current = 'start'
        
        self.ids.topic.text = ""
        self.ids.field.text = ""
        self.saved_town = []
        self.saved_street = []
        self.start_date = ""
        self.end_date = ""

        self.ids.town_container.clear_widgets()
        self.ids.street_container.clear_widgets()

        self.ids.town_container.height = 0
        self.ids.street_container.height = 0

    def create(self):
        user = App.get_running_app().current_user
        admin_id = user['admin_id']
        self.topic = self.ids.topic.text
        for child in self.ids.town_container.children:
            if isinstance(child, MDTextField) and child.text:
                self.saved_town.append(child.text)
        for child in self.ids.street_container.children:
            if isinstance(child, MDTextField) and child.text:
                self.saved_street.append(child.text)
        valid, message = self.check_fields(self.topic, self.start_date, self.end_date, self.saved_street, self.saved_town)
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

        #print(self.saved_town)

        save_create_vote(self.topic, self.start_date, self.end_date, self.saved_town, self.saved_street, admin_id)
        
        
    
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
        field = MDTextField(hint_text=type, height= "40dp")

        if type == "Town":
            self.ids.town_container.add_widget(field)
        elif type == "Street":
            self.ids.street_container.add_widget(field)

    def check_fields(self, topic, start_date, end_date, street, town):
        if not (topic and start_date and end_date and street and town):
            return False, "All fields are required!"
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
         popup = Popup(title = "CreateVote",
                      content = Label(text=message),
                      size_hint=(0.8, 0.3))
         popup.open()

    def back(self):
        self.manager.current = 'admin'