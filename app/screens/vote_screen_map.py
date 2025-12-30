from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.properties import ObjectProperty
from database_functions import save_opinion_map, get_vote_form, save_form, check_backend_connection
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.textfield import MDTextField 
from map_functions import PolygonLayer, add_marker, get_polygon_center
from mapview import MapView, MapMarker, MapLayer, MapMarkerPopup
from kivy.graphics import Color, Line
from form import build_form
from functions import show_popup

Builder.load_file("kivy/vote_screen_map.kv")

class VoteScreenMap(MDScreen):
    current_vote = ObjectProperty({})
    start_date = ObjectProperty()
    end_date = ObjectProperty()
    area_points = []
    selected_polygon = None
    polygon_layers = []
    
    def on_pre_enter(self):
        #self.ids.opinion_input.text = ""
        self.ids.comment.text = ""
        self.user = App.get_running_app().current_user
        self.current_vote = App.get_running_app().current_vote
        self.selected_answers = {}
        if not self.user or self.user.get('role') != 'user':
            self.manager.current = 'start'
            return
        
        
        for layer in self.polygon_layers:
            if layer in self.ids.mapview._layers:
                self.ids.mapview.remove_layer(layer)

        self.selected_polygon = None
        self.polygon_layers = []
        self.area_points = []
        self.area_index = -1

        #if "opinion_input" in self.ids:
        #    self.ids.opinion_input.text = ""


        self.polygon_location = self.current_vote.get("polygon_location", {})

        if self.polygon_location:
            first_polygon = list(self.polygon_location.values())[0]
            locations_list = list(first_polygon['points'])
            if locations_list:
                self.ids.mapview.center_on(locations_list[0][0], locations_list[0][1])

        container = self.ids.form_container
        container.clear_widgets()
        if check_backend_connection():
            form = get_vote_form(self.current_vote["id"])
            build_form(container, form, self.select_answer)
        else:
            show_popup("Internet", "Brak połączenia z serwerem")
        

        self.draw_area()

    def select_answer(self, question, answer):
        self.selected_answers[question] = answer


    def vote(self):
        user_id = self.user["user_id"]
        vote_id = self.current_vote["id"]
        selected_index = self.area_index
        comment = self.ids.comment.text
        if check_backend_connection():
            save_opinion_map(user_id, vote_id, selected_index, comment)
            save_form(user_id, vote_id, self.selected_answers)
            show_popup("Opinia", "Zapisano opinię")
            self.back()
        else:
            show_popup("Internet", "Brak połączenia z serwerem")


    def reposition(self):
        self.canvas.clear()
        self.draw_area()

    def draw_area(self):
       for key, polygon in self.polygon_location.items():
            area_coords = polygon['points']
            #for lat, lon in area_coords:
            #    add_marker(self.ids.mapview, lat, lon, "mapview/icons/kropka.png")

            polygon_layer = PolygonLayer(area_coords, self.ids.mapview)
            self.ids.mapview.add_layer(polygon_layer)
            self.polygon_layers.append(polygon_layer)

            center = get_polygon_center(area_coords)
            if center:
                marker_popup = MarkerPopup()
                marker_popup.polygon_points = area_coords
                marker_popup.polygon_index = key
                marker_popup.lat, marker_popup.lon = center
                marker_popup.screen = self
                self.ids.mapview.add_marker(marker_popup)

    def highlight_selected_polygon(self):
        for layer in self.polygon_layers:
            if layer.points == self.selected_polygon:
                layer.color = (0, 0, 1, 0.3) 
            else:
                layer.color = (1, 0, 0, 0.3)  
            layer.reposition()

    def reposition_polygons(self):
        for layer in self.polygon_layers:
            layer.reposition()   

    def on_select_polygon(self, instance, polygon_points, polygon_index):
        if self.selected_polygon == polygon_points:
            self.selected_polygon = None
            self.area_index = -1
        else:
            self.selected_polygon = polygon_points
            self.area_index = polygon_index

        print(self.area_points)  

        self.highlight_selected_polygon()  

    def zoom_in(self):
        if self.ids.mapview.zoom < 20:  
            self.ids.mapview.zoom += 1

    def zoom_out(self):
        if self.ids.mapview.zoom > 1:  
            self.ids.mapview.zoom -= 1

    def back(self):
        self.manager.current = 'user'



class MarkerPopup(MapMarkerPopup):
    polygon_points = []
    polygon_index = None
    screen = None
    def select_area(self):
        self.screen.on_select_polygon(self, self.polygon_points, self.polygon_index)