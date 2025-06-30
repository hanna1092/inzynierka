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

Builder.load_file("kivy/login_screen.kv")

class LoginScreen(MDScreen):
    def login(self):
        email = self.ids.email_input.text
        password = self.ids.password_input.text
        user = check_login(email, password)
        if user:
            App.get_running_app().current_user = user
            self.manager.current = 'vote'
            print(App.get_running_app().current_user)
        else:
            self.show_popup("Incorrect email or password!")

    def show_popup(self, message):
         popup = Popup(title = "Login",
                      content = Label(text=message),
                      size_hint=(0.8, 0.3))
         popup.open()

    def back(self):
        self.manager.current = 'start'
