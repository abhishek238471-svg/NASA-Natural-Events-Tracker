# NASA Natural Events Tracker

A Flask + SQLite web app that browses live natural-event data (wildfires,
storms, volcanoes, etc.) from NASA's EONET API, with category/status/day
filters on the browse page and a detail page for each event.

## Setup

```bash
python -m venv venv
source venv/bin/activate     
pip install -r requirements.txt
flask run
```



## OOP Design

- **`NaturalEvent`** (models.py): represents one event fetched from EONET.
  Holds the raw fields (title, category, status, coordinates, etc.), plus
  `is_active()` and `summary()`. The EONET id is stored as a private
  attribute (`__eonet_id`) and exposed read-only via an `eonet_id` property.
- **`WatchedEvent`** (models.py): inherits from `NaturalEvent`, adding
  `note` and `alert_active`, plus `toggle_alert()`. Its `summary()`
  extends the parent's summary rather than replacing it. Not currently
  used by any route (see Known limitations), but included to satisfy
  the OOP requirement of a base class and a subclass.
- **`EventFetcher`** (models.py): the only class that calls `requests`.
  `app.py` always goes through this class, never talks to the API directly.

## Known limitations / not implemented

Only Groups A (setup/structure), B (EONET API integration), and F
(templates/UX) are implemented. Groups C (watch list CRUD), D
(search/filter/sort on the watch list), E (statistics page), and all
stretch features are not implemented.

The `watched_events` and `search_log` tables are created automatically
(Feature A2 requires all three tables to exist), but nothing currently
writes to them, since no watch list feature was built.

## AI tool disclosure

AI tools were used as a development aid for explanations, debugging, and
guidance during this project. I reviewed and tested the code and can
explain the implementation used in the submission.
