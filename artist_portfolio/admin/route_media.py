from datetime import datetime
import json
import os
from pathlib import Path
from flask import Blueprint, render_template, request, flash, redirect, url_for, session, jsonify
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, login_required, current_user
import logging

from ..models import (
    Admin, User, Skills, 
    Blog, ProfileImg, Service, 
    FAQ, Message, Gallery, 
    AboutSection, MediaConfig, 
    Event, LinktreeLink, 
    LinktreeConfig, Singles, 
    Albums, Expertise, HeroAbout, 
    Testimonials, FoundationAbout, 
    Journey, Client, Album, AlbumTrack, AlbumStreamingLink
    )
logging.basicConfig(level=logging.DEBUG)


admin_media = Blueprint(
    "admin_media",
    __name__,
    template_folder="html",
    static_folder="scripts",
    static_url_path="/admin/static"
)

def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS



def _save_media_to_db(media_dict):
    from ..extensions import db
    import json
    try:
        for k, v in media_dict.items():
            entry = MediaConfig.query.filter_by(key=k).first()
            if isinstance(v, (dict, list)):
                value = json.dumps(v, ensure_ascii=False)
            else:
                value = str(v) if v is not None else ''
            if entry:
                entry.value = value
            else:
                entry = MediaConfig(key=k, value=value)
                db.session.add(entry)
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        return False

def _get_media_from_db():
    from ..extensions import db
    import json
    media = {}
    try:
        entries = MediaConfig.query.all()
        for e in entries:
            if e.key in ('streaming', 'eps', 'latest'):
                try:
                    media[e.key] = json.loads(e.value) if e.value else {}
                except Exception:
                    media[e.key] = {}
            else:
                media[e.key] = e.value or ''
    except Exception:
        media = {}
    return media


@admin_media.route('/manage/media')
@login_required
def manage_media():
   
    from ..extensions import db

    config = LinktreeConfig.query.first()
    handle = config.handle if config else ''
    
    media = {}
    # Try DB first
    try:
        entries = MediaConfig.query.all()
        if entries:
            for e in entries:
                if e.key in ('streaming', 'eps', 'latest'):
                    try:
                        media[e.key] = json.loads(e.value) if e.value else {}
                    except Exception:
                        media[e.key] = {}
                else:
                    media[e.key] = e.value or ''
        else:
            # fallback to file.json
            base = os.path.join(os.path.dirname(__file__), '..')
            cfg_path = os.path.join(base, 'file.json')
            try:
                with open(cfg_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    media = data.get('media', {})
            except Exception:
                media = {}
    except Exception:
        media = {}

        # TODO: update which album model is used

    # album = db.session.get(Album, 1)
    # all_albums = Album.query.all()
    # all_albums = Album.query.all()

    stmt = (
        select(Album)
        .options(
            selectinload(Album.tracklist),
            selectinload(Album.streaming_links),
        )
        .order_by(Album.release_date.desc(), Album.id.desc())
    )

    album_page = max(request.args.get("page", default=1, type=int), 1)
    album_pagination = db.paginate(
        stmt,
        page=album_page,
        per_page=10,
        error_out=False,
    )
    if album_pagination.pages and album_page > album_pagination.pages:
        album_pagination = db.paginate(
            stmt,
            page=album_pagination.pages,
            per_page=10,
            error_out=False,
        )
    all_albums = album_pagination.items

    # if album:
    #     print(album.album_name)

    # for track in album.tracklist:
    #     print(track.track_number, track.track_name, track.duration)

    # for link in album.streaming_links:
    #     print(link.platform, link.url)
    print(all_albums)

    singles = Singles.query.all()
    albums = Albums.query.all()

    streaming = media.get('streaming', {})
    featured_playlist = media.get('featured_playlist', '')
    eps = media.get('eps', [])
    latest = media.get('latest', [])
    return render_template('manage_media.html', streaming=streaming, 
                           featured_playlist=featured_playlist, eps=eps, 
                           latest=latest, singles=singles, 
                           albums=albums, handle=handle,
                           all_albums=all_albums,
                           album_pagination=album_pagination,
                           )


@admin_media.route('/update/streaming/links', methods=['POST'])
@login_required
def update_streaming_links():
    data = request.get_json() or {}
    streaming = data.get('streaming', {})
    # Save to DB
    media = _get_media_from_db()
    media['streaming'] = streaming
    ok = _save_media_to_db({'streaming': streaming})
    if ok:
        return {"message": "Streaming links updated"}, 200
    return {"message": "Error saving streaming links"}, 500

@admin_media.route('/update/featured/playlist', methods=['POST'])
@login_required
def update_featured_playlist():
    data = request.get_json() or {}
    playlist = data.get('playlist', '')
    ok = _save_media_to_db({'featured_playlist': playlist})
    if ok:
        return {"message": "Featured playlist updated"}, 200
    return {"message": "Error saving playlist"}, 500


@admin_media.route('/add/album', methods=['POST'])
def add_or_update_album():
    
    from ..extensions import db
    data = request.get_json()

    try:
        released_date = datetime.strptime(
            data.get('released_date'), "%Y-%m-%d"
        ).date()
    except Exception:
        return jsonify({'message': 'Invalid release date'}), 400

    title = data.get('title')
    artist = data.get('artist')
    link = data.get('link')
    buy_link = data.get('buy_link')


    if not all([title, artist, released_date, link]):
        return jsonify({'message': 'Missing fields'}), 400

    album = Albums.query.filter_by(
        title=title,
        artist_name=artist,
        released_date=released_date
    ).first()

    if album:
        #UPDATE
        album.link = link
        album.buy_link = buy_link
        db.session.commit()
        return jsonify({'message': 'Album updated'}), 200

    #CREATE
    album = Albums(
        title=title,
        artist_name=artist,
        released_date=released_date,
        link=link,
        buy_link=buy_link
    )

    db.session.add(album)
    db.session.commit()

    return jsonify({'message': 'Album created'}), 201

@admin_media.route('/delete/album', methods=['POST', 'DELETE'])
@login_required
def delete_album():
    from ..extensions import db

    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        return jsonify({'message': 'Invalid album identifier'}), 400

    album_id = data.get('album_id', data.get('id'))

    if album_id is None:
        title = data.get('title')
        artist = data.get('artist')
        if not all([title, artist]):
            return jsonify({'message': 'Missing album identifier'}), 400

        album = Album.query.filter_by(
            album_name=title,
            artist_name=artist,
        ).first()
        if not album:
            return jsonify({'message': 'Album not found'}), 404
    else:
        if isinstance(album_id, bool) or not isinstance(album_id, (int, str)):
            return jsonify({'message': 'Invalid album identifier'}), 400

        try:
            album_id = int(album_id)
        except (TypeError, ValueError):
            return jsonify({'message': 'Invalid album identifier'}), 400

        if album_id < 1:
            return jsonify({'message': 'Invalid album identifier'}), 400

        album = db.session.get(Album, album_id)
        if not album:
            return jsonify({'message': 'Album not found'}), 404

    try:
        db.session.delete(album)
        db.session.commit()
    except Exception:
        db.session.rollback()
        logging.exception('Failed to delete album')
        return jsonify({'message': 'Failed to delete album'}), 500

    return jsonify({'message': 'Album deleted'}), 200

@admin_media.route('/delete/single', methods=['POST'])
def delete_single():
    from ..extensions import db
    data = request.get_json()

    title = data.get('title')
    artist = data.get('artist')
    album = data.get('album')

    if not all([title, artist, album]):
        return jsonify({'message': 'Missing fields'}), 400

    single = Singles.query.filter_by(
        title=title,
        artist=artist,
        album=album
    ).first()

    if not single:
        return jsonify({'message': 'Single not found'}), 404

    db.session.delete(single)
    db.session.commit()

    return jsonify({'message': 'Single deleted'}), 200


@admin_media.route('/add/single', methods=['POST'])
def add_single():
    from ..extensions import db

    data = request.get_json()

    title = data.get('title')
    artist = data.get('artist')
    album = data.get('album')
    links = data.get('links')
    buy_link = data.get('buy_link')

    if not all([title, artist, album, links]):
        return jsonify({'message': 'Missing fields'}), 400

    #Check if single already exists
    single = Singles.query.filter_by(
        title=title,
        artist_name=artist,
        album=album
    ).first()

    if single:
        #UPDATE
        single.links = links
        single.buy_link = buy_link
        db.session.commit()
        return jsonify({'message': 'Single updated'}), 200

    #CREATE
    new_single = Singles(
        title=title,
        artist_name=artist,
        album=album,
        links=links
    )

    db.session.add(new_single)
    db.session.commit()

    return jsonify({'message': 'Single added'}), 201


@admin_media.route('/add/latest', methods=['POST'])
@login_required
def add_latest():
    data = request.get_json() or {}
    new_latest = data.get('latest')
    print(new_latest)
    if not isinstance(new_latest, list):
        return {"message": "Invalid payload"}, 400
    media = _get_media_from_db()
    latest = media.get('latest', {})
    if not isinstance(latest, dict):
        latest = {}
    
    latest['latest'] = new_latest
    print(latest)
    ok = _save_media_to_db(latest)
    ok = True
    if ok:
        return {"message": "Latest single URLs saved"}, 201
    return {"message": "Error saving latest"}, 500

@admin_media.route("/update/handle", methods=["POST"])
@login_required
def update_handle():
    from ..extensions import db
    data = request.get_json() or {}
    handle = (data.get("handle") or "").strip()
    if not handle:
        return {"message": "Error - Please provide a handle"}, 400 
    print(handle)
    config = LinktreeConfig.query.first()
    if not config:  
        config = LinktreeConfig(handle=handle)
        db.session.add(config)  
    else:
        config.handle = handle  
    db.session.commit()
    return {"message": "Handle updated", "handle": config.handle}, 200

#TODO: Find where this route is used
@admin_media.route('/add eps', methods=['POST'])
@login_required
def add_eps():
    data = request.get_json() or {}
    new_eps = data.get('eps')
    if not isinstance(new_eps, list):
        return {"message": "Invalid payload"}, 400
    media = _get_media_from_db()
    eps = media.get('eps', [])
    if not isinstance(eps, list):
        eps = []
    eps.extend(new_eps)
    ok = _save_media_to_db({'eps': eps})
    if ok:
        return {"message": "EP(s) added"}, 201
    return {"message": "Error saving EPs"}, 500


@admin_media.route('/update/eps', methods=['POST'])
@login_required
def update_eps():
    data = request.get_json() or {}
    eps = data.get('eps')
    if not isinstance(eps, list):
        return {"message": "Invalid payload"}, 400
    ok = _save_media_to_db({'eps': eps})
    if ok:
        return {"message": "EP list updated"}, 200
    return {"message": "Error saving EPs"}, 500


@admin_media.route('/delete/eps/<int:idx>', methods=['DELETE'])
@login_required
def delete_eps(idx):
    media = _get_media_from_db()
    eps = media.get('eps', [])
    if not isinstance(eps, list):
        return {"message": "Index out of range"}, 400
    if 0 <= idx < len(eps):
        eps.pop(idx)
        ok = _save_media_to_db({'eps': eps})
        if ok:
            return {"message": "EP deleted"}, 200
        return {"message": "Error deleting EP"}, 500
    return {"message": "Index out of range"}, 400


@admin_media.route('/save/new-album', methods=['POST'])
@login_required
def save_new_album():

    from ..extensions import db
   
    data_string = request.form.get("data")

    print(f"The album data {data_string}")

    if not data_string:
        return {"message": "No album data provided"}, 400

    try:
        data = json.loads(data_string)
    except json.JSONDecodeError:
        return {"message": "Invalid album data"}, 400

    cover_image = request.files.get("cover_image")

    album_info = data.get("album-info", {})

    title = album_info.get("album-name")
    artist = album_info.get("artist-name")
    released_date_str = album_info.get("release-date")
    description = album_info.get("description")

    tracks = data.get("tracks", [])
    links = data.get("links", [])

    if not all([title, artist, released_date_str]):
        return {"message": "Missing required fields"}, 400

    try:
        released_date = datetime.strptime(
            released_date_str, "%Y-%m-%d"
        ).date()
    except ValueError:
        return {"message": "Invalid release date"}, 400

    # Upload cover image
    image_url = ""

    cover_image = request.files.get("cover_image")

    if cover_image and cover_image.filename:
        if not allowed_file(cover_image.filename):
            return {"message": "Invalid image format"}, 400

        try:
            import cloudinary.uploader

            upload_result = cloudinary.uploader.upload(
                cover_image,
                folder="artist_portfolio/album_covers"
            )

            image_url = upload_result.get("secure_url", "")

        except Exception:
            logging.exception("Album cover upload failed")
            return {"message": "Image upload failed"}, 500

    # Create track and streaming link objects
    tracks = [
        AlbumTrack(**track)
        for track in data.get("tracks", [])
    ]

    links = [
        AlbumStreamingLink(**link)
        for link in data.get("links", [])
    ]

    # Create album
    new_album = Album(
        album_name=title,
        artist_name=artist,
        release_date=released_date,
        description=description,
        cover_image_url=image_url,
        tracklist=tracks,
        streaming_links=links
    )

    try:
        db.session.add(new_album)
        db.session.commit()

    except Exception:
        db.session.rollback()
        logging.exception("Failed to save album")
        return {"message": "Failed to save album"}, 500

    return {
        "message": "Album created",
        "album_id": new_album.id,
        "tracks_saved": len(new_album.tracklist),
        "links_saved": len(new_album.streaming_links)
    }, 201



@admin_media.route('/update/album', methods=['PATCH'])
@login_required
def update_album():
    from ..extensions import db

    data_string = request.form.get("data")
    if not data_string:
        return {"message": "No album data provided"}, 400

    try:
        data = json.loads(data_string)
    except json.JSONDecodeError:
        return {"message": "Invalid album data"}, 400

    if not data:
        return {"message": "No album data provided"}, 400

    album_info = data.get("album-info", {})
    album_id = album_info.get("album-id")
    if not album_id:
        return {"message": "No album ID provided"}, 400

    album = Album.query.get(album_id)
    if not album:
        return {"message": "Album not found"}, 404

    title = album_info.get("album-name", album.album_name)
    artist = album_info.get("artist-name", album.artist_name)
    description = album_info.get("description", album.description)
    released_date_str = album_info.get("release-date")

    if not all([title, artist]):
        return {"message": "Missing required album fields"}, 400

    if released_date_str:
        try:
            album.release_date = datetime.strptime(released_date_str, "%Y-%m-%d").date()
        except ValueError:
            return {"message": "Invalid release date"}, 400

    album.album_name = title
    album.artist_name = artist
    album.description = description

    cover_image = request.files.get("cover_image")
    if cover_image and cover_image.filename:
        if not allowed_file(cover_image.filename):
            return {"message": "Invalid image format"}, 400

        try:
            import cloudinary.uploader
            upload_result = cloudinary.uploader.upload(
                cover_image,
                folder="artist_portfolio/album_covers"
            )
            album.cover_image_url = upload_result.get("secure_url", album.cover_image_url)
        except Exception:
            logging.exception("Album cover upload failed")
            return {"message": "Image upload failed"}, 500

    tracks = data.get("tracks", [])
    if not isinstance(tracks, list):
        return {"message": "Invalid track data"}, 400

    links = data.get("links", [])
    if not isinstance(links, list):
        return {"message": "Invalid streaming link data"}, 400

    try:
        album.tracklist.clear()
        album.streaming_links.clear()
        db.session.flush()

        for track in tracks:
            album.tracklist.append(AlbumTrack(**track))

        for link in links:
            album.streaming_links.append(AlbumStreamingLink(**link))

        db.session.commit()
    except Exception:
        db.session.rollback()
        logging.exception("Failed to update album")
        return {"message": "Failed to update album"}, 500

    return {"message": "Album updated", "album_id": album.id}, 200



@admin_media.route('/components/album-form')
@login_required
def album_form():
    return render_template('admin_components/album-form.html')