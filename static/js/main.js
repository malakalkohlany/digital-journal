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

    formFields.innerHTML = "";
    formCollection.value = collection;
    formDocId.value = "";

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
    } else {
        title.innerText = "Add Document";

        const header = document.getElementById(collection);
        const section = header.closest(".management-section");
        const table = section.querySelector("table");
        const headers = table.querySelectorAll("th");

        headers.forEach(th => {
            const field = th.innerText.toLowerCase().replaceAll(" ", "_");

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

function toggleDbForm() {
    const formContainer = document.getElementById('dbFormContainer');
    const toggleBtn = document.querySelector('.toggle-db-btn');
    const toggleIcon = document.querySelector('.toggle-icon');
    
    formContainer.classList.toggle('hidden');
    
    if (formContainer.classList.contains('hidden')) {
        toggleIcon.textContent = '▶';
        toggleBtn.innerHTML = '<span class="toggle-icon">▶</span> Create New Database';
    } else {
        toggleIcon.textContent = '▼';
        toggleBtn.innerHTML = '<span class="toggle-icon">▼</span> Hide Form';
        // Focus on first input
        document.getElementById('db_name').focus();
    }
}

// Live preview update
document.addEventListener('DOMContentLoaded', function() {
    const dbNameInput = document.getElementById('db_name');
    const collectionInput = document.getElementById('collection_name');
    const dbNamePreview = document.getElementById('dbNamePreview');
    const collectionPreview = document.getElementById('collectionPreview');
    
    function updatePreview() {
        const dbName = dbNameInput.value || 'database_name';
        const collectionName = collectionInput.value || 'collection_name';
        
        dbNamePreview.textContent = dbName;
        collectionPreview.textContent = collectionName;
    }
    
    dbNameInput.addEventListener('input', updatePreview);
    collectionInput.addEventListener('input', updatePreview);
    
    // Initialize preview
    updatePreview();
});

// Close form when clicking outside
document.addEventListener('click', function(event) {
    const formContainer = document.getElementById('dbFormContainer');
    const toggleBtn = document.querySelector('.toggle-db-btn');
    
    if (!formContainer.contains(event.target) && 
        !toggleBtn.contains(event.target) &&
        !formContainer.classList.contains('hidden')) {
        toggleDbForm();
    }
});