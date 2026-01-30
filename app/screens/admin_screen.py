from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivymd.uix.card import MDCard
from kivy.properties import ObjectProperty
from database_functions import find_admins_votes, check_backend_connection, delete, logout
from kivy.core.window import Window
from functions import show_popup


Builder.load_file("kivy/admin_screen.kv")

class AdminScreen(MDScreen):
    def on_pre_enter(self):
        self.current_user = App.get_running_app().current_user
        if not self.current_user or self.current_user.get('role') != 'admin':
            self.manager.current = 'start'
            return
        else:
            self.show_votes()

    def create_vote(self):
        self.manager.current = 'create'

    def show_votes(self):
        if check_backend_connection():
            id = self.current_user["admin_id"]
            print(id)
            votes = find_admins_votes(id)

            votes_container = self.ids.votes_container
            votes_container.clear_widgets()
        
            for vote in votes:
                card = VoteStatsCard()
                card.vote_data = vote
                votes_container.add_widget(card)
        else:
            show_popup('Serwer', 'Brak połączenia z serwerem')


    def show_stats(self, id, topic, description, type, end_date):
        App.get_running_app().current_vote_stats = {'id': id, 'topic': topic, 'description': description, 'type': type, 'end_date': end_date}
        self.manager.current = 'stats'

    def delete_vote(self, card_widget):
        vote_id = card_widget.vote_data['id']
        delete(vote_id)
        parent = card_widget.parent
        if parent:
            parent.remove_widget(card_widget)
        
    def back(self):
        logout()
        self.manager.current = 'login'

class VoteStatsCard(MDCard):
    vote_data = ObjectProperty({})
