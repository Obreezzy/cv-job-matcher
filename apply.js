window.onload = async function() {
    var res = await fetch("/get-jd");
    var data = await res.json();
    if (!data.description) {
        document.getElementById("apply-card").style.display = "none";
        document.getElementById("no-jd-card").style.display = "block";
    }
}

function dragOver(e) {
    e.preventDefault();
    document.getElementById("upload-area").style.borderColor = "#0078d4";
    document.getElementById("upload-area").style.background = "#e8f0fe";
}

function dragLeave(e) {
    document.getElementById("upload-area").style.borderColor = "#ccd";
    document.getElementById("upload-area").style.background = "#fafafa";
}

function dropFile(e) {
    e.preventDefault();
    dragLeave(e);
    var file = e.dataTransfer.files[0];
    if (!file) return;
    var input = document.getElementById("cv_file");
    var dt = new DataTransfer();
    dt.items.add(file);
    input.files = dt.files;
    showFilePreview(file);
}

function fileSelected() {
    var file = document.getElementById("cv_file").files[0];
    if (file) showFilePreview(file);
}

function showFilePreview(file) {
    var ext = file.name.split(".").pop().toLowerCase();
    var icon = ext === "pdf" ? "PDF" : ext === "docx" ? "DOC" : "TXT";
    var iconColor = ext === "pdf" ? "#ff4444" : ext === "docx" ? "#0078d4" : "#888";
    var size = (file.size / 1024).toFixed(1) + " KB";
    document.getElementById("file-icon").textContent = icon;
    document.getElementById("file-icon").style.color = iconColor;
    document.getElementById("file-icon").style.background = iconColor + "20";
    document.getElementById("file-name").textContent = file.name;
    document.getElementById("file-size").textContent = size;
    document.getElementById("file-preview").style.display = "block";
    document.getElementById("upload-label").textContent = "Click to change file";
    document.getElementById("upload-hint").style.display = "none";
    document.getElementById("upload-area").style.borderColor = "#0078d4";
}

function clearFile() {
    document.getElementById("cv_file").value = "";
    document.getElementById("file-preview").style.display = "none";
    document.getElementById("upload-label").textContent = "Click to upload or drag and drop your CV here";
    document.getElementById("upload-hint").style.display = "block";
    document.getElementById("upload-area").style.borderColor = "#ccd";
    document.getElementById("upload-area").style.background = "#fafafa";
}

async function submitApplication() {
    var name = document.getElementById("applicant_name").value.trim();
    var email = document.getElementById("applicant_email").value.trim();
    var file = document.getElementById("cv_file").files[0];

    if (!name || !email || !file) {
        alert("Please fill in all fields and upload your CV");
        return;
    }

    document.getElementById("loading").style.display = "block";
    document.getElementById("submit-btn").disabled = true;

    var formData = new FormData();
    formData.append("applicant_name", name);
    formData.append("applicant_email", email);
    formData.append("cv_file", file);

    var res = await fetch("/apply/submit", {method: "POST", body: formData});
    var data = await res.json();

    document.getElementById("loading").style.display = "none";

    if (data.error) {
        alert("Error: " + data.error);
        document.getElementById("submit-btn").disabled = false;
        return;
    }

    document.getElementById("apply-card").style.display = "none";
    document.getElementById("success-card").style.display = "block";
    document.getElementById("success-message").textContent = data.message;
}