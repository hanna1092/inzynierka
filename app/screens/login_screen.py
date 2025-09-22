from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from database import check_login
from functions import show_popup

Builder.load_file("kivy/login_screen.kv")

class LoginScreen(MDScreen):
    def on_pre_enter(self):
        self.ids.email_input.text = ""
        self.ids.password_input.text = ""
        
    def login(self):
        email = self.ids.email_input.text
        password = self.ids.password_input.text
        user = check_login(email, password)
        title = "Login Screen"
        if user:
            App.get_running_app().current_user = user
            if App.get_running_app().current_user.get('role') == 'user':
                self.manager.current = 'user'
            elif App.get_running_app().current_user.get('role') == 'admin':
                self.manager.current = 'admin'
            #print(App.get_running_app().current_user)
        else:
            show_popup(title, "Incorrect email or password!")

    def register(self):
        self.manager.current = 'register'


    def back(self):
        self.manager.current = 'start'

