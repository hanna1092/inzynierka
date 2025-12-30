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
from database_functions import vote_stats_info, map_summary, calendar_summary, text_summary, form_summary, generate_summary, save_summary, check_summary, check_backend_connection
from kivy.properties import ObjectProperty, StringProperty
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.uix.image import Image
from kivy.core.image import Image as CoreImage

import matplotlib.pyplot as plt
from kivy_matplotlib import FigureCanvasKivyAgg
import io
import datetime
from kivy.graphics import Color, Line, Mesh, Rectangle
from mapview import MapView, MapMarker, MapLayer, MapMarkerPopup
from KivyCalendar import CalendarWidget
from kivy.properties import NumericProperty
from functions import show_popup
from threading import Thread
from kivy.clock import Clock
from kivy.uix.modalview import ModalView
from kivy.uix.image import Image
import datetime
from zoneinfo import ZoneInfo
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
            summary_text = self.ids.summary_content_text
            summary.clear_widgets()
            summary_text.clear_widgets()
            self.ids.form_summary.clear_widgets()
            self.show_votes_stats()

    def show_votes_stats(self):
        vote_id = self.vote_data["id"]
        admin_id = self.current_user["admin_id"]
        if check_backend_connection():
            stats = vote_stats_info(admin_id, vote_id)
            all_users_number, given_opinions_number = stats["all_users"], stats["given_opinions"]
            if not all_users_number or all_users_number <= 0:
                labels = ['Brak osób uprawnionych do głosowania']
                sizes = [1] 
            else:
                given_opinions_number = given_opinions_number or 0
                no_responses = max(all_users_number - given_opinions_number, 0)
                labels = ['Procent osób, którzy odpowiedzieli', 'Procent osób, którzy nie odpowiedzieli']
                sizes = [given_opinions_number, no_responses]
                cols = ['#90EE90', '#F08080']
            fig, ax = plt.subplots()
            fig.patch.set_alpha(0) 
            ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, colors=cols)
            ax.set_facecolor('none')
            ax.axis('off') 

            canvas = FigureCanvasKivyAgg(fig) 
            graph_box = self.ids.get('graph')

            if graph_box:
                graph_box.clear_widgets() 
                graph_box.add_widget(canvas)  

        else:
            show_popup("Internet", "Brak połączenia z serwerem")

    def summary(self):
        today = datetime.datetime.now(ZoneInfo("Europe/Warsaw")).date()
        end_date_str = self.vote_data['end_date']
        end_date = datetime.datetime.strptime(end_date_str, "%Y-%m-%d").date()
        admin_id = self.current_user["admin_id"]
        vote_id = self.vote_data["id"] 

        if today<=end_date:
            summary_box = self.ids.summary_content_text
            summary_box.clear_widgets()
            summary_box.add_widget(SummaryText(text="Podsumowanie będzie dostępne po zakończeniu głosowania"))
            return
        else:    
            if check_backend_connection():
                stats = vote_stats_info(admin_id, vote_id)
                all_users_number, given_opinions_number = stats["all_users"], stats["given_opinions"]
                summary = self.ids.summary_content
                summary.clear_widgets()
                if given_opinions_number == 0:
                    return
                else:
                    if self.vote_data['type'] == "mapa":

                        data = map_summary(vote_id)
                        counts = data['counts']
                        locations = data['locations']

                        locations_values = list(locations.values())[0]
                        locations_list = list(locations_values['points'])
                        mapview = MapStats(locations_list[0][0], locations_list[0][1])
                        heat_layer = HeatMapLayer(mapview, counts, locations)
                        max_val = max(counts.values()) if counts else 1
                        min_val = min(counts.values()) 
                        if min_val == max_val:
                            min_val = 0
                        zoom_buttons = ZoomButtons(mapview)
                        legend = Legend(min_value = min_val, max_value = max_val)
                        mapview.add_layer(heat_layer)
                        summary.add_widget(mapview)
                        summary.add_widget(zoom_buttons)
                        summary.add_widget(legend)


                    elif self.vote_data['type'] == "kalendarz":

                        selected_days = calendar_summary(vote_id)
                        selected_days = {datetime.datetime.strptime(k, "%Y-%m-%d").date(): v 
                        for k, v in selected_days.items()}
                        calendar_widget = Calendar(selected_days = selected_days, year = 2025, month = 10)
                        max_val = max(selected_days.values()) if selected_days else 1
                        min_val = min(selected_days.values()) if selected_days else 0
                        legend = Legend(min_value = min_val, max_value = max_val)
                        summary.clear_widgets()
                        summary.add_widget(calendar_widget)
                        summary.add_widget(legend)



                    summary={}
                    summary = form_summary(vote_id)
                    self.ids.form_summary.clear_widgets()


                    graph_box = self.ids.get('form_summary')

                    graph_box.add_widget(MDLabel(text = "Podsumowanie odpowiedzi na pytania zamknięte:", halign= "center", theme_text_color= "Custom", font_style="H5"))
                    for item in summary:
                        question = item['question']
                        labels = [r["response"] for r in item["responses"]]
                        counts = [r["count"] for r in item["responses"]]
                        fig, ax = plt.subplots()
                        ax.bar(labels, counts, color="#9370DB")
                        ax.set_title(question)
                        ax.set_xlabel("Odpowiedzi")
                        ax.set_ylabel('Liczba')
                        

                        ax.set_xticklabels(labels, rotation=90, ha='right')
                        fig.subplots_adjust(bottom=0.35)


                        canvas = FigureCanvasKivyAgg(fig) 
                        canvas.size_hint_y = None
                        canvas.height = 800

                        if graph_box:
                            graph_box.add_widget(canvas)

                    self.loading = LoadingPopup() 
                    self.loading.open()

                    Thread(target=self._generate_text_summary).start()

            else:
                show_popup("Internet", "Brak połączenia z serwerem")

    def regenerate_summary(self):
        self.loading = LoadingPopup() 
        self.loading.open()

        Thread(target=self._regenerate_summary).start()
                
    def _generate_text_summary(self):
        vote_id = self.vote_data["id"]
        #vote_opinions = text_summary(vote_id)
        exists = check_summary(vote_id)
        if exists['exists']:
            text = exists['summary']
        else:
            vote_opinions = text_summary(vote_id)
            if not any(op.strip() for op in vote_opinions['opinions']):
                text = "Nie oddano żadnych opinii"
            else:
                summary_text = generate_summary(
                    vote_opinions['topic'],
                    vote_opinions['description'],
                    vote_opinions['opinions']
                )
                text = summary_text['response']
            save_summary(vote_id, text)

        Clock.schedule_once(lambda dt: self._summary_finished(text))

    def _regenerate_summary(self):
        vote_id = self.vote_data["id"]
        vote_opinions = text_summary(vote_id)
        if not any(op.strip() for op in vote_opinions['opinions']):
            text = "Nie oddano żadnych opinii"
        else:
            summary_text = generate_summary(
                    vote_opinions['topic'],
                    vote_opinions['description'],
                    vote_opinions['opinions']
                )
            text = summary_text['response']
        save_summary(vote_id, text)

        Clock.schedule_once(lambda dt: self._summary_finished(text))

    def _summary_finished(self, text):
        self.loading.dismiss()

        summary_box = self.ids.summary_content_text
        summary_box.clear_widgets()
        summary_box.add_widget(MDLabel(text = "Podsumowanie wszystkich oddanych opinii tekstowych:", halign= "center", theme_text_color= "Custom", font_style="H5"))
        summary_box.add_widget(SummaryText(text=text))

    def show_opinions(self):
        vote_id = self.vote_data["id"]
        vote_opinions = text_summary(vote_id)
        App.get_running_app().current_vote_stats["opinions"] = vote_opinions['opinions']
        self.manager.current = "opinions"


    def back(self):
        self.manager.current = 'admin'

class LoadingPopup(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background = ""
        self.size_hint = (0.3, 0.3)
        self.auto_dismiss = False
        self.add_widget(
            Image(source="llama-balloon.gif", anim_delay=0.05)
        )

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
        #print(self.lon, self.lat)
        self.center_on(self.lat, self.lon)
        #print(lon, lat)

class ZoomButtons(MDBoxLayout):
    def __init__(self, mapview, **kwargs):
        super().__init__(**kwargs)
        self.mapview = mapview
    def zoom_in(self):
        if self.mapview.zoom < 20:  
            self.mapview.zoom += 1

    def zoom_out(self):
        if self.mapview.zoom > 1:  
            self.mapview.zoom -= 1
            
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
        