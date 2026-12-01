from datetime import datetime


def test_fullscreen_blog_post_renders_cover_and_article_slides(client):
    from artist_portfolio import app as app_module
    from artist_portfolio.models import Blog, Ui

    with client.application.app_context():
        app_module.db.session.add(
            Ui(default_ui=False, modernist_ui=False, fullscreen_ui=True)
        )
        post = Blog(
            title="A Studio Journal",
            excerpt="Notes from a week in the studio.",
            content="## The process\n\nA few paragraphs about the process.",
            date=datetime(2026, 11, 30),
            reading_time=3,
        )
        app_module.db.session.add(post)
        app_module.db.session.commit()
        post_id = post.id

    response = client.get(f"/blog/{post_id}")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert page.count('class="slide ') == 2
    assert "A Studio Journal" in page
    assert "Notes from a week in the studio." in page
    assert "The process" in page
    assert "Back to journal" in page
    assert "fullscreen-blog-post-page" in page
    assert "/blog_post/static/fullscreen_css/blog-post.css" in page
    assert "/home/static/fullscreen_script.js" in page

    stylesheet = client.get("/blog_post/static/fullscreen_css/blog-post.css")
    assert stylesheet.status_code == 200
    assert b".article-body" in stylesheet.data
