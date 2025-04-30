document.addEventListener('DOMContentLoaded', function() {
    // Image preview functionality
    const personFileInput = document.getElementById('person-file-input');
    const clothingFileInput = document.getElementById('clothing-file-input');
    const personPreview = document.getElementById('person-preview');
    const clothingPreview = document.getElementById('clothing-preview');
    const personPreviewContainer = document.getElementById('person-preview-container');
    const clothingPreviewContainer = document.getElementById('clothing-preview-container');
    const tryOnButton = document.getElementById('try-on-button');
    const loadingIndicator = document.getElementById('loading-indicator');
    const sampleClothingItems = document.querySelectorAll('.sample-clothing-item');
    
    // Function to update preview images
    function updatePreview(input, previewElement, previewContainer) {
        if (input.files && input.files[0]) {
            const reader = new FileReader();
            
            reader.onload = function(e) {
                previewElement.src = e.target.result;
                previewContainer.classList.remove('d-none');
            }
            
            reader.readAsDataURL(input.files[0]);
        }
    }
    
    // Person image upload preview
    if (personFileInput) {
        personFileInput.addEventListener('change', function() {
            updatePreview(this, personPreview, personPreviewContainer);
            
            // Upload the person image
            const formData = new FormData();
            formData.append('person_image', this.files[0]);
            
            fetch('/upload_person', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (!data.success) {
                    showAlert(data.error || 'Error uploading person image', 'danger');
                }
                checkTryOnButtonState();
            })
            .catch(error => {
                console.error('Error:', error);
                showAlert('Error uploading person image', 'danger');
            });
        });
    }
    
    // Clothing image upload preview
    if (clothingFileInput) {
        clothingFileInput.addEventListener('change', function() {
            updatePreview(this, clothingPreview, clothingPreviewContainer);
            
            // Upload the clothing image
            const formData = new FormData();
            formData.append('clothing_image', this.files[0]);
            
            fetch('/upload_clothing', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (!data.success) {
                    showAlert(data.error || 'Error uploading clothing image', 'danger');
                }
                checkTryOnButtonState();
            })
            .catch(error => {
                console.error('Error:', error);
                showAlert('Error uploading clothing image', 'danger');
            });
        });
    }
    
    // Sample clothing selection
    if (sampleClothingItems) {
        sampleClothingItems.forEach(item => {
            item.addEventListener('click', function() {
                // Remove active class from all items
                sampleClothingItems.forEach(i => i.classList.remove('active'));
                
                // Add active class to the clicked item
                this.classList.add('active');
                
                // Update the clothing preview
                const clothingId = this.dataset.clothingId;
                const clothingImage = this.querySelector('img').src;
                clothingPreview.src = clothingImage;
                clothingPreviewContainer.classList.remove('d-none');
                
                // Send the selection to the server
                const formData = new FormData();
                formData.append('clothing_id', clothingId);
                
                fetch('/select_sample_clothing', {
                    method: 'POST',
                    body: formData
                })
                .then(response => response.json())
                .then(data => {
                    if (!data.success) {
                        showAlert(data.error || 'Error selecting clothing', 'danger');
                    }
                    checkTryOnButtonState();
                })
                .catch(error => {
                    console.error('Error:', error);
                    showAlert('Error selecting clothing', 'danger');
                });
            });
        });
    }
    
    // Check if try on button should be enabled
    function checkTryOnButtonState() {
        if (tryOnButton) {
            const personImageSelected = !personPreviewContainer.classList.contains('d-none');
            const clothingImageSelected = !clothingPreviewContainer.classList.contains('d-none');
            
            if (personImageSelected && clothingImageSelected) {
                tryOnButton.disabled = false;
            } else {
                tryOnButton.disabled = true;
            }
        }
    }
    
    // Try on form submission
    const tryOnForm = document.getElementById('try-on-form');
    if (tryOnForm) {
        tryOnForm.addEventListener('submit', function(e) {
            if (loadingIndicator) {
                loadingIndicator.classList.remove('d-none');
            }
            if (tryOnButton) {
                tryOnButton.disabled = true;
                tryOnButton.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Processing...';
            }
        });
    }
    
    // Helper function to show alerts
    function showAlert(message, type) {
        const alertsContainer = document.getElementById('alerts-container');
        if (!alertsContainer) return;
        
        const alert = document.createElement('div');
        alert.className = `alert alert-${type} alert-dismissible fade show`;
        alert.role = 'alert';
        alert.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        `;
        
        alertsContainer.appendChild(alert);
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            alert.classList.remove('show');
            setTimeout(() => {
                alertsContainer.removeChild(alert);
            }, 150);
        }, 5000);
    }
    
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl)
    });
});
