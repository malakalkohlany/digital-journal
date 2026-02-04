function openForm(collection, doc = null) {
    const overlay = document.getElementById("dynamic-form-overlay");
    const formFields = document.getElementById("form-fields");
    const formCollection = document.getElementById("form-collection");
    const formDocId = document.getElementById("form-doc-id");
    const title = document.getElementById("form-title");

    if (!overlay || !formFields) {
        console.error("Form elements not found in DOM");
        return;
    }

    // Reset form
    formFields.innerHTML = "";
    formCollection.value = collection;
    formDocId.value = "";

    /* ================= EDIT MODE ================= */
    if (doc) {
        title.innerText = "Edit Document";
        formDocId.value = doc._id || "";

        for (const key in doc) {
            if (key === "_id") continue;

            const label = document.createElement("label");
            label.innerText = key.replaceAll("_", " ");

            const input = document.createElement("input");
            input.name = key;
            input.value = doc[key];
            input.className = "form-input";

            formFields.appendChild(label);
            formFields.appendChild(input);
        }

    /* ================= ADD MODE ================= */
    } else {
        title.innerText = "Add Document";

        /* find the section by heading id */
        const header = document.getElementById(collection);
        const section = header.closest(".management-section");
        const table = section.querySelector("table");
        const headers = table.querySelectorAll("th");

        headers.forEach(th => {
            const field = th.innerText
                .toLowerCase()
                .replaceAll(" ", "_");

            if (field === "actions" || field === "_id") return;

            const label = document.createElement("label");
            label.innerText = field.replaceAll("_", " ");

            const input = document.createElement("input");
            input.name = field;
            input.placeholder = field;
            input.className = "form-input";

            formFields.appendChild(label);
            formFields.appendChild(input);
        });
    }

    overlay.classList.remove("hidden");
}

function closeForm() {
    const overlay = document.getElementById("dynamic-form-overlay");
    overlay.classList.add("hidden");
}
