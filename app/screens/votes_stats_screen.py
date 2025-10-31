from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.togglebutton import ToggleButton
from kivy.app import App
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.uix.popup import Popup
from kivymd.uix.label import MDLabel
from database import vote_stats_info, map_summary, calendar_summary, text_summary
from kivy.properties import ObjectProperty, StringProperty

from kivy.uix.image import Image
from kivy.core.image import Image as CoreImage

import matplotlib.pyplot as plt
import io
import datetime
from kivy.graphics import Color, Line, Mesh, Rectangle
from mapview import MapView, MapMarker, MapLayer, MapMarkerPopup
from KivyCalendar import CalendarWidget
from kivy.properties import NumericProperty
from llm import summarization
#from kivy_gradient import Gradient


Builder.load_file("kivy/votes_stats_screen.kv")

class VoteStatsScreen(MDScreen):
    vote_data= ObjectProperty({})

    def on_pre_enter(self):
        self.current_user = App.get_running_app().current_user
        self.vote_data = App.get_running_app().current_vote_stats
        if not self.current_user or self.current_user.get('role') != 'admin':
            self.manager.current = 'start'
        else:
            #self.ids.graph.clear_widgets()
            summary = self.ids.summary_content
            summary.clear_widgets()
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

        print(all_users_number, given_opinions_number)

    def summary(self):
        vote_id = self.vote_data["id"] 
        summary = self.ids.summary_content
        summary.clear_widgets()
        if self.vote_data['type'] == "map":
            counts, locations = map_summary(vote_id)
            print(map_summary(vote_id))

        #if not locations:
        #    popup = Popup(title="Brak danych", content=Label(text="Brak polygonów dla tego głosowania"), size_hint=(0.6, 0.3))
        #    popup.open()
        #    return
            #summary = self.ids.summary
            #summary.clear_widgets()
            locations_values = list(locations.values())[0]
            locations_list = list(locations_values['points'])
            mapview = MapStats(locations_list[0][0], locations_list[0][1])
            heat_layer = HeatMapLayer(mapview, counts, locations)
            max_val = max(counts.values()) if counts else 1
            #min_val = min(counts.values()) if counts else 0
            min_val = min(counts.values()) 
            if min_val == max_val:
                min_val = 0
            #print(counts)
            #print(min_val)
            legend = Legend(min_value = min_val, max_value = max_val)
            mapview.add_layer(heat_layer)
            summary.add_widget(mapview)
            summary.add_widget(legend)

        elif self.vote_data['type'] == "calendar":
            selected_days = calendar_summary(vote_id)
            calendar_widget = Calendar(selected_days = selected_days, year = 2025, month = 10)
            max_val = max(selected_days.values()) if selected_days else 1
            min_val = min(selected_days.values()) if selected_days else 0
            
            legend = Legend(min_value = min_val, max_value = max_val)
            summary.clear_widgets()
            summary.add_widget(calendar_widget)
            summary.add_widget(legend)
            #print(calendar_summary(vote_id))

        elif self.vote_data['type'] == "text":

            topic, description, opinions = text_summary(vote_id)
            print(topic, description, opinions)
            text = summarization(topic, description, opinions)
            summary_text = SummaryText(text = text)
            summary.clear_widgets()
            summary.add_widget(summary_text)

    def back(self):
        self.manager.current = 'admin'



class HeatMapLayer(MapLayer):
    def __init__(self, mapview, counts, locations, **kwargs):
        super().__init__(**kwargs)
        self.mapview = mapview
        self.counts = counts
        self.locations = locations
        #self.canvas_instructions = []

    #def on_touch_down(self, touch):

    #    return False


    def reposition(self):
        self.canvas.clear()
        with self.canvas:
            if not self.locations:
                return
            max_val = max(self.counts.values()) if self.counts else 1

            for idx, coords in self.locations.items():
                val = self.counts.get(idx, 0)
                #print(val)
                intensity = val / max_val
                r, g, b = intensity, 1-intensity, 0
                Color(r, g, b, 0.6)

                points = []
                for lat, lon in coords['points']:
                    
                    x, y = self.mapview.get_window_xy_from(lat, lon, self.mapview.zoom)
                    points.extend([x, y])

                if len(points) >= 6:
                    Mesh(vertices=self.make_vertices(points),
                         indices=range(len(points)//2),
                         mode='triangle_fan')

                Color(0, 0, 0, 0.5)
                Line(points=points + points[:2], width=1.2)


    def make_vertices(self, points):
        verts = []
        for i in range(0, len(points), 2):
            verts.extend([points[i], points[i+1], 0, 0])
        return verts
    
class MapStats(MapView):
    def __init__(self, lat, lon, **kwargs):
        super().__init__(**kwargs)
        #self.lat = ObjectProperty(0)  
        #self.lon = ObjectProperty(0)
        #self.locations = locations
        #locations_values = list(self.locations.values())[0]
        #locations_list = list(locations_values['points'])
        self.lat = lat
        self.lon = lon 
        print(self.lon, self.lat)
        self.center_on(self.lat, self.lon)
        #print(lon, lat)


class Calendar(CalendarWidget):
    def __init__(self, selected_days, year, month, **kwargs):
        super().__init__(**kwargs)
        today = datetime.date.today()
        self.current_year = year or today.year
        self.current_month = month or today.month
        self.selected_days = selected_days or {}

        self.update_colors()
    def get_color(self,count, max_val):
        if count == 0:
            return (1, 1, 1, 1) 
        r = count / max_val
        g = 1 - r
        b = 0
        return (r, g, b, 1)
    def update_colors(self):
        if not self.selected_days:
            return

        max_val = max(self.selected_days.values()) or 1
        year = self.active_date[2]
        month = self.active_date[1]
        current_screen = self.sm.current_screen
        if not current_screen:
            return

        for widget in current_screen.walk():
            if not isinstance(widget, ToggleButton):
                continue
            if widget.disabled:
                continue

            widget.background_normal = ""
            widget.background_down = ""

            try:
                day_number = int(widget.text)
                date_obj = datetime.date(year, month, day_number)
            except ValueError:
                continue

            count = self.selected_days.get(date_obj, 0)

            if count == 0:
                widget.background_color = (1, 1, 1, 1)
                widget.color = (0, 0, 0, 1)
            else:
                widget.background_color = self.get_color(count, max_val)
                widget.color = (0, 0, 0, 1)
 

    def go_prev(self, inst):
        super().go_prev(inst)
        self.update_colors()

    def go_next(self, inst):
        super().go_next(inst)
        self.update_colors()

class Legend(BoxLayout):
    min_value = NumericProperty(0)
    max_value = NumericProperty(1)
    #low_label = StringProperty("")
    #high_label = StringProperty("")

    def get_color(self, intensity):
        r = intensity
        g = 1 - intensity
        b = 0
        #print(r,g,b,1)
        return (r, g, b, 1)
    

class SummaryText(MDLabel):
    text = StringProperty()
        