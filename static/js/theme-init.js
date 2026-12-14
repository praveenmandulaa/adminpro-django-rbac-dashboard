(function () {
    const root = document.documentElement;

    try {
        const savedTheme = localStorage.getItem("adminpro-theme");

        const systemTheme = window.matchMedia(
            "(prefers-color-scheme: dark)"
        ).matches ? "dark" : "light";

        root.dataset.theme =
            ["light", "dark"].includes(savedTheme)
                ? savedTheme
                : systemTheme;

        if (
            localStorage.getItem("adminpro-sidebar") === "collapsed"
        ) {
            root.classList.add("sidebar-collapsed");
        }

    } catch (error) {
        root.dataset.theme = "light";
    }
})();