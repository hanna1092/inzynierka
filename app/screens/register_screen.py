from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from database_functions import save_user, check_email, check_backend_connection
from functions import show_popup, verify_location, remove_prefixes
import re


Builder.load_file("kivy/register_screen.kv")

class RegisterScreen(MDScreen):

    def on_pre_enter(self):
        self.ids.name_input.text = ""
        self.ids.last_name_input.text = ""
        self.ids.email_input.text = ""
        self.ids.street_input.text = ""
        self.ids.town_input.text = ""
        self.ids.postal_code_input.text = ""
        self.ids.password_input.text = ""

    def register(self):
        name = self.ids.name_input.text
        last_name = self.ids.last_name_input.text
        email = self.ids.email_input.text
        street = self.ids.street_input.text
        street = remove_prefixes(street)
        street = street.lower()
        street = street.capitalize()
        town = self.ids.town_input.text
        town = town.lower()
        town = town.capitalize()
        password = self.ids.password_input.text
        postal_code = self.ids.postal_code_input.text
        title = "Rejestracja"
        
        valid, message = self.check_fields(name, last_name, email, password, street, town, postal_code)
        if not valid:
            show_popup(title, message)
            return 
        valid, message = self.check_password(password)
        if not valid:
            show_popup(title, message)
            return
        valid, message = self.check_email(email)
        if not valid:
            show_popup(title, message)
            return
        valid, message = verify_location(town, postal_code, [street])
        if not valid:
            show_popup(title, message)
            return
        if check_backend_connection():
            save_user(name, last_name, email, password, street, town, postal_code)
            show_popup(title, "Zarejestrowano poprawnie!")
            self.manager.current = 'login'
        else:
            show_popup("Internet", "Brak połączenia z serwerem")

    
    def check_password(self, password):
        if len(password)<14:
            return False, 'Hasło musi mieć co najmniej 14 znaków!'
        return True, ""
    
    def check_fields(self, name, last_name, email, password, street, town, postal_code):
        if not (name and last_name and email and street and town and password and postal_code):
            return False, "Wypełnij wszystkie pola!"
        return True, ""
        
    def check_email(self, email):
        if not check_email(email):
            return False, "Email jest zajęty!"
        return True, ""
    
    def check_email_validity(self):
        email_field = self.ids.email_input
        register_btn = self.ids.register_button
        if not email_field.error and not self.ids.postal_code_input.error:
            register_btn.disabled = False
        else:
            register_btn.disabled = True
    
    def check_postal_code(self):
        postal_code = self.ids.postal_code_input.text
        register_btn = self.ids.register_button
        pattern = r"^\d{2}-\d{3}$"   
        if re.match(pattern, postal_code):
            self.ids.postal_code_input.error = False
            if not self.ids.email_input.error:
                register_btn.disabled = False
        else:
            self.ids.postal_code_input.error = True
            register_btn.disabled = True

    def back(self):
        self.manager.current = 'login'
