from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.properties import ObjectProperty
from database_functions import save_opinion_text, get_vote_form, save_form, check_backend_connection
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.textfield import MDTextField
from form import build_form 
from functions import show_popup

Builder.load_file("kivy/vote_screen.kv")

class VoteScreen(MDScreen):
    current_vote = ObjectProperty({})
    def on_pre_enter(self):
        self.ids.opinion_input.text = ""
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

    def vote(self):
        opinion = self.ids.opinion_input.text
        user_id = self.user["user_id"]
        vote_id = self.current_vote["id"]
        if check_backend_connection():
            save_opinion_text(user_id, vote_id, opinion)
            save_form(user_id, vote_id, self.selected_answers)
            show_popup("Opinia", "Zapisano opinię")
            self.back()
        else:
            show_popup("Internet", "Brak połączenia z serwerem")
        

    def back(self):
        self.manager.current = 'user'
