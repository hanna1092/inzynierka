from kivy.uix.screenmanager import Screen
from kivy.lang import Builder

Builder.load_file("kivy/start_screen.kv")

class StartScreen(Screen):
    def login(self):
        self.manager.current = 'login'
    def register(self):
        self.manager.current = 'register'
    def create(self):
        self.manager.current = 'create'