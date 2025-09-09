from kivy.uix.popup import Popup
from kivy.uix.label import Label
from owslib.wfs import WebFeatureService
import json

WFS_URL = "https://mapy.geoportal.gov.pl/wss/ext/KrajowaIntegracjaNumeracjiAdresowej"


def verify_location(town, postal_code, street = None):
   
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

        if "<gml:featureMember" not in response_text:
            return False, f"Town {town} or postal code {postal_code} are incorrect"
        
        if street:
            filter_street = f"""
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
                        <PropertyIsEqualTo>
                            <PropertyName>ms:ulica</PropertyName>
                            <Literal>{street}</Literal>
                        </PropertyIsEqualTo>
                    </And>
                </Filter>
            """
            response_street = wfs.getfeature(
                typename="ms:prg-adresy",
                filter=filter_street
            )
            response_text_street = response_street.read().decode("utf-8")

            if "gml:featureMember" not in response_text_street and "<wfs:member" not in response_text_street:
                return False, f"Street {street} is incorrect"

        return True, ""

    except Exception as e:
        return False, f"Błąd podczas weryfikacji: {e}"


def show_popup(title, message):
    popup = Popup(title=title,
                      content=Label(text=message),
                      size_hint=(0.8, 0.3))
    popup.open()

