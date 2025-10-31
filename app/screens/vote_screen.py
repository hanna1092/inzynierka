from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.properties import ObjectProperty
from database import save_opinion_text
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.textfield import MDTextField 

Builder.load_file("kivy/vote_screen.kv")

class VoteScreen(MDScreen):
    current_vote = ObjectProperty({})
    def on_pre_enter(self):
        self.ids.opinion_input.text = ""
        self.user = App.get_running_app().current_user
        self.current_vote = App.get_running_app().current_vote
        if not self.user or self.user.get('role') != 'user':
            self.manager.current = 'start'

    def vote(self):
        opinion = self.ids.opinion_input.text
        user_id = self.user["user_id"]
        vote_id = self.current_vote["id"]
        save_opinion_text(user_id, vote_id, opinion)
        

    def back(self):
        self.manager.current = 'user'
