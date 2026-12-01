def test_fullscreen_about_page_renders_editorial_slides(client):
    from artist_portfolio import app as app_module
    from artist_portfolio.models import FoundationAbout, HeroAbout, Journey, Ui

    with client.application.app_context():
        app_module.db.session.add(
            Ui(default_ui=False, modernist_ui=False, fullscreen_ui=True)
        )
        app_module.db.session.add_all(
            [
                HeroAbout(
                    hero_title="Behind the sound",
                    hero_brief="An introduction to the artist's creative path.",
                ),
                FoundationAbout(
                    title="First notes",
                    paragraphs="A story shaped by music and discovery.",
                ),
                Journey(year=2021, desc="Released the first independent record."),
            ]
        )
        app_module.db.session.commit()

    response = client.get("/about")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert page.count('class="slide ') == 4
    assert "Behind the sound" in page
    assert "First notes" in page
    assert "2021" in page
    assert "fullscreen-about-page" in page
    assert "/about/static/fullscreen_css/about.css" in page
    assert "/home/static/fullscreen_script.js" in page
