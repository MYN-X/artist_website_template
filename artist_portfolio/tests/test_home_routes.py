from datetime import date, timedelta


def test_index_renders(client):
    resp = client.get("/")
    assert resp.status_code == 200
    data = resp.get_data(as_text=True)
    # The user's name is uppercased in the template context
    assert "ARTIST NAME" in data


def test_home_alias_renders(client):
    resp = client.get("/Home")
    assert resp.status_code == 200


def test_index_lists_upcoming_events_and_excludes_past_events(client):
    from artist_portfolio import app as app_module
    from artist_portfolio.models import Event, Ui

    with client.application.app_context():
        ui = Ui.query.first()
        ui.default_ui = False
        ui.fullscreen_ui = True
        app_module.db.session.add_all(
            [
                Event(
                    title="Upcoming Showcase",
                    date=date.today() + timedelta(days=5),
                    location="Durban",
                ),
                Event(
                    title="Past Showcase",
                    date=date.today() - timedelta(days=5),
                    location="Cape Town",
                ),
            ]
        )
        app_module.db.session.commit()

    response = client.get("/")
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Upcoming Showcase" in page
    assert "Durban" in page
    assert "Past Showcase" not in page
