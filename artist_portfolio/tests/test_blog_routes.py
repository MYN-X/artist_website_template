from datetime import datetime, timedelta


def test_fullscreen_blog_renders_archive_search_and_pagination(client):
    from artist_portfolio import app as app_module
    from artist_portfolio.models import Blog, Ui

    with client.application.app_context():
        app_module.db.session.add(
            Ui(default_ui=False, modernist_ui=False, fullscreen_ui=True)
        )
        app_module.db.session.add_all(
            [
                Blog(
                    title=f"Journal entry {index}",
                    excerpt=f"Notes about creative process {index}.",
                    content="Entry content",
                    date=datetime.now() - timedelta(days=index),
                    reading_time=4,
                )
                for index in range(3)
            ]
        )
        app_module.db.session.commit()

    response = client.get("/blog")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert page.count('class="slide ') == 2
    assert "LATEST" in page
    assert "FROM THE" in page
    assert "Journal entry" in page
    assert "postSearch" in page
    assert "Next" in page
    assert "fullscreen-blog-page" in page
    assert "/all_blogs/static/fullscreen_css/blog.css" in page
    assert "/home/static/fullscreen_script.js" in page

    stylesheet = client.get("/all_blogs/static/fullscreen_css/blog.css")
    script = client.get("/all_blogs/static/fullscreen_script.js")
    assert stylesheet.status_code == 200
    assert b".blog-entry" in stylesheet.data
    assert script.status_code == 200
    assert b"filterPosts" in script.data
