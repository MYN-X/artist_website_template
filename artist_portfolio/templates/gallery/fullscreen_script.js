document.addEventListener("DOMContentLoaded", () => {
    const filterButtons = [...document.querySelectorAll(".gallery-filter")];
    const galleryItems = [...document.querySelectorAll("[data-gallery-type]")];
    const lightboxItems = [...document.querySelectorAll("button.gallery-tile[data-gallery-type]")];
    const noResults = document.getElementById("galleryNoResults");
    const lightbox = document.getElementById("galleryLightbox");
    const lightboxTitle = document.getElementById("lightboxTitle");
    const lightboxMeta = document.getElementById("lightboxMeta");
    const lightboxMedia = document.getElementById("lightboxMedia");
    const externalLink = document.getElementById("lightboxExternal");
    const closeButton = document.getElementById("lightboxClose");
    const previousButton = document.getElementById("lightboxPrevious");
    const nextButton = document.getElementById("lightboxNext");

    let activeFilter = "all";
    let visibleItems = [...lightboxItems];
    let currentIndex = 0;
    let returnFocusTo = null;
    let previousBodyOverflow = "";

    const applyFilter = filter => {
        activeFilter = filter;
        filterButtons.forEach(button => {
            const isActive = button.dataset.filter === filter;
            button.classList.toggle("active", isActive);
            button.setAttribute("aria-pressed", String(isActive));
        });

        galleryItems.forEach(item => {
            item.hidden = filter !== "all" && item.dataset.galleryType !== filter;
        });

        visibleItems = lightboxItems.filter(item => !item.hidden);
        if (noResults) {
            noResults.hidden = galleryItems.length === 0 || galleryItems.some(item => !item.hidden);
        }
    };

    const showItem = index => {
        if (!visibleItems.length) return;

        currentIndex = (index + visibleItems.length) % visibleItems.length;
        const item = visibleItems[currentIndex];
        const title = item.dataset.title || "Gallery item";
        const type = item.dataset.galleryType;

        lightboxTitle.textContent = title;
        lightboxMeta.textContent = `${type === "videos" ? "VIDEO" : "IMAGE"} / ${String(currentIndex + 1).padStart(2, "0")} OF ${String(visibleItems.length).padStart(2, "0")}`;
        lightboxMedia.replaceChildren();

        if (item.dataset.video) {
            const frame = document.createElement("iframe");
            frame.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(item.dataset.video)}?autoplay=1&rel=0`;
            frame.title = title;
            frame.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
            frame.setAttribute("allowfullscreen", "");
            lightboxMedia.append(frame);
            externalLink.href = `https://youtu.be/${encodeURIComponent(item.dataset.video)}`;
            externalLink.textContent = "Open on YouTube";
        } else {
            const image = document.createElement("img");
            image.src = item.dataset.src;
            image.alt = title;
            lightboxMedia.append(image);
            externalLink.href = item.dataset.src;
            externalLink.textContent = "Open image";
        }
    };

    const openLightbox = item => {
        visibleItems = lightboxItems.filter(candidate => !candidate.hidden);
        currentIndex = visibleItems.indexOf(item);
        returnFocusTo = item;
        previousBodyOverflow = document.body.style.overflow;
        document.body.style.overflow = "hidden";
        lightbox.hidden = false;
        lightbox.setAttribute("aria-hidden", "false");
        showItem(currentIndex);
        closeButton.focus();
    };

    const closeLightbox = () => {
        lightbox.hidden = true;
        lightbox.setAttribute("aria-hidden", "true");
        lightboxMedia.replaceChildren();
        document.body.style.overflow = previousBodyOverflow;
        returnFocusTo?.focus();
    };

    filterButtons.forEach(button => {
        button.addEventListener("click", () => applyFilter(button.dataset.filter));
    });

    lightboxItems.forEach(item => {
        item.addEventListener("click", () => openLightbox(item));
    });

    closeButton.addEventListener("click", closeLightbox);
    previousButton.addEventListener("click", () => showItem(currentIndex - 1));
    nextButton.addEventListener("click", () => showItem(currentIndex + 1));
    lightbox.addEventListener("click", event => {
        if (event.target === lightbox) closeLightbox();
    });

    document.addEventListener("keydown", event => {
        if (lightbox.hidden) return;

        if (event.key === "Escape") {
            event.preventDefault();
            event.stopPropagation();
            closeLightbox();
        } else if (event.key === "ArrowLeft") {
            event.preventDefault();
            event.stopPropagation();
            showItem(currentIndex - 1);
        } else if (event.key === "ArrowRight") {
            event.preventDefault();
            event.stopPropagation();
            showItem(currentIndex + 1);
        } else if (event.key === "Tab") {
            const focusable = [...lightbox.querySelectorAll("button, a[href]")];
            const first = focusable[0];
            const last = focusable[focusable.length - 1];

            if (event.shiftKey && document.activeElement === first) {
                event.preventDefault();
                last.focus();
            } else if (!event.shiftKey && document.activeElement === last) {
                event.preventDefault();
                first.focus();
            }
        }
    }, true);

    applyFilter(activeFilter);
});
