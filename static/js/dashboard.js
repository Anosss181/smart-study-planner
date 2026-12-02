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