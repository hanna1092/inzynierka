from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.uix.popup import Popup
from database_functions import find_votes, find_votes_cast, check_backend_connection
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivy.properties import ObjectProperty, StringProperty
from kivy.core.window import Window
from functions import show_popup

Builder.load_file("kivy/user_screen.kv")

class UserScreen(MDScreen):

    vote_type = StringProperty()
    def on_pre_enter(self):
        self.current_user = App.get_running_app().current_user
        if not self.current_user or self.current_user.get('role') != 'user':
            self.manager.current = 'start'
        else:
            self.show_votes()
        #    self.adjust_columns(Window.width)
        #    Window.bind(on_resize=self.on_window_resize)


    #def on_window_resize(self, window, width, height):
    #    self.adjust_columns(width)

    #def adjust_columns(self, width):
    #    container = self.ids.votes_container
    #    container2 = self.ids.change_votes_container
    #    if width > 800: 
    #        container.cols = 2
    #        container2.cols = 2
    #    else:  
    #        container.cols = 1
    #        container2.cols = 1

    def show_votes(self):
        town = self.current_user['town']
        street = self.current_user['street']
        postal_code = self.current_user['postal_code']
        id = self.current_user['user_id']

        if check_backend_connection():
            votes = find_votes(id, town, street, postal_code)
            casted_votes = find_votes_cast(id)

            votes_container = self.ids.votes_container
            votes_container.clear_widgets()

            change_votes_container = self.ids.change_votes_container
            change_votes_container.clear_widgets()

            if votes is not None:
                for vote in votes:
                    card = VoteCard()
                    card.vote_data = vote
                    votes_container.add_widget(card)
            if casted_votes is not None:
                for casted_vote in casted_votes:
                    card = VoteCard()
                    card.vote_data = casted_vote
                    change_votes_container.add_widget(card)

        else:
            show_popup('Internet', 'Brak połączenia z serwerem')

    def vote(self, id, vote_type, topic, description, opinion = "", polygon_location={}):
        App.get_running_app().current_vote = {'id': id, 'topic' :topic, 'description': description, 'opinion' : opinion, 'polygon_location': polygon_location}
        self.vote_type = vote_type
        print(self.vote_type)
        if self.vote_type == "tekst":
            self.manager.current = 'vote'
        elif self.vote_type == "kalendarz":
            self.manager.current = "calendar"
        elif self.vote_type == "mapa":
            self.manager.current = 'map'


    def back(self):
        self.manager.current = 'login'

class VoteCard(MDCard):
    vote_data = ObjectProperty({})

class TitleLabel(MDLabel):
    text = StringProperty()

