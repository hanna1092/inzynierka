from kivymd.app import MDApp
from kivy.uix.screenmanager import ScreenManager
from screens.login_screen import LoginScreen
from screens.vote_screen import VoteScreen
from screens.register_screen import RegisterScreen
from screens.create_vote_screen import CreateVoteScreen
from screens.user_screen import UserScreen
from screens.admin_screen import AdminScreen
from screens.votes_stats_screen import VoteStatsScreen
from screens.vote_screen_calendar import VoteScreenCalendar
from screens.vote_screen_map import VoteScreenMap
from screens.opinions import OpinionsScreen
#from database import init_db
from kivy.lang import Builder



class App(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_user = None 
        self.current_vote = None
        self.current_vote_stats = None

        self.theme_cls.theme_style = "Light" 
        self.theme_cls.primary_palette = "Purple"
        self.theme_cls.accent_palette = "Amber"
        self.color = "#870087"
        self.background_color ="#F1D9F1"
        
    def build(self):
        #init_db()
        Builder.load_file("kivy/widgets.kv")
        sm = ScreenManager()
        #sm.add_widget(StartScreen(name='start'))
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(VoteScreen(name='vote'))
        sm.add_widget(RegisterScreen(name='register'))
        sm.add_widget(CreateVoteScreen(name='create'))
        sm.add_widget(UserScreen(name='user'))
        sm.add_widget(AdminScreen(name='admin'))
        sm.add_widget(VoteStatsScreen(name="stats"))
        sm.add_widget(VoteScreenCalendar(name="calendar"))
        sm.add_widget(VoteScreenMap(name="map"))
        sm.add_widget(OpinionsScreen(name='opinions'))
        return sm
    
    
if __name__ == '__main__':
    App().run()