import pytest


def _login(client, email="admin@example.com", password="change-me-now"):
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def test_add_and_delete_skill(client):
    # login first
    r = _login(client)
    assert r.status_code == 200

    # add skill
    resp = client.post("/add skill", json={"new skill": "Guitar"})
    assert resp.status_code == 201
    assert resp.json["message"] == "skill added"
    skill = resp.json["skill"]
    assert "id" in skill

    # delete skill
    sid = skill["id"]
    resp2 = client.post(f"/delete skill/{sid}")
    assert resp2.status_code == 200
    assert resp2.json["message"] == "Skill deleted"


def test_update_portfolio_appearance(client):
    _login(client)

    response = client.post(
        "/update/appearance",
        json={"ui": "modernist", "theme": "dark"},
    )

    assert response.status_code == 200
    assert response.json["success"] is True
    assert response.json["appearance"] == {
        "modernist_ui": True,
        "default_ui": False,
        "theme": "dark-mode",
    }

    dashboard = client.get("/admin/dashboard")
    assert dashboard.status_code == 200
    assert b'value="modernist"' in dashboard.data
    assert b'value="dark"' in dashboard.data


def test_login_form_csrf_token_allows_admin_login(client):
    import re

    client.application.config["WTF_CSRF_ENABLED"] = True
    login_page = client.get("/login")
    assert login_page.status_code == 200

    match = re.search(
        rb'name="csrf_token" value="([^"]+)"', login_page.data
    )
    assert match is not None

    response = client.post(
        "/login",
        data={
            "email": "admin@example.com",
            "password": "change-me-now",
            "csrf_token": match.group(1).decode(),
        },
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/admin%20dashboard")


def test_update_name_accepts_dashboard_csrf_token(client):
    import re
    from artist_portfolio.app import db
    from artist_portfolio.models import User

    _login(client)
    client.application.config["WTF_CSRF_ENABLED"] = True
    dashboard = client.get("/admin dashboard")
    assert dashboard.status_code == 200

    match = re.search(
        rb'<meta name="csrf-token" content="([^"]+)">', dashboard.data
    )
    assert match is not None
    csrf_token = match.group(1).decode()

    rejected = client.post(
        "/update name", json={"updated name": "New Artist Name"}
    )
    assert rejected.status_code == 400

    response = client.post(
        "/update name",
        json={"updated name": "New Artist Name"},
        headers={"X-CSRFToken": csrf_token},
    )
    assert response.status_code == 201
    assert response.json["message"] == "Name updated"

    with client.application.app_context():
        assert User.query.first().name == "New Artist Name"


def test_dashboard_renders_notification_helper_targets(client):
    _login(client)
    response = client.get("/admin dashboard")

    assert response.status_code == 200
    assert b'id="notification-container"' in response.data
    assert b'id="notification"' in response.data


def test_totp_login_redirects_to_admin_dashboard(client):
    import pyotp
    from artist_portfolio.app import db
    from artist_portfolio.models import Admin

    secret = pyotp.random_base32()
    with client.application.app_context():
        admin = Admin.query.filter_by(email="admin@example.com").first()
        admin_id = admin.uid
        admin.totp_secret = secret
        admin.totp_enabled = True
        db.session.commit()

    with client.session_transaction() as session:
        session["pending_admin_id"] = admin_id

    response = client.post(
        "/login/totp",
        data={"code": pyotp.TOTP(secret).now()},
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/admin%20dashboard")


def test_create_blog_and_service(client):
    _login(client)

    # create blog
    b = client.post(
        "/create blog",
        json={"title": "My Post", "excerpt": "Short", "content": "Full content"},
    )
    assert b.status_code == 201
    assert b.json["message"] == "Blog created"

    # create service
    s = client.post(
        "/create service",
        json={"title": "Mixing", "description": "Pro mixing service"},
    )
    assert s.status_code == 201
    assert "service" in s.json


def test_create_event_and_update_password_and_email(client):
    _login(client)

    # create event
    e = client.post(
        "/create event",
        json={"title": "Show", "date": "2026-03-01", "location": "Town Hall"},
    )
    assert e.status_code == 201
    assert e.json["message"] == "Event created"

    # update password
    pw = client.post(
        "/update password",
        json={"old_password": "change-me-now", "new_password": "newpass123"},
    )
    assert pw.status_code == 200
    assert pw.json["message"] == "password updated"

    # update email using new password
    em = client.post(
        "/update email",
        json={"password": "newpass123", "new_email": "admin2@example.com"},
    )
    assert em.status_code == 200
    assert em.json["message"] == "Email updated"


def test_add_expertise_and_testimonial_and_linktree(client):
    _login(client)

    # add expertise
    ex = client.post(
        "/add-expertise",
        json={"expertise": "Production", "desc": "Studio work", "icon": "🎧"},
    )
    assert ex.status_code == 201
    assert "exp_id" in ex.json

    # add testimonial
    t = client.post(
        "/add-testimonial",
        json={
            "artist_name": "Alex",
            "testimonial": "Great work",
            "artist_social_link": "https://twitter.com/alex",
        },
    )
    assert t.status_code == 201
    assert t.json["message"] == "New testimonial successfully added."

    # create linktree link
    l = client.post(
        "/create linktree link",
        json={"text": "Listen", "url": "https://spotify.com"},
    )
    assert l.status_code == 201
    assert l.json["message"] == "Link created successfully"


def test_upload_gallery_image_success(client):
    from io import BytesIO
    from PIL import Image

    _login(client)

    image_data = BytesIO()
    Image.new("RGB", (2, 2), color="red").save(image_data, format="PNG")
    image_data.seek(0)

    resp = client.post(
        "/upload gallery image",
        data={"image": (image_data, "test.png"), "title": "Test Image"},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 201
    assert resp.json["message"] == "Image uploaded"
    assert "item" in resp.json
    assert resp.json["item"]["title"] == "Test Image"


def test_upload_gallery_image_no_file(client):
    _login(client)

    resp = client.post("/upload gallery image", data={})
    assert resp.status_code == 400
    assert resp.json["message"] == "No file part"


def test_upload_gallery_image_invalid_type(client):
    from io import BytesIO

    _login(client)

    # Try uploading an invalid file type
    file_data = BytesIO(b"invalid content")
    file_data.seek(0)

    resp = client.post(
        "/upload gallery image",
        data={"image": (file_data, "test.txt")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 400
    assert resp.json["message"] == "Invalid file type"


def test_upload_gallery_image_rejects_invalid_image_content(client):
    from io import BytesIO

    _login(client)
    resp = client.post(
        "/upload gallery image",
        data={"image": (BytesIO(b"not actually an image"), "spoof.png")},
        content_type="multipart/form-data",
    )

    assert resp.status_code == 400
    assert resp.json["message"] == "Uploaded file is not a valid supported image."


def test_upload_gallery_image_rejects_mismatched_extension(client):
    from io import BytesIO
    from PIL import Image

    _login(client)
    image_data = BytesIO()
    Image.new("RGB", (2, 2), color="blue").save(image_data, format="PNG")
    image_data.seek(0)

    resp = client.post(
        "/upload gallery image",
        data={"image": (image_data, "spoof.jpg")},
        content_type="multipart/form-data",
    )

    assert resp.status_code == 400
    assert resp.json["message"] == "File extension does not match image content."


def test_upload_gallery_image_rejects_oversized_file(client):
    from io import BytesIO
    from artist_portfolio.upload_validation import MAX_IMAGE_SIZE

    _login(client)
    resp = client.post(
        "/upload gallery image",
        data={"image": (BytesIO(b"x" * (MAX_IMAGE_SIZE + 1)), "large.png")},
        content_type="multipart/form-data",
    )

    assert resp.status_code == 413
    assert "8 MiB" in resp.json["message"]


def test_add_gallery_video(client):
    _login(client)

    resp = client.post(
        "/add gallery video",
        json={"url": "https://youtube.com/watch?v=test", "title": "My Video"},
    )
    assert resp.status_code == 201
    assert resp.json["message"] == "Video added"
    assert resp.json["item"]["url"] == "https://youtube.com/watch?v=test"


def test_add_gallery_video_no_url(client):
    _login(client)

    resp = client.post("/add gallery video", json={"title": "No URL"})
    assert resp.status_code == 400
    assert resp.json["message"] == "URL required"


def test_delete_gallery_item(client):
    from io import BytesIO
    from PIL import Image

    _login(client)

    # First, add a gallery item
    image_data = BytesIO()
    Image.new("RGB", (2, 2), color="green").save(image_data, format="PNG")
    image_data.seek(0)

    add_resp = client.post(
        "/upload gallery image",
        data={"image": (image_data, "delete_test.png")},
        content_type="multipart/form-data",
    )
    assert add_resp.status_code == 201
    item_id = add_resp.json["item"]["id"]

    # Now delete it
    del_resp = client.post(f"/delete gallery item/{item_id}")
    assert del_resp.status_code == 200
    assert del_resp.json["message"] == "Item deleted"


def test_update_album_replaces_tracks_and_links(client):
    import json
    from artist_portfolio.app import db
    from artist_portfolio.models import Album, AlbumTrack, AlbumStreamingLink

    _login(client)
    with client.application.app_context():
        album = Album(album_name="Before", artist_name="Artist")
        album.tracklist.append(
            AlbumTrack(track_number=1, track_name="Old track")
        )
        album.streaming_links.append(
            AlbumStreamingLink(platform="Spotify", url="https://old.example")
        )
        db.session.add(album)
        db.session.commit()
        album_id = album.id

    response = client.patch(
        "/update/album",
        data={
            "data": json.dumps({
                "album-info": {
                    "album-id": album_id,
                    "album-name": "After",
                    "artist-name": "Artist",
                },
                "tracks": [
                    {
                        "track_number": 1,
                        "track_name": "New track",
                        "duration": "4:45",
                    }
                ],
                "links": [
                    {"platform": "Spotify", "url": "https://new.example"}
                ],
            })
        },
    )

    assert response.status_code == 200
    with client.application.app_context():
        album = db.session.get(Album, album_id)
        assert [(track.track_number, track.track_name) for track in album.tracklist] == [
            (1, "New track")
        ]
        assert [(link.platform, link.url) for link in album.streaming_links] == [
            ("Spotify", "https://new.example")
        ]


def test_delete_album_removes_its_tracks_and_links(client):
    from artist_portfolio.app import db
    from artist_portfolio.models import Album, AlbumTrack, AlbumStreamingLink

    _login(client)
    with client.application.app_context():
        album = Album(album_name="To delete", artist_name="Artist")
        album.tracklist.append(
            AlbumTrack(track_number=1, track_name="Track")
        )
        album.streaming_links.append(
            AlbumStreamingLink(platform="Spotify", url="https://example.com")
        )
        db.session.add(album)
        db.session.commit()
        album_id = album.id
        track_id = album.tracklist[0].id
        link_id = album.streaming_links[0].id

    response = client.delete(
        "/delete/album",
        json={"album_id": album_id},
    )

    assert response.status_code == 200
    assert response.json["message"] == "Album deleted"
    with client.application.app_context():
        assert db.session.get(Album, album_id) is None
        assert db.session.get(AlbumTrack, track_id) is None
        assert db.session.get(AlbumStreamingLink, link_id) is None


def test_delete_album_rejects_invalid_id(client):
    _login(client)

    response = client.delete("/delete/album", json={"album_id": "not-an-id"})

    assert response.status_code == 400
    assert response.json["message"] == "Invalid album identifier"


def test_manage_media_paginates_albums(client):
    from artist_portfolio.app import db
    from artist_portfolio.models import Album

    _login(client)
    with client.application.app_context():
        db.session.add_all([
            Album(album_name=f"Paginated album {index}", artist_name="Artist")
            for index in range(11)
        ])
        db.session.commit()

    first_page = client.get("/manage/media")
    assert first_page.status_code == 200
    first_page_html = first_page.get_data(as_text=True)
    assert first_page_html.count('data-album-id=') == 10
    assert "Paginated album 10" in first_page_html
    assert "Paginated album 0" not in first_page_html
    assert "Page 1 of 2" in first_page_html

    second_page = client.get("/manage/media?page=2")
    assert second_page.status_code == 200
    second_page_html = second_page.get_data(as_text=True)
    assert second_page_html.count('data-album-id=') == 1
    assert "Paginated album 0" in second_page_html
    assert "Page 2 of 2" in second_page_html

    out_of_range_page = client.get("/manage/media?page=99")
    assert out_of_range_page.status_code == 200
    assert "Page 2 of 2" in out_of_range_page.get_data(as_text=True)


def test_create_admin_cli_requires_strong_password(client):
    from werkzeug.security import check_password_hash
    from artist_portfolio.app import db
    from artist_portfolio.models import Admin

    app = client.application
    with app.app_context():
        Admin.query.delete()
        db.session.commit()

    runner = app.test_cli_runner()
    weak_result = runner.invoke(
        args=["create-admin"],
        input="owner@example.com\nshort\nshort\n",
    )
    assert weak_result.exit_code != 0
    assert "at least 16 characters" in weak_result.output

    password = "correct-horse-battery-staple-2026"
    result = runner.invoke(
        args=["create-admin"],
        input=f"owner@example.com\n{password}\n{password}\n",
    )
    assert result.exit_code == 0
    assert "Admin account created." in result.output

    with app.app_context():
        admin = Admin.query.filter_by(email="owner@example.com").first()
        assert admin is not None
        assert check_password_hash(admin.password, password)
