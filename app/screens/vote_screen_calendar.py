from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.properties import ObjectProperty
from database import save_opinion_calendar
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.textfield import MDTextField 

Builder.load_file("kivy/vote_screen_calendar.kv")

class VoteScreenCalendar(MDScreen):
    current_vote = ObjectProperty({})
    start_date = ObjectProperty()
    end_date = ObjectProperty()
    def on_pre_enter(self):
        self.ids.opinion_input.text = ""
        self.user = App.get_running_app().current_user
        self.current_vote = App.get_running_app().current_vote
        if not self.user or self.user.get('role') != 'user':
            self.manager.current = 'start'

    def show_date_picker(self):
        date_picker = MDDatePicker(mode="range")
        date_picker.bind(on_save=self.on_dates_selected)
        date_picker.open()

    def on_dates_selected(self, instance, value, date_range):
        if date_range:
            self.start_date = date_range[0]
            self.end_date = date_range[-1]
            self.ids.opinion_input.text = f"{self.start_date} – {self.end_date}"

    def vote(self):
        user_id = self.user["user_id"]
        vote_id = self.current_vote["id"]
        save_opinion_calendar(user_id, vote_id, self.start_date, self.end_date)
        

    def back(self):
        self.manager.current = 'user'

