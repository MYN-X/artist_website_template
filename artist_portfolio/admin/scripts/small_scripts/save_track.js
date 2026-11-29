
export async function saveNewAlbum(showNotification, btn) {

    let trackObjects = [];
    let streamingLinkObjects = [];


    let name = btn.querySelector(".album-name").value.trim();
    // console.log(name);
    let albumName = btn.querySelector(".album-name").value.trim();
    let artistName = btn.querySelector(".artist-name").value.trim();
    let releaseDate = btn.querySelector(".release-date").value.trim();

    let coverImageInput = btn.querySelector(".cover-image");
    let coverImage = coverImageInput.files[0];

    let description = btn.querySelector(".description").value.trim();

    // Collect tracks
    let trackListContainer = btn.querySelector(".tractlist-container");
    let tracks = trackListContainer.querySelectorAll(".track-row");

    let hasErrors = false;

    tracks.forEach((track, index) => {

        let trackName = track.querySelector(".track-name").value.trim();
        let trackNumber = track.querySelector(".track-number").value.trim();
        let trackDuration = track.querySelector(".track-duration").value.trim();

        if (!trackName || !trackNumber || !trackDuration) {
            showNotification("Error", `Please fill in all fields for track ${index + 1}.`);
            hasErrors = true;
            return;
        }

        trackObjects.push({
            track_name: trackName,
            track_number: Number(trackNumber),
            duration: trackDuration
        });
    });

    // Collect streaming links
    let linkContainer = btn.querySelector(".link-container");
    let links = linkContainer.querySelectorAll(".link-row");

    links.forEach((link, index) => {

        let platformName = link.querySelector(".platform-name").value.trim();
        let platformUrl = link.querySelector(".platform-url").value.trim();

        if (!platformName || !platformUrl) {
            showNotification("Error", `Please fill in all fields for platform ${index + 1}.`);
            hasErrors = true;
            return;
        }

        streamingLinkObjects.push({
            platform: platformName,
            url: platformUrl
        });
    });

    if (hasErrors) return;

    // Construct album data
    let albumDataObject = {
        "album-info": {
            "album-name": albumName,
            "artist-name": artistName,
            "release-date": releaseDate,
            description: description
        },
        tracks: trackObjects,
        links: streamingLinkObjects
    };

    // Send JSON and image together
    let formData = new FormData();

    formData.append("data", JSON.stringify(albumDataObject));

    if (coverImage) {
        formData.append("cover_image", coverImage);
    }

    try {

        let response = await fetch("/save/new-album", {
            method: "POST",
            headers: {
                "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').content
            },
            body: formData
        });

        let result = await response.json();

        if (response.ok) {
            showNotification("Success", "Album saved successfully!");
            console.log(result);
        } else {
            showNotification("Error", result.message || "Failed to save album.");
            console.error(result);
        }

    } catch (error) {
        console.error("Album submission failed:", error);
        showNotification("Error", "An unexpected error occurred.");
    }
}

export async function updateAlbum(albumItem, showNotification){
    let trackObjects = [];
    let streamingLinkObjects = [];

    let id = albumItem.dataset.albumId;
    let albumName = albumItem.querySelector(".album-name").value.trim();
    let artistName = albumItem.querySelector(".artist-name").value.trim();
    let releaseDate = albumItem.querySelector(".release-date").value.trim();
    let description = albumItem.querySelector(".description").value.trim();
    console.log("The description is", description);

    let coverImageInput =  albumItem.querySelector(".cover-image");
    let coverImage = coverImageInput.files[0];

    // let trackListContainer = document.querySelectorAll(".tracklist-container");
    let trackLists = albumItem.querySelectorAll(".track-row");

    trackLists.forEach(trackList => {
        let trackNumber = trackList.querySelector(".track-number").value.trim();
        let trackName = trackList.querySelector(".track-name").value.trim();
        let trackDuration = trackList.querySelector(".track-duration").value.trim();

        if (!trackNumber || !trackName || !trackDuration) {
            showNotification("Error", "Please fill in all track fields.");
            return;
        }

        if (trackNumber < 0){
            showNotification("Error", "Track number cannot be negative.");
            return;
        }

        trackObjects.push({
            track_name: trackName,
            track_number: Number(trackNumber),
            duration: trackDuration
        });

    });

    let linksContainer = albumItem.querySelector(".links-container");
    let links = albumItem.querySelectorAll(".link");

    links.forEach(link => {
        let platformName = link.querySelector(".platform-name").value.trim();
        let platformUrl = link.querySelector(".platform-url").value.trim();

        if (!platformName || !platformUrl) {
            showNotification("Error", "Please fill in all streaming link fields.");
            return;
        }

        streamingLinkObjects.push({
            platform: platformName,
            url: platformUrl
        });
    });

    let albumDataObject = {
        "album-info": {
            "album-id": id,
            "album-name": albumName,
            "artist-name": artistName,
            "release-date": releaseDate,
            description: description
        },
        tracks: trackObjects,
        links: streamingLinkObjects
    };

    // Send JSON and image together
    let formData = new FormData();

    formData.append("data", JSON.stringify(albumDataObject));

    if (coverImage) {
        formData.append("cover_image", coverImage);
    }

    if (!id){
        showNotification("Error", "Could't update album. Please reload the page and try again.");
        return;
    }


    try{

        let request = await fetch('/update/album', {
            method:"PATCH",
            headers: {
                "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').content
            },
            body: formData,
        });

        let response = await request.json();
        showNotification("Success",response.message);
        return;
    }
    catch(error){
        console.error("Album update failed:", error);
        showNotification("Error", "An unexpected error occurred while updating the album. Please refresh the page and try again.");
    }


}
