from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.properties import ObjectProperty
from database import save_opinion_map
from kivymd.uix.pickers import MDDatePicker
from kivymd.uix.textfield import MDTextField 
from map_functions import PolygonLayer, add_marker, get_polygon_center
from mapview import MapView, MapMarker, MapLayer, MapMarkerPopup
from kivy.graphics import Color, Line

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
        self.user = App.get_running_app().current_user
        self.current_vote = App.get_running_app().current_vote
        if not self.user or self.user.get('role') != 'user':
            self.manager.current = 'start'
            return

        self.polygon_location = self.current_vote["polygon_location"]
        locations_values = list(self.polygon_location.values())[0]
        locations_list = list(locations_values['points'])
        if locations_list:
            self.ids.mapview.center_on(locations_list[0][0], locations_list[0][1])

        self.polygon_layers = []
        self.draw_area()

        #for area_coords in self.polygon_location:
        #    for coord in area_coords:
        #        marker = MapMarker(lat=coord[0], lon=coord[1], source="mapview/icons/marker.png")
        #        self.ids.mapview.add_marker(marker)

        #with self.ids.mapview.canvas:
        #    Color(0, 1, 0, 0.3)  
        #    for area_coords in self.polygon_location:
        #        points = [coord for point in area_coords for coord in point] 
        #        line = Line(points=points, close=True, width=2) 


    def vote(self):
        user_id = self.user["user_id"]
        vote_id = self.current_vote["id"]
        selected_index = self.area_index
        save_opinion_map(user_id, vote_id, selected_index)

    #def on_map_touch(self, instance, touch):
    #    if instance.collide_point(*touch.pos):
    #        if touch.is_double_tap:
    #            x_local = touch.x - instance.pos[0]
    #            y_local = touch.y - instance.pos[1]

    #            lat, lon = instance.get_latlon_at(x_local, y_local)
    #            add_marker(self.ids.mapview, lat, lon)
    #            print(lon, lat)
                #self.ids.mapview.add_marker(m)

    def reposition(self):
        self.canvas.clear()
        self.draw_area()

    def draw_area(self):
       for key, polygon in self.polygon_location.items():
            area_coords = polygon['points']
            for lat, lon in area_coords:
                add_marker(self.ids.mapview, lat, lon)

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
                layer.color = (0, 1, 0, 0.3) 
            else:
                layer.color = (1, 0, 0, 0.3)  
            layer.reposition()

    #def get_polygon_center(self, area_coords):
    
    #    if not area_coords:
    #        return None

    #    lat_sum = sum(lat for lat, lon in area_coords)
    #    lon_sum = sum(lon for lat, lon in area_coords)
    #    n = len(area_coords)
    #    return (lat_sum / n, lon_sum / n)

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

    def back(self):
        self.manager.current = 'user'



class MarkerPopup(MapMarkerPopup):
    polygon_points = []
    polygon_index = None
    screen = None
    def select_area(self):
        self.screen.on_select_polygon(self, self.polygon_points, self.polygon_index)