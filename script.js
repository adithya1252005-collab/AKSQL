const fileInput = document.getElementById("fileInput");
const fileName = document.getElementById("fileName");

fileInput.addEventListener("change", function(){

    if(fileInput.files.length > 0){

        fileName.innerText =
        "Selected: " + fileInput.files[0].name;

    }

});

function removeFile(){

    fileInput.value="";

    fileName.innerText =
    "No file selected";

}