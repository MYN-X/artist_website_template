from datetime import date, time, timedelta


def test_fullscreen_events_page_separates_upcoming_and_past_events(client):
    from artist_portfolio import app as app_module
    from artist_portfolio.models import Event, Ui

    with client.application.app_context():
        app_module.db.session.add(
            Ui(default_ui=False, modernist_ui=False, fullscreen_ui=True)
        )
        app_module.db.session.add_all(
            [
                Event(
                    title="Upcoming Showcase",
                    description="An evening performance.",
                    date=date.today() + timedelta(days=4),
                    time=time(19, 30),
                    location="Durban",
                ),
                Event(
                    title="Past Workshop",
                    description="A songwriting workshop.",
                    date=date.today() - timedelta(days=4),
                    location="Cape Town",
                ),
            ]
        )
        app_module.db.session.commit()

    response = client.get("/events")
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert page.count('class="slide ') == 2
    assert "EVENTS" in page
    assert "Upcoming Showcase" in page
    assert "Past Workshop" in page
    assert "UPCOMING / 01" in page
    assert "PAST APPEARANCE / 01" in page
    assert "/contact" in page
    assert "fullscreen-events-page" in page
    assert "/events/static/fullscreen_css/events.css" in page
    assert "/home/static/fullscreen_script.js" in page

    stylesheet = client.get("/events/static/fullscreen_css/events.css")
    assert stylesheet.status_code == 200
    assert b".event-entry" in stylesheet.data
