from kivy.lang import Builder
from kivymd.uix.screen import MDScreen
from kivy.app import App
from kivy.properties import ObjectProperty, StringProperty
from kivymd.uix.label import MDLabel

Builder.load_file("kivy/opinions.kv")

class OpinionsScreen(MDScreen):
    def on_pre_enter(self):
        self.current_user = App.get_running_app().current_user
        self.vote_data = App.get_running_app().current_vote_stats
        if not self.current_user or self.current_user.get('role') != 'admin':
            self.manager.current = 'start'
        else:
            opinions_box = self.ids.opinion
            opinions_box.clear_widgets()
            self.show_opinions()


    def show_opinions(self):
        opinions = self.vote_data['opinions']
        opinions_box = self.ids.opinion
        i = 0
        for opinion in opinions:
            i = i+1
            opinions_box.add_widget(OpinionText(text = f'Opinia {i}:', font_style = "H5"))
            opinions_box.add_widget(OpinionText(text=opinion))
    
    def back(self):
        self.manager.current = 'stats'

class OpinionText(MDLabel):
    text = StringProperty()
