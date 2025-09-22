from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.uix.popup import Popup
from database import find_votes, find_votes_cast
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivy.properties import ObjectProperty, StringProperty


Builder.load_file("kivy/user_screen.kv")

class UserScreen(MDScreen):
    
    def on_pre_enter(self):
        self.current_user = App.get_running_app().current_user
        if not self.current_user or self.current_user.get('role') != 'user':
            self.manager.current = 'start'
        else:
            self.show_votes()

    def show_votes(self):
        town = self.current_user['town']
        street = self.current_user['street']
        postal_code = self.current_user['postal_code']
        id = self.current_user['user_id']

        votes = find_votes(town, street, postal_code, id)
        casted_votes = find_votes_cast(id)

        votes_container = self.ids.votes_container
        votes_container.clear_widgets()

        label = TitleLabel()
        label.text = "Avaliable Votes"
        votes_container.add_widget(label)
        
        for vote in votes:
            card = VoteCard()
            card.vote_data = vote
            votes_container.add_widget(card)

        label2 = TitleLabel()
        label2.text = "Change Votes"
        votes_container.add_widget(label2)

        for casted_vote in casted_votes:
            card = VoteCard()
            card.vote_data = casted_vote
            votes_container.add_widget(card)

    def vote(self, id, topic, opinion = ""):
        App.get_running_app().current_vote = {'id': id, 'topic' :topic, 'opinion' : opinion}
        self.manager.current = 'vote'


    def back(self):
        self.manager.current = 'login'

class VoteCard(MDCard):
    vote_data = ObjectProperty({})

class TitleLabel(MDLabel):
    text = StringProperty()

