
document.addEventListener("DOMContentLoaded", () => {

    const slides = [...document.querySelectorAll(".slide")];
    const pagination = document.querySelector(".pagination");
    const dots = slides.map((slide, index) => {
        const dot = document.createElement("button");
        const label = slide.id.replace(/[-_]+/g, " ")
            .replace(/\b\w/g, character => character.toUpperCase());

        dot.type = "button";
        dot.className = "dot";
        dot.dataset.slide = String(index);
        dot.setAttribute("aria-label", label);
        pagination.append(dot);

        return dot;
    });

    const prevButton = document.querySelector(".prev");
    const nextButton = document.querySelector(".next");
    const counter = document.querySelector(".slide-counter");
    const hamburger = document.getElementById("hamburger");
    const navLinks = document.getElementById("navLinks");

    let currentSlide = 0;

    const totalSlides = slides.length;

    if (hamburger && navLinks) {
        const setNavigationOpen = open => {
            navLinks.classList.toggle("active", open);
            hamburger.setAttribute("aria-expanded", String(open));
            hamburger.setAttribute("aria-label", open ? "Close menu" : "Open menu");
        };

        hamburger.addEventListener("click", () => {
            setNavigationOpen(!navLinks.classList.contains("active"));
        });

        navLinks.addEventListener("click", event => {
            if (event.target instanceof Element && event.target.closest("a")) {
                setNavigationOpen(false);
            }
        });

        document.addEventListener("keydown", event => {
            if (event.key === "Escape" && navLinks.classList.contains("active")) {
                setNavigationOpen(false);
                hamburger.focus();
            }
        });
    }


    // ==============================
    // CHANGE SLIDE
    // ==============================

    function showSlide(index) {

        // Wrap around at the beginning and end
        currentSlide = (index + totalSlides) % totalSlides;

        slides.forEach((slide, i) => {
            slide.classList.toggle("active", i === currentSlide);
        });

        dots.forEach((dot, i) => {
            dot.classList.toggle("active", i === currentSlide);
            dot.setAttribute(
                "aria-current",
                i === currentSlide ? "true" : "false"
            );
        });

        // Update counter
        counter.textContent =
            `${String(currentSlide + 1).padStart(2, "0")} / ${String(totalSlides).padStart(2, "0")}`;

        // Update URL hash
        history.replaceState(
            null,
            "",
            `#${slides[currentSlide].id}`
        );
    }


    // ==============================
    // BUTTON NAVIGATION
    // ==============================

    nextButton.addEventListener("click", () => {
        showSlide(currentSlide + 1);
    });

    prevButton.addEventListener("click", () => {
        showSlide(currentSlide - 1);
    });


    // ==============================
    // PAGINATION
    // ==============================

    dots.forEach(dot => {

        dot.addEventListener("click", () => {

            const index = Number(dot.dataset.slide);

            showSlide(index);

        });

    });


    // ==============================
    // KEYBOARD NAVIGATION
    // ==============================

    document.addEventListener("keydown", event => {

        if (
            event.target.matches("input, textarea, select") ||
            event.target.isContentEditable
        ) {
            return;
        }

        if (event.key === "ArrowRight") {
            showSlide(currentSlide + 1);
        }

        if (event.key === "ArrowLeft") {
            showSlide(currentSlide - 1);
        }

    });


    // ==============================
    // TOUCH / SWIPE NAVIGATION
    // ==============================

    let touchStartX = 0;
    let touchEndX = 0;

    const swipeThreshold = 60;

    document.addEventListener("touchstart", event => {

        touchStartX = event.changedTouches[0].screenX;

    }, { passive: true });


    document.addEventListener("touchend", event => {

        touchEndX = event.changedTouches[0].screenX;

        const distance = touchEndX - touchStartX;

        if (Math.abs(distance) < swipeThreshold) return;

        if (distance < 0) {
            showSlide(currentSlide + 1);
        } else {
            showSlide(currentSlide - 1);
        }

    }, { passive: true });


    // ==============================
    // INITIALIZE
    // ==============================

    // Allow direct navigation using URL hashes
    const initialHash = window.location.hash.slice(1);

    const initialIndex = slides.findIndex(
        slide => slide.id === initialHash
    );

    showSlide(initialIndex >= 0 ? initialIndex : 0);

});
