import json


def test_fullscreen_media_page_renders_all_sections_and_platform_data(client):
    from artist_portfolio import app as app_module
    from artist_portfolio.models import MediaConfig, Ui

    with client.application.app_context():
        app_module.db.session.add(
            Ui(default_ui=False, modernist_ui=False, fullscreen_ui=True)
        )
        app_module.db.session.add_all(
            [
                MediaConfig(
                    key="streaming",
                    value=json.dumps({"spotify": "https://open.spotify.com/artist/example"}),
                ),
                MediaConfig(
                    key="featured_playlist",
                    value="https://open.spotify.com/embed/playlist/example",
                ),
            ]
        )
        app_module.db.session.commit()

    response = client.get("/media")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert page.count('class="slide ') == 4
    assert "STREAMING" in page
    assert "FEATURED" in page
    assert "COMPLETE" in page
    assert "Spotify" in page
    assert "https://open.spotify.com/embed/playlist/example" in page
    assert "fullscreen-media-page" in page
    assert "/media/static/fullscreen_css/media.css" in page
    assert "fullscreen_script.js" in page

    stylesheet = client.get("/media/static/fullscreen_css/media.css")
    assert stylesheet.status_code == 200
    assert b".media-platform-list" in stylesheet.data
