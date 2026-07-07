document.addEventListener('DOMContentLoaded', () => {
    const slides = document.querySelectorAll('.slide');
    const prevBtn = document.getElementById('prev-btn');
    const nextBtn = document.getElementById('next-btn');
    const progressBar = document.getElementById('progress-bar');
    const slideNumber = document.getElementById('slide-number');
    const slideSelector = document.getElementById('slide-selector');
    
    let currentSlide = 0;
    const totalSlides = slides.length;

    // Load initial slide from hash if valid
    const hash = window.location.hash;
    if (hash && hash.startsWith('#slide-')) {
        const slideIdx = parseInt(hash.replace('#slide-', ''), 10) - 1;
        if (slideIdx >= 0 && slideIdx < totalSlides) {
            currentSlide = slideIdx;
        }
    }

    function updateSlide(direction = 'none') {
        slides.forEach((slide, idx) => {
            slide.classList.remove('active', 'prev-slide');
            if (idx === currentSlide) {
                slide.classList.add('active');
            } else if (idx < currentSlide) {
                slide.classList.add('prev-slide');
            }
        });

        // Update Nav controls
        prevBtn.disabled = currentSlide === 0;
        nextBtn.disabled = currentSlide === totalSlides - 1;

        // Update Progress Bar
        const percentage = ((currentSlide + 1) / totalSlides) * 100;
        progressBar.style.width = `${percentage}%`;

        // Update Slide Number text
        slideNumber.textContent = `${currentSlide + 1} / ${totalSlides}`;

        // Update Dropdown Selector
        slideSelector.value = currentSlide;

        // Update URL hash
        window.location.hash = `slide-${currentSlide + 1}`;
    }

    // Nav button events
    prevBtn.addEventListener('click', () => {
        if (currentSlide > 0) {
            currentSlide--;
            updateSlide('prev');
        }
    });

    nextBtn.addEventListener('click', () => {
        if (currentSlide < totalSlides - 1) {
            currentSlide++;
            updateSlide('next');
        }
    });

    // Dropdown selection event
    slideSelector.addEventListener('change', (e) => {
        currentSlide = parseInt(e.target.value, 10);
        updateSlide();
    });

    // Keyboard navigation
    document.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') {
            // Prevent default spacebar scrolling
            if (e.key === ' ') e.preventDefault();
            if (currentSlide < totalSlides - 1) {
                currentSlide++;
                updateSlide('next');
            }
        } else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {
            if (currentSlide > 0) {
                currentSlide--;
                updateSlide('prev');
            }
        } else if (e.key === 'Home') {
            currentSlide = 0;
            updateSlide();
        } else if (e.key === 'End') {
            currentSlide = totalSlides - 1;
            updateSlide();
        }
    });

    // Copy to clipboard helper
    window.copyToClipboard = function(btn, elementId) {
        const codeElement = document.getElementById(elementId);
        if (!codeElement) return;

        // Extract pure text without line numbers or syntax tags
        const textToCopy = codeElement.innerText || codeElement.textContent;

        navigator.clipboard.writeText(textToCopy).then(() => {
            const originalText = btn.textContent;
            btn.textContent = 'Copied!';
            btn.style.borderColor = '#00ffd0';
            btn.style.color = '#00ffd0';
            
            setTimeout(() => {
                btn.textContent = originalText;
                btn.style.borderColor = '';
                btn.style.color = '';
            }, 2000);
        }).catch(err => {
            console.error('Failed to copy text: ', err);
        });
    };

    // Initialize slide on page load
    updateSlide();
});
