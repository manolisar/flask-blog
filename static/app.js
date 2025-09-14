// Enhanced JavaScript for War & Peace
document.addEventListener('DOMContentLoaded', function() {
    console.log('War & Peace loaded ⚔️');
    
    // Initialize all features
    initializeAnimations();
    initializeToastSystem();
    initializeScrollEffects();
    initializeKeyboardShortcuts();
    initializeThemeSystem();
});

// Animation system
function initializeAnimations() {
    // Add fade-in animation to cards
    const cards = document.querySelectorAll('.group');
    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry, index) => {
            if (entry.isIntersecting) {
                setTimeout(() => {
                    entry.target.classList.add('animate-fadeIn');
                }, index * 100);
            }
        });
    }, { threshold: 0.1 });
    
    cards.forEach(card => observer.observe(card));
}

// Toast notification system
function initializeToastSystem() {
    window.showToast = function(message, type = 'success') {
        const toast = document.createElement('div');
        toast.className = `toast ${type === 'error' ? 'border-l-red-500' : 'border-l-green-500'}`;
        
        const icon = type === 'error' 
            ? '<svg class="w-5 h-5 text-red-500 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>'
            : '<svg class="w-5 h-5 text-green-500 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path></svg>';
        
        toast.innerHTML = `
            <div class="flex items-center">
                ${icon}
                <span class="font-medium">${message}</span>
                <button onclick="closeToast(this)" class="ml-4 text-gray-400 hover:text-gray-600">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                    </svg>
                </button>
            </div>
        `;
        
        document.body.appendChild(toast);
        
        // Show toast
        setTimeout(() => toast.classList.add('show'), 100);
        
        // Auto hide after 5 seconds
        setTimeout(() => closeToast(toast), 5000);
    };
    
    window.closeToast = function(element) {
        const toast = element.tagName === 'BUTTON' ? element.closest('.toast') : element;
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    };
}

// Scroll effects
function initializeScrollEffects() {
    let lastScrollY = window.scrollY;
    const header = document.querySelector('header');
    
    window.addEventListener('scroll', () => {
        const scrollY = window.scrollY;
        
        // Hide/show header on scroll
        if (scrollY > lastScrollY && scrollY > 100) {
            header.style.transform = 'translateY(-100%)';
        } else {
            header.style.transform = 'translateY(0)';
        }
        
        lastScrollY = scrollY;
    });
    
    // Smooth scroll to top
    window.scrollToTop = function() {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    };
}

// Keyboard shortcuts
function initializeKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + K for search (future feature)
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            showToast('Search coming soon! 🔍');
        }
        
        // ESC to close modals
        if (e.key === 'Escape') {
            const modal = document.getElementById('preview-modal');
            if (modal && !modal.classList.contains('hidden')) {
                closePreview();
            }
        }
    });
}

// Theme system (light/dark mode toggle)
function initializeThemeSystem() {
    const theme = localStorage.getItem('theme') || 'light';
    
    // Future: Apply theme
    // document.documentElement.setAttribute('data-theme', theme);
    
    window.toggleTheme = function() {
        const currentTheme = localStorage.getItem('theme') || 'light';
        const newTheme = currentTheme === 'light' ? 'dark' : 'light';
        localStorage.setItem('theme', newTheme);
        showToast(`${newTheme.charAt(0).toUpperCase() + newTheme.slice(1)} mode coming soon!`);
    };
}

// Share functionality for posts
function sharePost() {
    const title = document.querySelector('h1').textContent;
    const url = window.location.href;
    
    if (navigator.share) {
        navigator.share({
            title: title,
            url: url
        }).then(() => {
            showToast('Post shared successfully! 🎉');
        }).catch(() => {
            copyToClipboard(url);
        });
    } else {
        copyToClipboard(url);
    }
}

// Print functionality
function printPost() {
    const printContent = document.querySelector('article').innerHTML;
    const printWindow = window.open('', '', 'width=800,height=600');
    
    printWindow.document.write(`
        <html>
            <head>
                <title>Print Chronicle</title>
                <style>
                    body { font-family: Inter, sans-serif; line-height: 1.6; max-width: 800px; margin: 0 auto; padding: 20px; }
                    h1 { color: #1f2937; margin-bottom: 1rem; }
                    .prose { color: #374151; }
                </style>
            </head>
            <body>${printContent}</body>
        </html>
    `);
    
    printWindow.document.close();
    printWindow.print();
    
    showToast('Opening print dialog... 🖨️');
}

// Copy to clipboard utility
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('Link copied to clipboard! 📋');
    }).catch(() => {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = text;
        document.body.appendChild(textArea);
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
        showToast('Link copied to clipboard! 📋');
    });
}

// Loading state helper
function showLoading(button) {
    const originalText = button.innerHTML;
    button.innerHTML = '<span class="loading"></span> Loading...';
    button.disabled = true;
    
    return function hideLoading() {
        button.innerHTML = originalText;
        button.disabled = false;
    };
}

// Form validation helpers
function validateForm(formId) {
    const form = document.getElementById(formId);
    const inputs = form.querySelectorAll('input[required], textarea[required]');
    let isValid = true;
    
    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.classList.add('border-red-500');
            isValid = false;
        } else {
            input.classList.remove('border-red-500');
        }
    });
    
    return isValid;
}

// Auto-save functionality (for future implementation)
function initializeAutoSave() {
    const titleInput = document.getElementById('title');
    const bodyInput = document.getElementById('body');
    
    if (titleInput && bodyInput) {
        let saveTimeout;
        
        [titleInput, bodyInput].forEach(input => {
            input.addEventListener('input', function() {
                clearTimeout(saveTimeout);
                saveTimeout = setTimeout(() => {
                    const draft = {
                        title: titleInput.value,
                        body: bodyInput.value,
                        timestamp: Date.now()
                    };
                    localStorage.setItem('blog-draft', JSON.stringify(draft));
                    showToast('Draft saved automatically', 'info');
                }, 2000);
            });
        });
        
        // Restore draft on page load
        const savedDraft = localStorage.getItem('blog-draft');
        if (savedDraft) {
            const draft = JSON.parse(savedDraft);
            if (Date.now() - draft.timestamp < 24 * 60 * 60 * 1000) { // 24 hours
                titleInput.value = draft.title;
                bodyInput.value = draft.body;
                if (draft.title || draft.body) {
                    showToast('Draft restored from local storage 📝');
                }
            }
        }
    }
}

// Initialize auto-save when on admin page
if (window.location.pathname.includes('/admin')) {
    initializeAutoSave();
}

// Add smooth transitions to page navigation
function smoothPageTransition() {
    document.body.style.opacity = '0';
    document.body.style.transition = 'opacity 0.3s ease';
    
    window.addEventListener('load', () => {
        document.body.style.opacity = '1';
    });
}

// Initialize page transitions
smoothPageTransition();