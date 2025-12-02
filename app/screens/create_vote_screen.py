from kivy.app import App
from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.textfield import MDTextField
from kivy.uix.boxlayout import BoxLayout
from kivymd.uix.boxlayout import MDBoxLayout
from database_functions import save_create_vote, check_backend_connection
from functions import show_popup, verify_location, remove_prefixes
import datetime
from zoneinfo import ZoneInfo
from kivy.properties import ObjectProperty, StringProperty
from kivymd.uix.menu import MDDropdownMenu
import re
from mapview import MapView, MapMarker, MapLayer
from kivy.graphics import Color, Line, Triangle, Mesh
from kivy.uix.floatlayout import FloatLayout
from map_functions import PolygonLayer, add_marker


Builder.load_file("kivy/create_vote_screen.kv")


class CreateVoteScreen(Screen):
    start_date = ObjectProperty()
    end_date = ObjectProperty()
    topic = StringProperty("")
    description = StringProperty("")
    vote_type = StringProperty()
    map_widget = None
    polygon_location = None

    def on_pre_enter(self):
        self.current_user = App.get_running_app().current_user
        if not self.current_user or self.current_user.get('role') != 'admin':
            self.manager.current = 'start'
            return

    
        self.ids.topic.text = ""
        self.ids.field.text = ""
        self.ids.description.text = ""

        self.start_date = ""
        self.end_date = ""
        self.topic = ""
        self.description = ""
        self.vote_type = ""

        self.ids.create_vote.disabled = True

        self.ids.type.text = "Wybierz typ głosowania"

        self.ids.location_container.clear_widgets()
        self.ids.location_container.height = 0

        self.ids.form_container.clear_widgets()
        self.ids.form_container.height = 0

        if self.map_widget:
            self.ids.scroller_box.remove_widget(self.map_widget)
            self.map_widget = None

        self.polygon_location = None

    def on_enter(self, *args):
        self.ids.main_scroll.scroll_y = 1

    def create(self):
        admin_id = self.current_user['admin_id']
        self.topic = self.ids.topic.text.strip()
        self.description = self.ids.description.text.strip()
        title = 'Tworzenie głosowania'
        if self.map_widget:
            self.polygon_location = {
                i: {'points': data['points']}
                for i, data in self.map_widget.polygons_dict.items()
            }
        else:
            self.polygon_location = None

        final_locations = []
        for town_box in self.ids.location_container.children:
            town_name = town_box.town_field.text.strip()
            town_name = town_name.lower()
            town_name = town_name.capitalize()
            postal_code = town_box.postal_code_field.text.strip()
            if not town_name:
                continue

            streets = [sf.street_field.text.strip() for sf in town_box.street_container.children if hasattr(sf, "street_field") and sf.street_field.text.strip()]
            new_streets = []
            for street in streets:
                street = remove_prefixes(street)
                street = street.lower()
                street = street.capitalize()
                new_streets.append(street)
            final_locations.append({
                "town": town_name,
                "postal_code": postal_code,
                "streets": new_streets if new_streets else None
            })

        form = []
        for question_box in self.ids.form_container.children:
            question = question_box.question_field.text.strip()
            if not town_name:
                continue

            responses = [rf.response_field.text.strip() for rf in question_box.response_container.children if hasattr(rf, "response_field") and rf.response_field.text.strip()]
            responses.reverse()
            form.append({
                "question": question,
                "responses": responses
            })
        form.reverse()

        valid, message = self.check_fields(self.topic, self.start_date, self.end_date, final_locations, self.description)
        if not valid:
            return show_popup(title, message)

        valid, message = self.check_start_date(self.start_date)
        if not valid:
            return show_popup(title, message)

        valid, message = self.check_end_date(self.start_date, self.end_date)
        if not valid:
            return show_popup(title, message)

        for loc in final_locations:
            town = loc["town"]
            postal = loc["postal_code"]
            streets = loc["streets"] or []

            valid, message = verify_location(town, postal)
            if not valid:
                return show_popup(title, message)

            valid, message = verify_location(town, postal, streets)
            if not valid:
                return show_popup(title, message)
        self.start_date  = self.start_date.isoformat()
        self.end_date  = self.end_date.isoformat()
        if check_backend_connection:
            save_create_vote(self.vote_type, self.topic, self.description, self.start_date, self.end_date, final_locations, admin_id, self.polygon_location, form)
            show_popup("title", "Głosowanie utworzone prawidłowo!")
        else:
            show_popup("Internet", "Brak połączenia z serwerem")

    def show_date_picker(self):
        date_picker = MDDatePicker(mode="range")
        date_picker.bind(on_save=self.on_dates_selected)
        date_picker.open()

    def on_dates_selected(self, instance, value, date_range):
        if date_range:
            self.start_date = date_range[0]
            self.end_date = date_range[-1]
            self.ids.field.text = f"{self.start_date} – {self.end_date}"

    def menu_open(self):
        vote_types = ["tekst", "kalendarz", "mapa"]
        menu_items = [{"text": item, "on_release": lambda x=item: self.menu_callback(x),}
                      for item in vote_types]
        
        self.menu = MDDropdownMenu(
            caller=self.ids.type, items=menu_items
        )
        self.menu.open()

    def menu_callback(self, item):
        self.ids.type.text = item
        self.vote_type = item
        self.menu.dismiss()

        if item == "mapa":
            if not self.map_widget:
                self.map_widget = MapWidget()
                self.ids.scroller_box.add_widget(self.map_widget, index=4)  
        else:
            if self.map_widget:
                self.ids.scroller_box.remove_widget(self.map_widget)
                self.map_widget = None

    def add_location_field(self):
        town_box = TownBox(parent_screen=self)
        self.ids.location_container.add_widget(town_box)

    def add_street_field(self, town_box):
        street_row = StreetRow()
        town_box.street_container.add_widget(street_row)

    def add_question_field(self):
        question_box = QuestionBox(parent_screen = self)
        self.ids.form_container.add_widget(question_box)

    def add_response_field(self, question_box):
        response_row = ResponseRow()
        question_box.response_container.add_widget(response_row)

    def check_fields(self, topic, start_date, end_date, final_locations, description):
        if not (topic and description and start_date and end_date):
            return False, "Wypełnij wszystkie pola!"
        if not final_locations:
            return False, "Dodaj co najmniej jedną miejscowość!"
        if not self.vote_type:
            return False, "Wybierz typ głosowania!"
        if self.vote_type == "map":
            if not self.map_widget or not self.map_widget.polygons_dict:
                return False, "Dodaj co najmniej jeden oobszar!"
        return True, ""

    def check_start_date(self, start_date):
        today = datetime.datetime.now(ZoneInfo("Europe/Warsaw")).date()
        if start_date < today:
            return False, "Data początkowa nie może być w przeszłości!"
        return True, ""

    def check_end_date(self, start_date, end_date):
        if end_date < start_date:
            return False, "Data końcowa nie może być wcześniej niż data początkowa!"
        return True, ""
    
    def remove_town(self, town_box):
        self.ids.location_container.remove_widget(town_box)

    def remove_row(self, row):
        parent = row.parent
        parent.remove_widget(row)

    def remove_question(self, question_field):
        self.ids.form_container.remove_widget(question_field)


    def back(self):
        self.manager.current = 'admin'


class TownBox(BoxLayout):
    town_field = ObjectProperty(None)
    postal_code_field = ObjectProperty(None)
    street_container = ObjectProperty(None)
    parent_screen = ObjectProperty(None)

    def check_postal_code(self):
        postal_code = self.postal_code_field.text
        pattern = r"^\d{2}-\d{3}$"

        create_vote_btn = self.parent_screen.ids.create_vote

        if re.match(pattern, postal_code):
            self.postal_code_field.error = False
            create_vote_btn.disabled = False
        else:
            self.postal_code_field.error = True
            create_vote_btn.disabled = True


class StreetRow(BoxLayout):
    pass

class QuestionBox(BoxLayout):
    question_field = ObjectProperty(None)
    response_container = ObjectProperty(None)
    parent_screen = ObjectProperty(None)

class ResponseRow(BoxLayout):
    pass

class MapWidget(MDBoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        #self.saved_polygons = []
        self.polygons_dict = {}
        self.saved_markers = []
        self.current_polygon = PolygonLayer([], self.ids.mapview)
        self.current_markers = []
        self.polygon_points = []
        self.next_index = 0
        self.ids.mapview.add_layer(self.current_polygon)

    def on_map_touch(self, instance, touch):
        if instance.collide_point(*touch.pos) and touch.is_double_tap:
            x_local = touch.x - instance.pos[0]
            y_local = touch.y - instance.pos[1]
            lat, lon = instance.get_latlon_at(x_local, y_local)

            m = add_marker(self.ids.mapview, lat, lon)
            self.current_markers.append(m)
            self.current_polygon.points.append((lat, lon))
            self.current_polygon.reposition()
            print(self.polygon_points)

    def save_polygon(self):
        if not self.current_polygon.points:
            return
        #self.saved_polygons.append(self.current_polygon)
        self.polygons_dict[self.next_index] = {'points': self.current_polygon.points,
            'layer': self.current_polygon}
        self.saved_markers.append(list(self.current_markers))
        self.polygon_points.append(list(self.current_polygon.points))

        self.current_polygon = PolygonLayer([], self.ids.mapview)
        self.ids.mapview.add_layer(self.current_polygon)
        self.current_markers = []
        self.next_index +=1

    def delete_polygon(self):
        #print(self.polygons_dict)
        if self.current_polygon.points:
            polygon_to_remove = self.current_polygon
            markers_to_remove = self.current_markers
        elif self.polygons_dict:
            index = max(self.polygons_dict.keys())
            polygon_to_remove = self.polygons_dict[index]['layer']
            del self.polygons_dict[index]
            markers_to_remove = self.saved_markers.pop()
            self.polygon_points.pop()
        else: 
            return

        for m in markers_to_remove:
            self.ids.mapview.remove_marker(m)
        if polygon_to_remove in self.ids.mapview._layers:
            self.ids.mapview.remove_layer(polygon_to_remove)
        self.current_polygon = PolygonLayer([], self.ids.mapview)
        self.ids.mapview.add_layer(self.current_polygon)
        self.current_markers = []

    def zoom_in(self):
        if self.ids.mapview.zoom < 20:  
            self.ids.mapview.zoom += 1

    def zoom_out(self):
        if self.ids.mapview.zoom > 1:  
            self.ids.mapview.zoom -= 1


