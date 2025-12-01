// Egg Fertility Detection - Main JavaScript

// DOM Content Loaded Event
document.addEventListener('DOMContentLoaded', function() {
    // Initialize upload functionality
    initializeUpload();
    
    // Initialize progress bars
    initializeProgressBars();
    
    // Initialize image hover effects
    initializeImageEffects();
});

// Upload functionality
function initializeUpload() {
    const uploadArea = document.getElementById('uploadArea');
    const imageInput = document.getElementById('imageInput');
    const imagePreview = document.getElementById('imagePreview');
    const previewImg = document.getElementById('previewImg');
    const submitBtn = document.getElementById('submitBtn');
    const uploadForm = document.getElementById('uploadForm');

    if (!uploadArea || !imageInput) return;

    // Click to upload
    uploadArea.addEventListener('click', function(e) {
        if (e.target.id !== 'imageInput') {
            imageInput.click();
        }
    });

    // File input change
    imageInput.addEventListener('change', function(e) {
        handleFiles(e.target.files);
    });

    // Drag and drop events
    uploadArea.addEventListener('dragover', function(e) {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', function(e) {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', function(e) {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            imageInput.files = files;
            handleFiles(files);
        }
    });

    // Handle file selection
    function handleFiles(files) {
        if (files.length > 0) {
            const file = files[0];
            if (file.type.startsWith('image/')) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    if (previewImg && imagePreview) {
                        previewImg.src = e.target.result;
                        imagePreview.style.display = 'block';
                    }
                    if (submitBtn) {
                        submitBtn.disabled = false;
                    }
                };
                reader.readAsDataURL(file);
            } else {
                showAlert('Please select a valid image file.', 'danger');
            }
        }
    }

    // Form submission
    if (uploadForm) {
        uploadForm.addEventListener('submit', function(e) {
            if (submitBtn) {
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
                submitBtn.disabled = true;
                submitBtn.classList.add('btn-loading');
            }
        });
    }
}

// Initialize progress bars with animation
function initializeProgressBars() {
    const progressBars = document.querySelectorAll('[data-width]');
    progressBars.forEach(function(progressBar) {
        const width = progressBar.getAttribute('data-width');
        if (width) {
            // Start with 0 width, then animate
            progressBar.style.width = '0%';
            setTimeout(function() {
                progressBar.style.width = width + '%';
            }, 100);
        }
    });
}

// Initialize image hover effects
function initializeImageEffects() {
    // Add loading states to images
    const images = document.querySelectorAll('img[src*="egg_images"]');
    images.forEach(function(img) {
        img.addEventListener('load', function() {
            this.classList.add('loaded');
        });
        
        img.addEventListener('error', function() {
            this.src = '/static/images/placeholder-egg.png'; // Fallback image
            this.alt = 'Image not available';
        });
    });
}

// Utility function to show alerts
function showAlert(message, type = 'info') {
    const alertContainer = document.querySelector('.container');
    if (alertContainer) {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show mt-3`;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        `;
        alertContainer.insertBefore(alertDiv, alertContainer.firstChild);
        
        // Auto-dismiss after 5 seconds
        setTimeout(function() {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
}

// Loading overlay functions
function showLoading() {
    const overlay = document.createElement('div');
    overlay.id = 'loadingOverlay';
    overlay.innerHTML = `
        <div class="d-flex justify-content-center align-items-center h-100">
            <div class="text-center text-white">
                <div class="spinner-border mb-3" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <h4>Analyzing Image...</h4>
                <p>Please wait while our AI processes your image.</p>
            </div>
        </div>
    `;
    overlay.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(102, 126, 234, 0.8);
        z-index: 9999;
        display: flex;
    `;
    document.body.appendChild(overlay);
}

function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.remove();
    }
}

// Image zoom modal functionality
function showImageModal(imageSrc, title = 'Egg Analysis') {
    const modal = document.createElement('div');
    modal.className = 'modal fade';
    modal.innerHTML = `
        <div class="modal-dialog modal-lg">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">${title}</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body text-center">
                    <img src="${imageSrc}" class="img-fluid" alt="${title}">
                </div>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
    
    const bsModal = new bootstrap.Modal(modal);
    bsModal.show();
    
    modal.addEventListener('hidden.bs.modal', function() {
        modal.remove();
    });
}

// Add click handlers for image zoom
document.addEventListener('click', function(e) {
    if (e.target.matches('.analysis-image, .history-image')) {
        e.preventDefault();
        showImageModal(e.target.src, 'Egg Analysis Image');
    }
});

// Statistics animation for history page
function animateStatistics() {
    const statNumbers = document.querySelectorAll('.stat-number');
    statNumbers.forEach(function(stat) {
        const finalValue = parseInt(stat.textContent);
        let currentValue = 0;
        const increment = finalValue / 20;
        const timer = setInterval(function() {
            currentValue += increment;
            if (currentValue >= finalValue) {
                currentValue = finalValue;
                clearInterval(timer);
            }
            stat.textContent = Math.floor(currentValue);
        }, 50);
    });
}

// Initialize statistics animation on history page
if (window.location.pathname.includes('history')) {
    document.addEventListener('DOMContentLoaded', function() {
        setTimeout(animateStatistics, 500);
    });
}