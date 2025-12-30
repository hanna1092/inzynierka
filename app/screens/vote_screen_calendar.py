from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.properties import ObjectProperty
from database_functions import save_opinion_calendar, get_vote_form, save_form, check_backend_connection
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.textfield import MDTextField 
from kivymd.uix.selectioncontrol import MDCheckbox
from kivymd.uix.label import MDLabel
from kivymd.uix.boxlayout import MDBoxLayout
Builder.load_file("kivy/vote_screen_calendar.kv")
from form import build_form
from functions import show_popup

class VoteScreenCalendar(MDScreen):
    current_vote = ObjectProperty({})
    start_date = ObjectProperty()
    end_date = ObjectProperty()
    def on_pre_enter(self):
        self.ids.opinion_input.text = ""
        self.ids.comment.text = ""
        self.user = App.get_running_app().current_user
        self.current_vote = App.get_running_app().current_vote
        self.selected_answers = {}
        if not self.user or self.user.get('role') != 'user':
            self.manager.current = 'start'
            return
        container = self.ids.form_container
        container.clear_widgets()
        if check_backend_connection():
            form = get_vote_form(self.current_vote["id"])
            build_form(container, form, self.select_answer)
        else:
            show_popup("Internet", "Brak połączenia z serwerem")
        
    
    def select_answer(self, question, answer):
        self.selected_answers[question] = answer
    
    def show_date_picker(self):
        date_picker = MDDatePicker(mode="range")
        date_picker.bind(on_save=self.on_dates_selected)
        date_picker.open()


    def on_dates_selected(self, instance, value, date_range):
        if date_range:
            self.start_date = date_range[0]
            self.end_date = date_range[-1]
            self.ids.opinion_input.text = f"{self.start_date} – {self.end_date}"

    def check_dates(self, start_date, end_date):
        if not (start_date and end_date):
            return False, "Wybierz zakres dat!"
        return True, ""


    def vote(self):
        user_id = self.user["user_id"]
        vote_id = self.current_vote["id"]
        valid, message = self.check_dates(self.start_date, self.end_date)
        if not valid:
            return show_popup("Głosowanie kalendarz", message)
        
        self.start_date = self.start_date.isoformat()
        self.end_date = self.end_date.isoformat()

        comment = self.ids.comment.text
        if check_backend_connection():
            save_opinion_calendar(user_id, vote_id, self.start_date, self.end_date, comment)
            save_form(user_id, vote_id, self.selected_answers)
            show_popup("Opinia", "Zapisano opinię")
            self.back()
        else:
            show_popup("Internet", "Brak połączenia z serwerem")

        

    def back(self):
        self.manager.current = 'user'

