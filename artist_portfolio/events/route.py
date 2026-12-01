from datetime import date, time
from flask import render_template, Blueprint
from ..models import Event, User, Client, get_ui_appearance
import logging

events = Blueprint(
    'events',
    __name__,
    template_folder='./../templates',
    static_folder='./../templates/events',
    static_url_path='/events/static'
)

@events.route('/events')
def events_route():

    ga_id = Client.query.filter_by(name='oom_dass').first()
    ga_id = ga_id.ga4_measurement_id if ga_id else None
    
    user = User.query.first()
    name = user.name.upper() if user else "ARTIST"
    events_list = Event.query.order_by(Event.date.desc()).all()
    today = date.today()
    upcoming_events = sorted(
        (event for event in events_list if event.date >= today),
        key=lambda event: (event.date, event.time or time.min),
    )
    past_events = [event for event in events_list if event.date < today]

    appearance = get_ui_appearance()
    modernist_ui = appearance["modernist_ui"]
    default_ui = appearance["default_ui"]
    fullscreen_ui = appearance["fullscreen_ui"]
    theme = appearance["theme"]
    
    return render_template('events.html', 
                           events=events_list, 
                           name=name, 
                           ga_id=ga_id,
                           modernist_ui=modernist_ui,
                           default_ui=default_ui,
                           fullscreen_ui=fullscreen_ui,
                           upcoming_events=upcoming_events,
                           past_events=past_events,
                           theme=theme)