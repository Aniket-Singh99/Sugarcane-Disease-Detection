function uploadImage() {

  const input = document.getElementById("imageInput");
  const preview = document.getElementById("preview");
  const loader = document.getElementById("loader");
  const result = document.getElementById("result");

  const file = input.files[0];

  if (!file) {
    alert("Please select an image!");
    return;
  }

  preview.src = URL.createObjectURL(file);
  preview.style.display = "block";

  loader.style.display = "block";
  result.style.display = "none";

  const formData = new FormData();
  formData.append("image", file);

  fetch("/predict", {
    method: "POST",
    body: formData
  })
  .then(response => response.json())
  .then(data => {

    loader.style.display = "none";
    result.style.display = "block";

    if (data.error) {
      result.innerHTML = "❌ " + data.error;
      return;
    }

    result.innerHTML = `
      <strong>Disease:</strong> ${data.disease}<br>
      <strong>Confidence:</strong> ${data.confidence}%<br>
      <strong>Remedy:</strong> ${data.remedy}
    `;
  })
  .catch(error => {
    loader.style.display = "none";
    alert("Prediction failed.");
    console.error(error);
  });
}