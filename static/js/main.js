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

    console.log("Opening form for:", collection, doc);

    /* ================= EDIT MODE ================= */
    if (doc) {
        title.innerText = "Edit Document";
        formDocId.value = doc._id || "";

        // Get the table for this collection to see what fields to show
        const header = document.getElementById(collection);
        if (header) {
            const section = header.closest(".management-section");
            const table = section.querySelector("table");
            const headers = table.querySelectorAll("th");
            
            // Extract field names from headers (excluding Actions)
            const headerFields = [];
            headers.forEach(th => {
                const field = th.innerText.toLowerCase().replaceAll(" ", "_");
                if (field !== "actions" && field !== "_id") {
                    headerFields.push(field);
                }
            });
            
            console.log("Header fields:", headerFields);
            
            // Create form fields based on headers
            headerFields.forEach(field => {
                const label = document.createElement("label");
                label.innerText = field.replaceAll("_", " ");
                label.htmlFor = `field_${field}`;

                const input = document.createElement("input");
                input.id = `field_${field}`;
                input.name = field;
                input.value = doc[field] || "";
                input.className = "form-input";

                formFields.appendChild(label);
                formFields.appendChild(input);
            });
        } else {
            // Fallback: create fields from document keys
            for (const key in doc) {
                if (key === "_id") continue;

                const label = document.createElement("label");
                label.innerText = key.replaceAll("_", " ");
                label.htmlFor = `field_${key}`;

                const input = document.createElement("input");
                input.id = `field_${key}`;
                input.name = key;
                input.value = doc[key] || "";
                input.className = "form-input";

                formFields.appendChild(label);
                formFields.appendChild(input);
            }
        }

    /* ================= ADD MODE ================= */
    } else {
        title.innerText = "Add Document";

        // Find the table for this collection
        const header = document.getElementById(collection);
        if (!header) {
            console.error("Collection header not found:", collection);
            return;
        }

        const section = header.closest(".management-section");
        const table = section.querySelector("table");
        const headers = table.querySelectorAll("th");

        headers.forEach(th => {
            const field = th.innerText.toLowerCase().replaceAll(" ", "_");

            // Skip Actions and _id columns
            if (field === "actions" || field === "_id") return;

            const label = document.createElement("label");
            label.innerText = field.replaceAll("_", " ");
            label.htmlFor = `field_${field}`;

            const input = document.createElement("input");
            input.id = `field_${field}`;
            input.name = field;
            input.placeholder = field.replaceAll("_", " ");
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


// Journal form functionality
function openJournalForm(entryData = null) {
    const formContainer = document.getElementById('journalFormContainer');
    const form = document.getElementById('journalForm');
    const formTitle = document.getElementById('formTitle');
    const entryIdInput = document.getElementById('entryId');
    const titleInput = document.getElementById('entryTitle');
    const contentInput = document.getElementById('entryContent');
    const tagsInput = document.getElementById('entryTags');
    const moodScoreInput = document.getElementById('moodScore');
    const scoreValue = document.getElementById('scoreValue');
    
    // Reset form
    form.reset();
    
    if (entryData) {
        // Edit mode
        formTitle.textContent = 'Edit Journal Entry';
        entryIdInput.value = entryData._id;
        titleInput.value = entryData.title || '';
        contentInput.value = entryData.content || '';
        tagsInput.value = entryData.tags ? entryData.tags.join(', ') : '';
        
        // Set mood
        if (entryData.mood) {
            const moodRadio = document.querySelector(`input[name="mood"][value="${entryData.mood}"]`);
            if (moodRadio) moodRadio.checked = true;
        }
        
        // Set mood score
        if (entryData.mood_score) {
            moodScoreInput.value = entryData.mood_score;
            scoreValue.textContent = entryData.mood_score;
        }
    } else {
        // Add mode
        formTitle.textContent = 'New Journal Entry';
        entryIdInput.value = '';
        moodScoreInput.value = 5;
        scoreValue.textContent = '5';
    }
    
    // Update character count
    updateCharCount();
    
    // Show form with animation
    formContainer.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
}

function closeJournalForm() {
    const formContainer = document.getElementById('journalFormContainer');
    formContainer.classList.add('hidden');
    document.body.style.overflow = 'auto';
}

// Mood score slider
document.getElementById('moodScore').addEventListener('input', function() {
    document.getElementById('scoreValue').textContent = this.value;
});

// Character count
function updateCharCount() {
    const content = document.getElementById('entryContent');
    const charCount = content.value.length;
    document.querySelector('.char-count').textContent = `${charCount} characters`;
}

document.getElementById('entryContent').addEventListener('input', updateCharCount);

// Text formatting
function formatText(type) {
    const textarea = document.getElementById('entryContent');
    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    const selectedText = textarea.value.substring(start, end);
    
    let formattedText = '';
    switch(type) {
        case 'bold':
            formattedText = `**${selectedText}**`;
            break;
        case 'italic':
            formattedText = `*${selectedText}*`;
            break;
    }
    
    textarea.value = textarea.value.substring(0, start) + formattedText + textarea.value.substring(end);
    textarea.focus();
    textarea.setSelectionRange(start + formattedText.length, start + formattedText.length);
}

// Expand entry to read more
function expandEntry(entryId) {
    // You can implement this with AJAX or a separate detail page
    alert('This would show the full entry. Implement with AJAX or detail page.');
}

// Edit entry
function editJournalEntry(entryId) {
    // Get entry data (you'll need to pass this from Flask or fetch via AJAX)
    const card = document.querySelector(`.journal-card[data-entry-id="${entryId}"]`);
    const entryData = {
        _id: entryId,
        title: card.querySelector('.entry-title').textContent,
        content: card.querySelector('.entry-text').textContent,
        mood: card.querySelector('.mood-label').textContent,
        mood_score: card.querySelector('.mood-score')?.textContent.replace('Score: ', '').replace('/10', ''),
        tags: Array.from(card.querySelectorAll('.tag')).map(tag => tag.textContent)
    };
    
    openJournalForm(entryData);
}

// Close form when clicking outside
document.addEventListener('click', function(event) {
    const formContainer = document.getElementById('journalFormContainer');
    const formWrapper = document.querySelector('.journal-form-wrapper');
    
    if (formContainer && !formContainer.classList.contains('hidden') && 
        !formWrapper.contains(event.target) && 
        !event.target.classList.contains('add-entry-btn') &&
        !event.target.closest('.add-entry-btn')) {
        closeJournalForm();
    }
});

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    // Any initialization code
});

function editJournalEntry(entryId) {
    // Get the card element
    const card = document.querySelector(`.journal-card[data-entry-id="${entryId}"]`);
    if (!card) {
        console.error('Card not found:', entryId);
        return;
    }
    
    // Get entry data from data attribute
    const entryData = JSON.parse(card.getAttribute('data-entry'));
    console.log('Editing entry:', entryData);
    
    // Open the form with entry data
    openJournalForm(entryData);
}