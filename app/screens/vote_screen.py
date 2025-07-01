from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder

Builder.load_file("kivy/vote_screen.kv")

class VoteScreen(MDScreen):
    def on_pre_enter(self):
        user = App.get_running_app().current_user
        if not user or user.get('role') != 'user':
            self.manager.current = 'start'
    def vote(self):
        pass
    def back(self):
        self.manager.current = 'start'