from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from database import vote_stats_info
from kivy.properties import ObjectProperty

from kivy.uix.image import Image
from kivy.core.image import Image as CoreImage

import matplotlib.pyplot as plt
import io


Builder.load_file("kivy/votes_stats_screen.kv")

class VoteStatsScreen(MDScreen):
    vote_data= ObjectProperty({})

    def on_pre_enter(self):
        self.current_user = App.get_running_app().current_user
        self.vote_data = App.get_running_app().current_vote_stats
        if not self.current_user or self.current_user.get('role') != 'admin':
            self.manager.current = 'start'
        else:
            self.show_votes_stats()

    def show_votes_stats(self):
        vote_id = self.vote_data["id"]
        admin_id = self.current_user["admin_id"]
        all_users_number, given_opinions_number = vote_stats_info(admin_id, vote_id)
        if not all_users_number or all_users_number <= 0:
            labels = ['No users']
            sizes = [1] 
        else:
            given_opinions_number = given_opinions_number or 0
            no_responses = max(all_users_number - given_opinions_number, 0)
            labels = ['Responders', 'No responders']
            sizes = [given_opinions_number, no_responses]
        fig, ax = plt.subplots()
        fig.patch.set_alpha(0) 
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
        ax.set_facecolor('none')
        ax.axis('off') 

        buf = io.BytesIO()
        fig.savefig(buf, format='png')
        buf.seek(0)

        im = CoreImage(buf, ext='png')
        img_widget = Image(texture=im.texture, height = "400dp")
        graph_box = self.ids.get('graph')

        if graph_box:
            graph_box.clear_widgets()
            graph_box.add_widget(img_widget)

    def summary(self):
        pass

    def back(self):
        self.manager.current = 'admin'