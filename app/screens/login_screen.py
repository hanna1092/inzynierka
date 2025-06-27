from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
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
        if check_login(email, password):
            self.manager.current = 'vote'
        else:
            self.show_popup("Incorrect email or password!")

    def show_popup(self, message):
         popup = Popup(title = "Login",
                      content = Label(text=message),
                      size_hint=(0.8, 0.3))
         popup.open()

    def back(self):
        self.manager.current = 'start'
