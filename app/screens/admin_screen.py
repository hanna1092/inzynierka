from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.uix.popup import Popup
from kivy.uix.label import Label


Builder.load_file("kivy/admin_screen.kv")

class AdminScreen(MDScreen):
    def on_pre_enter(self):
        user = App.get_running_app().current_user
        if not user or user.get('role') != 'admin':
            self.manager.current = 'start'

    def create_vote(self):
        self.manager.current = 'create'

    def show_stats(self):
        pass
    
    #def show_popup(self, message):
    #     popup = Popup(title = "Login",
    #                  content = Label(text=message),
    #                  size_hint=(0.8, 0.3))
    #     popup.open()

    def back(self):
        self.manager.current = 'start'
