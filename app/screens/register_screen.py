from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from database import save_user, check_email


Builder.load_file("kivy/register_screen.kv")

class RegisterScreen(Screen):
    def register(self):
        name = self.ids.name_input.text
        last_name = self.ids.last_name_input.text
        email = self.ids.email_input.text
        street = self.ids.street_input.text
        town = self.ids.town_input.text
        password = self.ids.password_input.text
        
        valid, message = self.check_fields(name, last_name, email, street, town, password)
        if not valid:
            self.show_popup(message)
            return 
        valid, message = self.check_password(password)
        if not valid:
            self.show_popup(message)
            return
        valid, message = self.check_email(password)
        if not valid:
            self.show_popup(message)
            return
        save_user(name, last_name, email, street, town, password)
        self.show_popup("Registered successfully!")
        self.manager.current = 'start'

    
    def check_password(self, password):
        if len(password)<14:
            return False, 'Password must be at least 14 characters long!'
        return True, ""
    
    def check_fields(self, name, last_name, email, street, town, password):
        if not (name and last_name and email and street and town and password):
            return False, "All fields are required!"
        return True, ""
        
    def check_email(self, email):
        if not check_email(email):
            return False, "Email is already used!"
        return True, ""
    
    def show_popup(self, message):
        popup = Popup(title = "Register",
                      content = Label(text=message),
                      size_hint=(0.8, 0.3))
        popup.open()
