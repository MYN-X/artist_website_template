document.addEventListener("DOMContentLoaded", () => {
    const input = document.getElementById("postSearch");
    const clearButton = document.getElementById("clearSearch");
    const posts = [...document.querySelectorAll("#postsGrid .post-card")];
    const emptyState = document.getElementById("searchEmpty");

    if (!input || !clearButton) return;

    const filterPosts = () => {
        const query = input.value.trim().toLocaleLowerCase();
        let visibleCount = 0;

        posts.forEach(post => {
            const title = post.dataset.title || "";
            const excerpt = post.dataset.excerpt || "";
            const matches = `${title} ${excerpt}`.toLocaleLowerCase().includes(query);

            post.hidden = !matches;
            if (matches) visibleCount += 1;
        });

        if (emptyState) emptyState.hidden = visibleCount > 0;
    };

    input.addEventListener("input", filterPosts);
    clearButton.addEventListener("click", () => {
        input.value = "";
        filterPosts();
        input.focus();
    });
});
