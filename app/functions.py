from kivy.uix.popup import Popup
from kivy.uix.label import Label
from owslib.wfs import WebFeatureService
import re
import requests


WFS_URL = "https://mapy.geoportal.gov.pl/wss/ext/KrajowaIntegracjaNumeracjiAdresowej"


def remove_prefixes(s):
    s = s.strip() 
    return re.sub(r"^ul\.?|ulica|al\.?|aleja|pl\.?|plac\s*", '', s, flags=re.I)


def verify_location(town, postal_code, streets = None):
    

    try:
        wfs = WebFeatureService(url=WFS_URL, version="1.1.0")

        filter_town_post = f"""
            <Filter>
                <And>
                    <PropertyIsEqualTo>
                        <PropertyName>ms:miejscowosc</PropertyName>
                        <Literal>{town}</Literal>
                    </PropertyIsEqualTo>
                    <PropertyIsEqualTo>
                        <PropertyName>ms:kod</PropertyName>
                        <Literal>{postal_code}</Literal>
                    </PropertyIsEqualTo>
                </And>
            </Filter>
        """
        response = wfs.getfeature(
            typename="ms:prg-adresy",
            filter=filter_town_post
        )
        response_text = response.read().decode("utf-8")
        #print(response_text)

        if "<gml:featureMember" not in response_text:
            return False, f"Town {town} or postal code {postal_code} are incorrect"
        
        if streets:        
            available_streets = re.findall(r"<ms:ulica>(.*?)</ms:ulica>", response_text)
            available_streets = list(dict.fromkeys(filter(None, available_streets)))
            #print(available_streets)
            wrong_streets = [s for s in streets if s not in available_streets]
            if wrong_streets:
                return False, f"These streets are incorrect: {', '.join(wrong_streets)}"
        return True, ""
    
    except requests.exceptions.ConnectionError:
        return False, "Brak połączenia z internetem"

    except Exception as e:
        return False, f"{e}"


def show_popup(title, message):
    popup = Popup(title=title,
                      content=Label(text=message),
                      size_hint=(0.8, 0.3))
    popup.open()

def switch_screen(screen_manager, screen_name):
    screen_manager.current = screen_name

