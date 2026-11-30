
document.addEventListener("DOMContentLoaded", () => {

    const slides = [...document.querySelectorAll(".slide")];
    const dots = [...document.querySelectorAll(".dot")];

    const prevButton = document.querySelector(".prev");
    const nextButton = document.querySelector(".next");
    const counter = document.querySelector(".slide-counter");

    let currentSlide = 0;

    const totalSlides = slides.length;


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
