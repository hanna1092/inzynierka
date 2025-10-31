from mapview import MapMarker, MapLayer
from kivy.graphics import Color, Line

class PolygonLayer(MapLayer):
    def __init__(self, points, map_view, color=(1, 0, 0, 0.3), **kwargs):
        super().__init__(**kwargs)
        self.points = points
        self.map_view = map_view
        self.color = color

    def reposition(self):
        self.canvas.clear()
        if len(self.points) < 2:
            return
        screen_points = []
        for lat, lon in self.points:
            x, y = self.map_view.get_window_xy_from(lat, lon, self.map_view.zoom)
            screen_points.extend([x, y])
            
        lat0, lon0 = self.points[0]
        x0, y0 = self.map_view.get_window_xy_from(lat0, lon0, self.map_view.zoom)
        screen_points.extend([x0, y0])
        with self.canvas:
            Color(*self.color)
            Line(points=screen_points, width=2)

def add_marker(map_view, lat, lon, source="mapview/icons/marker.png"):
    marker = MapMarker(lat=lat, lon=lon, source=source)
    map_view.add_marker(marker)
    return marker

def get_polygon_center(points):
    if not points:
        return None
    lat_sum = sum(lat for lat, lon in points)
    lon_sum = sum(lon for lat, lon in points)
    n = len(points)
    return (lat_sum / n, lon_sum / n)