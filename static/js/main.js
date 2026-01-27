function openForm(collection) {
    const overlay = document.getElementById(`${collection}-form-overlay`);
    if (overlay) {
        overlay.classList.remove('hidden');
    }
}

function closeForm(collection) {
    const overlay = document.getElementById(`${collection}-form-overlay`);
    if (overlay) {
        overlay.classList.add('hidden');
    }
}
