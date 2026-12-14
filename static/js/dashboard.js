
document.addEventListener("DOMContentLoaded", () => {

    initializeTheme();
    initializeSidebar();
    initializeProfileDropdown();
    initializeToasts();
    initializeCharts();
    initializeConfirmations();

});


/* Local Storage */

function savePreference(key, value) {
    try {
        localStorage.setItem(key, value);
    } catch (error) {
        // Preferences remain available for the current page.
    }
}


/* Theme Management */

function initializeTheme() {

    const root = document.documentElement;
    const toggle = document.getElementById("themeToggle");
    const icon = document.getElementById("themeIcon");

    if (!toggle || !icon) return;

    function updateThemeButton() {

        const dark = root.dataset.theme === "dark";

        icon.src = dark
            ? icon.dataset.sun
            : icon.dataset.moon;

        toggle.setAttribute("aria-pressed", String(dark));

        toggle.title = dark
            ? "Switch to light mode"
            : "Switch to dark mode";

        toggle.setAttribute("aria-label", toggle.title);

    }

    updateThemeButton();

    toggle.addEventListener("click", () => {

        root.dataset.theme =
            root.dataset.theme === "dark"
                ? "light"
                : "dark";

        savePreference(
            "adminpro-theme",
            root.dataset.theme
        );

        updateThemeButton();

        document.dispatchEvent(
            new Event("adminpro:themechange")
        );

    });

}


/* Sidebar Management */

function initializeSidebar() {

    const root = document.documentElement;
    const toggle = document.getElementById("sidebarToggle");
    const sidebar = document.getElementById("sidebar");
    const backdrop = document.getElementById("sidebarBackdrop");

    if (!toggle || !sidebar) return;

    const mobile = window.matchMedia("(max-width: 768px)");

    function updateState() {

        const expanded = mobile.matches
            ? root.classList.contains("mobile-sidebar-open")
            : !root.classList.contains("sidebar-collapsed");

        toggle.setAttribute(
            "aria-expanded",
            String(expanded)
        );

        sidebar.inert = mobile.matches && !expanded;

        if (backdrop) {
            backdrop.hidden = !mobile.matches || !expanded;
        }

    }

    function closeMobileSidebar(restoreFocus = false) {

        root.classList.remove("mobile-sidebar-open");

        updateState();

        if (restoreFocus) toggle.focus();

    }

    toggle.addEventListener("click", () => {

        if (mobile.matches) {

            root.classList.toggle("mobile-sidebar-open");

        } else {

            const collapsed = root.classList.toggle(
                "sidebar-collapsed"
            );

            savePreference(
                "adminpro-sidebar",
                collapsed ? "collapsed" : "expanded"
            );

        }

        updateState();

    });

    backdrop?.addEventListener("click", () => {
        closeMobileSidebar(true);
    });

    mobile.addEventListener("change", () => {
        closeMobileSidebar();
    });

    document.addEventListener("keydown", event => {

        if (
            event.key === "Escape" &&
            root.classList.contains("mobile-sidebar-open")
        ) {
            closeMobileSidebar(true);
        }

    });

    updateState();

}


/* Profile Dropdown */

function initializeProfileDropdown() {

    const dropdown = document.getElementById("profileDropdown");
    const toggle = document.getElementById("profileToggle");
    const menu = document.getElementById("profileMenu");

    if (!dropdown || !toggle || !menu) return;

    function closeMenu(restoreFocus = false) {

        menu.hidden = true;

        toggle.setAttribute("aria-expanded", "false");

        if (restoreFocus) toggle.focus();

    }

    toggle.addEventListener("click", () => {

        menu.hidden = !menu.hidden;

        toggle.setAttribute(
            "aria-expanded",
            String(!menu.hidden)
        );

    });

    document.addEventListener("click", event => {

        if (!dropdown.contains(event.target)) {
            closeMenu();
        }

    });

    document.addEventListener("keydown", event => {

        if (event.key === "Escape" && !menu.hidden) {
            closeMenu(true);
        }

    });

    dropdown.addEventListener("focusout", event => {

        if (!dropdown.contains(event.relatedTarget)) {
            closeMenu();
        }

    });

}


/* Toast Notifications */

function initializeToasts() {

    document.querySelectorAll(".app-toast").forEach(toast => {

        const close = toast.querySelector(".toast-close");

        close?.addEventListener("click", () => {
            toast.remove();
        });

    });

}


/* Chart.js Analytics */

function initializeCharts() {

    const source = document.getElementById("dashboard-data");

    if (!source || typeof Chart === "undefined") return;

    const data = JSON.parse(source.textContent);

    const charts = [];

    function getTextColor() {

        return document.documentElement.dataset.theme === "dark"
            ? "#cbd5e1"
            : "#475569";

    }

    function createChart(id, labels, values, colors) {

        const canvas = document.getElementById(id);

        if (!canvas) return;

        const chart = new Chart(canvas, {

            type: "doughnut",

            data: {
                labels: labels,
                datasets: [{
                    data: values,
                    backgroundColor: colors,
                    borderWidth: 0,
                    hoverOffset: 5
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: "72%",
                plugins: {
                    legend: {
                        position: "bottom",
                        labels: {
                            color: getTextColor(),
                            usePointStyle: true,
                            padding: 20
                        }
                    }
                }
            }

        });

        charts.push(chart);

    }

    createChart(
        "roleChart",
        data.role_labels,
        data.role_counts,
        ["#4f46e5", "#818cf8", "#14b8a6"]
    );

    createChart(
        "statusChart",
        ["Active", "Inactive"],
        data.status_counts,
        ["#10b981", "#94a3b8"]
    );

    document.addEventListener("adminpro:themechange", () => {

        charts.forEach(chart => {

            chart.options.plugins.legend.labels.color =
                getTextColor();

            chart.update();

        });

    });

}


/* CRUD Confirmation */

function initializeConfirmations() {

    document.querySelectorAll("form[data-confirm]")
        .forEach(form => {

            form.addEventListener("submit", event => {

                if (!window.confirm(form.dataset.confirm)) {
                    event.preventDefault();
                }

            });

        });

}
