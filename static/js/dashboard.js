function completeSession(sessionId) {

    fetch(`/complete-session/${sessionId}`, {
        method: "POST"
    })

    .then(response => response.json())

    .then(data => {
        if (data.success) {
            alert("Session completed successfully!");
            location.reload();
        } else {
            alert(data.message);
        }
    })

    .catch(error => {
        alert("Something went wrong!");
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
