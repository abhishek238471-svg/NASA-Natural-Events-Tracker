

import requests

BASE_URL = "https://eonet.gsfc.nasa.gov/api/v3"


class NaturalEvent:


    def __init__(self, eonet_id, title, category, status,
                 latitude=None, longitude=None, event_date=None,
                 magnitude=None, mag_unit=None, source_url=None):

        self.__eonet_id = eonet_id

        self.title = title
        self.category = category
        self.status = status
        self.latitude = latitude
        self.longitude = longitude
        self.event_date = event_date
        self.magnitude = magnitude
        self.mag_unit = mag_unit
        self.source_url = source_url

    @property
    def eonet_id(self):

        return self.__eonet_id

    def is_active(self):

        return self.status == "open"

    def summary(self):

        state = "ACTIVE" if self.is_active() else "closed"
        return f"[{self.category}] {self.title} - {state}"

    @classmethod
    def from_api(cls, data):

        categories = data.get("categories") or []
        category = categories[0]["title"] if categories else "Unknown"


        geometry = data.get("geometry") or []
        lat = lon = None
        event_date = None
        magnitude = None
        mag_unit = None
        if geometry:
            first = geometry[0]
            coords = first.get("coordinates")
            if coords and len(coords) >= 2:

                lon, lat = coords[0], coords[1]

            if first.get("date"):
                event_date = first["date"][:10]
            magnitude = first.get("magnitudeValue")
            mag_unit = first.get("magnitudeUnit")

        sources = data.get("sources") or []
        source_url = sources[0]["url"] if sources else None

        status = "closed" if data.get("closed") else "open"

        return cls(
            eonet_id=data["id"],
            title=data["title"],
            category=category,
            status=status,
            latitude=lat,
            longitude=lon,
            event_date=event_date,
            magnitude=magnitude,
            mag_unit=mag_unit,
            source_url=source_url,
        )


class WatchedEvent(NaturalEvent):


    def __init__(self, eonet_id, title, category, status,
                 latitude=None, longitude=None, event_date=None,
                 magnitude=None, mag_unit=None, source_url=None,
                 note="", alert_active=False, db_id=None):

        super().__init__(eonet_id, title, category, status,
                          latitude, longitude, event_date,
                          magnitude, mag_unit, source_url)
        self.note = note
        self.alert_active = alert_active
        self.db_id = db_id  # the row's primary key in our SQLite table

    def toggle_alert(self):

        self.alert_active = not self.alert_active
        return self.alert_active

    def summary(self):

        base = super().summary()
        if self.note:
            base += f" | note: {self.note}"
        if self.alert_active:
            base += " | ALERT ON"
        return base


class EventFetcher:


    def fetch_events(self, status="open", category=None, days=30, limit=50):

        params = {"status": status, "limit": limit, "days": days}
        if category:
            params["category"] = category

        response = requests.get(f"{BASE_URL}/events", params=params, timeout=10)
        response.raise_for_status()  # raises an error if NASA's server failed
        raw_events = response.json()["events"]

        return [NaturalEvent.from_api(e) for e in raw_events]

    def fetch_event(self, eonet_id):

        response = requests.get(f"{BASE_URL}/events/{eonet_id}", timeout=10)
        response.raise_for_status()
        return NaturalEvent.from_api(response.json())

    def fetch_categories(self):

        response = requests.get(f"{BASE_URL}/categories", timeout=10)
        response.raise_for_status()
        return response.json()["categories"]