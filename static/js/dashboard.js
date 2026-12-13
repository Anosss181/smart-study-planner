
function completeSession(sessionId) {

    const csrfToken = document.querySelector(
        'meta[name="csrf-token"]'
    )?.content;

    if (!csrfToken) {
        alert("Invalid session. Please log in again.");
        return;
    }

    fetch(`/complete-session/${sessionId}`, {
        method: "POST",
        headers: {
            "X-CSRF-Token": csrfToken
        }
    })

    .then(async response => {

        if (response.redirected) {
            window.location.href = response.url;
            return null;
        }

        const contentType =
            response.headers.get("content-type") || "";

        if (!contentType.includes("application/json")) {
            throw new Error("Invalid server response");
        }

        return await response.json();
    })

    .then(data => {

        if (!data) {
            return;
        }

        if (data.success) {
            alert("Session completed successfully!");
            location.reload();
        } else {
            alert(data.message || "Could not complete session.");
        }
    })

    .catch(error => {
        alert("Something went wrong. Please refresh and try again.");
        console.error(error);
    });
}


// Responsive Sidebar Toggle

const sidebarToggle = document.getElementById("sidebarToggle");
const sidebar = document.getElementById("sidebar");
const sidebarOverlay = document.getElementById("sidebarOverlay");

if (sidebarToggle && sidebar && sidebarOverlay) {

    function closeSidebar() {
        sidebar.classList.remove("active");
        sidebarOverlay.classList.remove("active");
        sidebarToggle.setAttribute("aria-expanded", "false");
    }

    sidebarToggle.addEventListener("click", function () {

        const isOpen = sidebar.classList.toggle("active");

        sidebarOverlay.classList.toggle("active", isOpen);

        sidebarToggle.setAttribute("aria-expanded", isOpen);
    });

    sidebarOverlay.addEventListener("click", closeSidebar);

    sidebar.querySelectorAll("a").forEach(function (link) {
        link.addEventListener("click", closeSidebar);
    });
}
