from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from screens.login_screen import LoginScreen
from screens.vote_screen import VoteScreen
from screens.start_screen import StartScreen
from screens.register_screen import RegisterScreen
from database import init_db

class App(App):
    def build(self):
        init_db()
        sm = ScreenManager()
        sm.add_widget(StartScreen(name='start'))
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(VoteScreen(name='vote'))
        sm.add_widget(RegisterScreen(name='register'))
        return sm
    
if __name__ == '__main__':
    App().run()