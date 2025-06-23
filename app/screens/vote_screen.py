from kivy.uix.screenmanager import Screen
from kivy.lang import Builder

Builder.load_file("kivy/vote_screen.kv")

class VoteScreen(Screen):
    def vote(self):
        pass