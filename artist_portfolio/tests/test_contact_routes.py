def test_fullscreen_contact_page_renders_form_and_sends_message(client):
    from artist_portfolio import app as app_module
    from artist_portfolio.models import Message, Ui

    with client.application.app_context():
        app_module.db.session.add(
            Ui(default_ui=False, modernist_ui=False, fullscreen_ui=True)
        )
        app_module.db.session.commit()

    response = client.get("/contact")
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert page.count('class="slide ') == 2
    assert "START A" in page
    assert 'id="hireForm"' in page
    assert 'name="nda"' in page
    assert "admin@example.com" in page
    assert "fullscreen-contact-page" in page
    assert "/contact/static/fullscreen_css/contact.css" in page
    assert "/contact/static/fullscreen_script.js" in page

    stylesheet = client.get("/contact/static/fullscreen_css/contact.css")
    script = client.get("/contact/static/fullscreen_script.js")
    assert stylesheet.status_code == 200
    assert b".contact-form" in stylesheet.data
    assert script.status_code == 200
    assert b"form.action" in script.data

    result = client.post(
        "/contact",
        data={
            "name": "Test Sender",
            "email": "sender@example.com",
            "message": "A project inquiry",
            "nda": "on",
        },
        headers={"X-Requested-With": "XMLHttpRequest"},
    )
    assert result.status_code == 200
    assert result.json["success"] is True

    with client.application.app_context():
        saved_message = Message.query.filter_by(email="sender@example.com").one()
        assert saved_message.nda_requested is True
