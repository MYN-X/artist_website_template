def test_fullscreen_gallery_renders_filtered_images_and_videos(client):
    from artist_portfolio import app as app_module
    from artist_portfolio.models import Gallery, Ui

    with client.application.app_context():
        app_module.db.session.add(
            Ui(default_ui=False, modernist_ui=False, fullscreen_ui=True)
        )
        app_module.db.session.add_all(
            [
                Gallery(
                    type="image",
                    url="gallery/portrait",
                    cloud_url="https://example.com/portrait.jpg",
                    title="Studio portrait",
                ),
                Gallery(
                    type="video",
                    url="https://youtu.be/abc123xyz00",
                    cloud_url="https://youtu.be/abc123xyz00",
                    title="Live performance",
                ),
            ]
        )
        app_module.db.session.commit()

    response = client.get("/gallery")
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert page.count('class="slide ') == 2
    assert "Studio portrait" in page
    assert "Live performance" in page
    assert 'data-src="https://example.com/portrait.jpg"' in page
    assert 'data-video="abc123xyz00"' in page
    assert "Images" in page
    assert "Video" in page
    assert 'id="galleryLightbox"' in page
    assert "fullscreen-gallery-page" in page
    assert "/gallery/static/fullscreen_css/gallery.css" in page
    assert "/gallery/static/fullscreen_script.js" in page

    stylesheet = client.get("/gallery/static/fullscreen_css/gallery.css")
    script = client.get("/gallery/static/fullscreen_script.js")
    assert stylesheet.status_code == 200
    assert b".gallery-grid" in stylesheet.data
    assert script.status_code == 200
    assert b"openLightbox" in script.data
