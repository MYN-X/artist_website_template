import json


def test_fullscreen_linktree_renders_profile_custom_and_streaming_links(client):
    from artist_portfolio import app as app_module
    from artist_portfolio.models import LinktreeConfig, LinktreeLink, MediaConfig, Ui

    with client.application.app_context():
        app_module.db.session.add(
            Ui(default_ui=False, modernist_ui=False, fullscreen_ui=True)
        )
        app_module.db.session.add(
            LinktreeConfig(
                avatar="A",
                handle="@artist",
                bio="Independent artist and songwriter.",
                email="artist@example.com",
            )
        )
        app_module.db.session.add(
            LinktreeLink(
                text="Official store",
                url="https://example.com/store",
                is_secondary=True,
                order=1,
            )
        )
        app_module.db.session.add(
            MediaConfig(
                key="streaming",
                value=json.dumps(
                    {"spotify": "https://open.spotify.com/artist/example"}
                ),
            )
        )
        app_module.db.session.commit()

    response = client.get("/linktree")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert page.count('class="slide ') == 2
    assert "ACROSS" in page
    assert "Independent artist and songwriter." in page
    assert "Official store" in page
    assert "https://example.com/store" in page
    assert "Spotify" in page
    assert "https://open.spotify.com/artist/example" in page
    assert "artist@example.com" in page
    assert "fullscreen-linktree-page" in page
    assert "/linktree/static/fullscreen_css/linktree.css" in page
    assert "fullscreen_script.js" in page

    stylesheet = client.get("/linktree/static/fullscreen_css/linktree.css")
    assert stylesheet.status_code == 200
    assert b".linktree-platform-grid" in stylesheet.data

    spotify_icon = client.get("/media/static/img/icons8-spotify-48.png")
    assert spotify_icon.status_code == 200


def test_fullscreen_linktree_empty_state_does_not_show_default_email(client):
    from artist_portfolio import app as app_module
    from artist_portfolio.models import Ui

    with client.application.app_context():
        app_module.db.session.add(
            Ui(default_ui=False, modernist_ui=False, fullscreen_ui=True)
        )
        app_module.db.session.commit()

    response = client.get("/linktree")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Links are being gathered." in page
    assert "example@gmail.com" not in page
