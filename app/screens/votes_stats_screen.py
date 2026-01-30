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
from kivy.uix.widget import Widget
import datetime
from zoneinfo import ZoneInfo
from kivy.utils import get_color_from_hex


Builder.load_file("kivy/votes_stats_screen.kv")

class VoteStatsScreen(MDScreen):
    vote_data= ObjectProperty({})

    def on_pre_enter(self):
        self.current_user = App.get_running_app().current_user
        self.vote_data = App.get_running_app().current_vote_stats
        if not self.current_user or self.current_user.get('role') != 'admin':
            self.manager.current = 'start'
        else:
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
            patches, texts, autotexts = ax.pie(sizes, labels=None, autopct='%1.1f%%', startangle=90, colors=cols)
            ax.legend(
                patches,
                labels,
                title="Status głosowania",
                loc="upper center",
                ncol=1,
                bbox_to_anchor=(0.5, 0)
            )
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

                        legend = Legend()
                        legend.generate_legend(counts.values())
                        zoom_buttons = ZoomButtons(mapview)

                        mapview.add_layer(heat_layer)
                        summary.add_widget(mapview)
                        summary.add_widget(zoom_buttons)
                        summary.add_widget(legend)


                    elif self.vote_data['type'] == "kalendarz":

                        selected_days = calendar_summary(vote_id)
                        selected_days = {datetime.datetime.strptime(k, "%Y-%m-%d").date(): v 
                        for k, v in selected_days.items()}
                        calendar_widget = Calendar(selected_days = selected_days, year = 2025, month = 10)
                        legend = Legend()
                        legend.generate_legend(selected_days.values())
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


    def reposition(self):
        self.canvas.clear()
        with self.canvas:
            if not self.locations:
                return

            counts_set = set()
            for idx, coords in self.locations.items():
                val = self.counts.get(idx, 0)
                if val in counts_set:
                    continue
                else:
                    counts_set.add(val)

            counts_no_duplicates = list(counts_set)
            sorted_counts = sorted(counts_no_duplicates)
            if len(sorted_counts) > 5:
                sorted_counts.pop()
                top_vals = {val: i for i, val in enumerate(sorted_counts)}
            else:
                top_vals = {val: i for i, val in enumerate(sorted_counts)}
            for idx, coords in self.locations.items():
                val = self.counts.get(idx, 0)
                if val == 0 or val not in top_vals:
                    Color(0, 0, 0, 0.6)
                else:
                    colors_rgb = get_palette_rgba(top_vals[val])
                    r, g, b, a = colors_rgb[0], colors_rgb[1], colors_rgb[2], colors_rgb[3]
                    Color(r, g, b, a)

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
        self.lat = lat
        self.lon = lon 
        self.center_on(self.lat, self.lon)
        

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

    def update_colors(self):
        if not self.selected_days:
            return

        year = self.active_date[2]
        month = self.active_date[1]
        current_screen = self.sm.current_screen
        if not current_screen:
            return

        selected_days_vals = list(set(self.selected_days.values()))
        sorted_days_vals = sorted(selected_days_vals)
        if len(sorted_days_vals) > 5:
            sorted_days_vals.pop()
            top_vals = {val: i for i, val in enumerate(sorted_days_vals)}
        else:
            top_vals = {val: i for i, val in enumerate(sorted_days_vals)}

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

            if count == 0 or count not in top_vals:
                widget.background_color = (1, 1, 1, 1)
                widget.color = (0, 0, 0, 1)
            else:
                widget.background_color = get_palette(top_vals[count])
                widget.color = (0, 0, 0, 1)


    def go_prev(self, inst):
        super().go_prev(inst)
        self.update_colors()

    def go_next(self, inst):
        super().go_next(inst)
        self.update_colors()


class Legend(MDBoxLayout):
    def generate_legend(self, votes_data):
        self.ids.color_bar.clear_widgets()

        votes_data_no_duplicates = list(set(votes_data))
        sorted_votes = sorted(votes_data_no_duplicates)
        total_count = len(sorted_votes)


        for i, votes in enumerate(sorted_votes):
            distance_from_top = total_count - 1 - i

            if distance_from_top == 0: color_hex = get_palette(0)
            elif distance_from_top == 1: color_hex = get_palette(1)
            elif distance_from_top == 2: color_hex = get_palette(2)
            elif distance_from_top == 3: color_hex = get_palette(3)
            else: color_hex = get_palette(4)

            segment_container = MDBoxLayout(orientation='vertical', spacing="2dp")

            color_box = Widget(size_hint_y=None, height="20dp")
            with color_box.canvas.before:
                Color(rgba=get_color_from_hex(color_hex))
                rect = Rectangle(pos=color_box.pos, size=color_box.size)

            def update_rect(instance, value, r=rect):
                r.pos = instance.pos
                r.size = instance.size
            color_box.bind(pos=update_rect, size=update_rect)

            vote_label = MDLabel(
                text=str(votes),
                halign="center",
                font_style="Caption",
                theme_text_color="Secondary",
                size_hint_y=None,
                height="15dp"
            )

            segment_container.add_widget(color_box)
            segment_container.add_widget(vote_label)

            self.ids.color_bar.add_widget(segment_container)

class SummaryText(MDLabel):
    text = StringProperty()
        

def get_palette(idx):
    palette = [
        "#E74C3C",
        "#3498DB",
        "#2ECC71",
        "#F1C40F",
        "#95A5A6"
    ]
    if idx > len(palette) - 1:
        return palette[len(palette) - 1]
    return palette[idx]

def get_palette_rgba(idx):
    palette = {
        0: [231/255, 76/255, 60/255, 0.6],
        1: [52/255, 152/255, 219/255, 0.6],
        2: [46/255, 204/255, 113/255, 0.6],
        3: [241/255, 196/255, 15/255, 0.6],
        4: [149/255, 165/255, 166/255, 0.6]
    }

    if idx > len(palette) - 1:
        return palette[len(palette) - 1]
    return palette[idx]