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

from kivy.uix.image import Image
from kivy.core.image import Image as CoreImage
import matplotlib.pyplot as plt
import io


Builder.load_file("kivy/votes_stats_screen.kv")

class VoteStatsScreen(MDScreen):
    def on_pre_enter(self):
        self.current_user = App.get_running_app().current_user
        self.current_vote_stats = App.get_running_app().current_vote_stats
        if not self.current_user or self.current_user.get('role') != 'admin':
            self.manager.current = 'start'
        else:
            self.show_votes_stats()

    def show_votes_stats(self):
        vote_id = self.current_vote_stats["id"]
        admin_id = self.current_user["admin_id"]
        all_users_number, given_opinions_number = vote_stats_info(admin_id, vote_id)
        labels = ['number of responses', 'no responses']
        sizes = [given_opinions_number, all_users_number - given_opinions_number]
        #plt.pie(sizes, labels = labels)
        #plt.show()
        fig, ax = plt.subplots()
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
        ax.axis('equal') 

        buf = io.BytesIO()
        fig.savefig(buf, format='png')
        buf.seek(0)

        im = CoreImage(buf, ext='png')
        img_widget = Image(texture=im.texture, size_hint_y = None, height = 400)
        graph_box = self.ids.get('graph')
        if graph_box:
            graph_box.clear_widgets()
            graph_box.add_widget(img_widget)

    def summary(self):
        pass

    def back(self):
        self.manager.current = 'admin'