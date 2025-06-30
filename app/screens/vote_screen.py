from kivymd.uix.screen import MDScreen
from kivy.lang import Builder

Builder.load_file("kivy/vote_screen.kv")

class VoteScreen(MDScreen):
    def vote(self):
        pass
    def back(self):
        self.manager.current = 'start'