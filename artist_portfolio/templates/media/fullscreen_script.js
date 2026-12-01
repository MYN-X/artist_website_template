document.addEventListener("DOMContentLoaded", () => {
    const filters = [...document.querySelectorAll(".catalogue-filter")];
    const entries = [...document.querySelectorAll(".catalogue-entry")];

    filters.forEach(filter => {
        filter.addEventListener("click", () => {
            const selectedType = filter.dataset.filter;

            filters.forEach(button => {
                const isSelected = button === filter;
                button.classList.toggle("active", isSelected);
                button.setAttribute("aria-pressed", String(isSelected));
            });

            entries.forEach(entry => {
                const types = entry.dataset.type.split(/\s+/);
                entry.hidden = selectedType !== "all" && !types.includes(selectedType);
            });
        });
    });
});
