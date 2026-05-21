window.onload = function() {
    loadJD();
    loadStats();
}

async function loadJD() {
    var res = await fetch("/get-jd");
    var data = await res.json();
    if (data.description) {
        document.getElementById("job_description").value = data.description;
    }
}

async function loadStats() {
    var res = await fetch("/stats");
    var data = await res.json();
    var el = document.getElementById("quick-stats");
    if (data.total === 0) {
        el.innerHTML = '<p style="font-size:13px;color:#aaa;font-style:italic;">No applications yet.</p>';
        return;
    }
    el.innerHTML =
        '<div class="stat-mini-row">' +
            '<span style="font-size:13px;color:#666;">Total applicants</span>' +
            '<span style="font-size:15px;font-weight:600;color:#0078d4;">' + data.total + '</span>' +
        '</div>' +
        '<div class="stat-mini-row">' +
            '<span style="font-size:13px;color:#666;">Strong matches</span>' +
            '<span style="font-size:15px;font-weight:600;color:#2e7d32;">' + data.strong + '</span>' +
        '</div>' +
        '<div class="stat-mini-row">' +
            '<span style="font-size:13px;color:#666;">Weak matches</span>' +
            '<span style="font-size:15px;font-weight:600;color:#c62828;">' + data.weak + '</span>' +
        '</div>' +
        '<div style="margin-top:12px;">' +
            '<a href="/applicants" style="font-size:13px;color:#0078d4;text-decoration:none;font-weight:500;">View all applicants</a>' +
        '</div>';
}

async function saveJD() {
    var jd = document.getElementById("job_description").value.trim();
    if (!jd) { alert("Please enter a job description first"); return; }
    var res = await fetch("/save-jd", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({description: jd})
    });
    var data = await res.json();
    var banner = document.getElementById("save-banner");
    if (data.success) {
        banner.textContent = "Job description saved successfully. Candidates can now apply.";
        banner.className = "save-banner banner-success";
    } else {
        banner.textContent = "Failed to save. Please try again.";
        banner.className = "save-banner banner-fail";
    }
    banner.style.display = "block";
    setTimeout(function() { banner.style.display = "none"; }, 4000);
}

function clearJD() {
    document.getElementById("job_description").value = "";
    document.getElementById("save-banner").style.display = "none";
}

function copyLink() {
    navigator.clipboard.writeText("http://127.0.0.1:5000/apply");
    var btn = event.target;
    btn.textContent = "Copied!";
    setTimeout(function() { btn.textContent = "Copy Link"; }, 2000);
}