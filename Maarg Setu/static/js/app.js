/**
 * MAARGSETU - Global Application JS
 * Bilingual i18n (EN / HI), Web Speech Voice Search, Geolocation Helpers, and UI Utilities
 */

const I18N_DICTIONARY = {
  en: {
    'brand_tagline': 'Connecting Routes, Empowering Journeys.',
    'nav_home': 'Home',
    'nav_find_routes': 'Find Routes',
    'nav_nearby_stops': 'Nearby Stops',
    'nav_explore': 'Explore Routes',
    'nav_about': 'About & Impact',
    'nav_login': 'Login',
    'nav_register': 'Register',
    'nav_dashboard': 'My Dashboard',
    'nav_admin': 'Admin Portal',
    'nav_logout': 'Logout',
    'nav_plan_journey': 'Plan Your Journey',
    'demo_banner_prefix': 'Demonstration Prototype:',
    'demo_banner_text': 'All routes, stops, and schedules shown are sample data designed for Ludhiana city mobility testing.',
    
    // Hero & Search
    'hero_heading': 'Your Journey, Made Smarter.',
    'hero_subheading': 'Intelligent multimodal public transit navigation for Indian cities. Discover direct and transfer bus routes, stop sequences, schedules, and fare estimates with zero guesswork.',
    'label_source': 'Starting Location / From',
    'label_destination': 'Destination / To',
    'label_departure': 'Departure Time',
    'label_preference': 'Travel Preference',
    'ph_source': 'e.g. Ludhiana Railway Station or Clock Tower...',
    'ph_destination': 'e.g. PAU Gate 2 or BRS Nagar...',
    'btn_use_location': 'Use Current Location',
    'btn_search_routes': 'Search Available Routes',
    'btn_swap': 'Swap Locations',
    'pref_recommended': 'Recommended (Balanced)',
    'pref_fastest': 'Fastest Route',
    'pref_transfers': 'Fewest Transfers',
    'pref_fare': 'Lowest Estimated Fare',
    'pref_accessible': 'Wheelchair Accessible Only',

    // Sections
    'sec_why_title': 'Why Choose MAARGSETU?',
    'sec_why_subtitle': 'Built from the ground up to solve daily public transit hurdles in Indian cities.',
    'sec_features_title': 'Intelligent Transit Capabilities',
    'sec_how_title': 'How It Works in 3 Simple Steps',
    'sec_impact_title': 'Social Impact & Accessible Mobility',
    'announcements_title': 'Transit Notices & Live Advisory',

    // Route Results
    'results_heading': 'Available Route Options',
    'view_on_map': 'View on Map',
    'btn_save_fav': 'Save Route',
    'badge_direct': 'Direct Bus (0 Transfers)',
    'badge_transfer': 'Transfer Required',
    'step_by_step_guide': 'Step-by-Step Journey Instructions',

    // Common Buttons
    'btn_close': 'Close',
    'btn_apply': 'Apply',
    'loading': 'Finding optimal routes...'
  },

  hi: {
    'brand_tagline': 'मार्गों को जोड़ना, यात्राओं को सुगम बनाना।',
    'nav_home': 'मुख्य पृष्ठ',
    'nav_find_routes': 'मार्ग खोजें',
    'nav_nearby_stops': 'निकटतम बस स्टॉप',
    'nav_explore': 'रूट डायरेक्टरी',
    'nav_about': 'हमारे बारे में',
    'nav_login': 'लॉग इन',
    'nav_register': 'पंजीकरण करें',
    'nav_dashboard': 'मेरा डैशबोर्ड',
    'nav_admin': 'व्यवस्थापक पोर्टल',
    'nav_logout': 'लॉग आउट',
    'nav_plan_journey': 'यात्रा की योजना बनाएं',
    'demo_banner_prefix': 'डेमो प्रोटोटाइप:',
    'demo_banner_text': 'दिखाए गए सभी रूट, बस स्टॉप और समय सारिणी लुधियाना शहर के गतिशीलता परीक्षण के लिए नमूना डेटा हैं।',

    // Hero & Search
    'hero_heading': 'आपकी यात्रा, अब और भी आसान।',
    'hero_subheading': 'भारतीय शहरों के लिए स्मार्ट सार्वजनिक परिवहन नेविगेशन। डायरेक्ट व ट्रांसफर बस रूट, स्टॉप क्रम, समय सारिणी और अनुमानित किराए की सटीक जानकारी पाएं।',
    'label_source': 'प्रारंभिक स्थान (कहाँ से)',
    'label_destination': 'गंतव्य स्थान (कहाँ तक)',
    'label_departure': 'प्रस्थान का समय',
    'label_preference': 'यात्रा प्राथमिकता',
    'ph_source': 'उदा. लुधियाना रेलवे स्टेशन या घंटा घर...',
    'ph_destination': 'उदा. पीएयू गेट २ या बीआरएस नगर...',
    'btn_use_location': 'वर्तमान स्थान का उपयोग करें',
    'btn_search_routes': 'उपलब्ध मार्ग खोजें',
    'btn_swap': 'स्थान आपस में बदलें',
    'pref_recommended': 'सुझाया गया (संतुलित)',
    'pref_fastest': 'सबसे तेज़ मार्ग',
    'pref_transfers': 'न्यूनतम बस बदलाव',
    'pref_fare': 'सबसे कम अनुमानित किराया',
    'pref_accessible': 'व्हीलचेयर सुलभ मार्ग केवल',

    // Sections
    'sec_why_title': 'मार्गसेतु ही क्यों चुनें?',
    'sec_why_subtitle': 'भारतीय शहरों में दैनिक सार्वजनिक परिवहन की चुनौतियों को हल करने के लिए निर्मित।',
    'sec_features_title': 'स्मार्ट परिवहन सुविधाएं',
    'sec_how_title': '३ आसान चरणों में यात्रा प्लान करें',
    'sec_impact_title': 'सामाजिक प्रभाव और सुलभ यात्रा',
    'announcements_title': 'परिवहन सूचनाएं एवं नोटिस',

    // Route Results
    'results_heading': 'उपलब्ध मार्ग विकल्प',
    'view_on_map': 'मानचित्र पर देखें',
    'btn_save_fav': 'रूट सुरक्षित करें',
    'badge_direct': 'सीधी बस (० बदलाव)',
    'badge_transfer': 'बस बदलाव आवश्यक',
    'step_by_step_guide': 'चरण-दर-चरण यात्रा निर्देश',

    // Common Buttons
    'btn_close': 'बंद करें',
    'btn_apply': 'लागू करें',
    'loading': 'सर्वश्रेष्ठ मार्ग खोज रहे हैं...'
  }
};

let currentLanguage = localStorage.getItem('maargsetu_lang') || 'en';

function applyLanguage(lang) {
  currentLanguage = lang;
  localStorage.setItem('maargsetu_lang', lang);
  
  const dict = I18N_DICTIONARY[lang] || I18N_DICTIONARY['en'];
  
  // Update elements with data-i18n
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (dict[key]) {
      el.textContent = dict[key];
    }
  });

  // Update placeholders
  document.querySelectorAll('[data-i18n-ph]').forEach(el => {
    const key = el.getAttribute('data-i18n-ph');
    if (dict[key]) {
      el.placeholder = dict[key];
    }
  });

  // Update language toggle button label
  const toggleBtn = document.getElementById('langToggleText');
  if (toggleBtn) {
    toggleBtn.textContent = lang === 'en' ? 'हिन्दी' : 'English';
  }
}

function toggleLanguage() {
  const nextLang = currentLanguage === 'en' ? 'hi' : 'en';
  applyLanguage(nextLang);
}

// -------------------------------------------------------------
// BROWSER VOICE SEARCH (SPEECH RECOGNITION API)
// -------------------------------------------------------------
function initVoiceSearch() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

  document.querySelectorAll('.btn-voice-input').forEach(btn => {
    btn.addEventListener('click', function(e) {
      e.preventDefault();
      const targetInputId = this.getAttribute('data-target-input');
      const targetInput = document.getElementById(targetInputId);
      if (!targetInput) return;

      if (!SpeechRecognition) {
        alert(currentLanguage === 'hi' 
          ? 'आपके ब्राउज़र में वॉइस सर्च समर्थित नहीं है। कृपया लिखकर खोजें।' 
          : 'Voice search is not supported in this browser. Please use typed search.');
        return;
      }

      const recognition = new SpeechRecognition();
      recognition.lang = currentLanguage === 'hi' ? 'hi-IN' : 'en-IN';
      recognition.continuous = false;
      recognition.interimResults = false;

      this.classList.add('listening');
      const originalTitle = this.title;
      this.title = currentLanguage === 'hi' ? 'बोलिए... सुन रहे हैं' : 'Listening... Speak now';

      recognition.onstart = () => {
        showToast(
          currentLanguage === 'hi' ? 'कृपया बस स्टॉप या इलाके का नाम बोलें...' : 'Listening... Speak bus stop or landmark name',
          'info'
        );
      };

      recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        targetInput.value = transcript.trim();
        targetInput.dispatchEvent(new Event('input', { bubbles: true }));
        showToast(`Recognized: "${transcript}"`, 'success');
      };

      recognition.onerror = (event) => {
        console.warn('Speech recognition error:', event.error);
        showToast('Voice recognition could not detect audio. Please type manually.', 'warning');
        this.classList.remove('listening');
        this.title = originalTitle;
      };

      recognition.onend = () => {
        this.classList.remove('listening');
        this.title = originalTitle;
      };

      recognition.start();
    });
  });
}

// -------------------------------------------------------------
// GEOLOCATION HELPERS
// -------------------------------------------------------------
function getCurrentUserLocation(onSuccess, onError) {
  if (!navigator.geolocation) {
    if (onError) onError('Geolocation is not supported by your browser.');
    return;
  }

  const options = {
    enableHighAccuracy: true,
    timeout: 10000,
    maximumAge: 30000
  };

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      onSuccess({
        latitude: pos.coords.latitude,
        longitude: pos.coords.longitude,
        accuracy: pos.coords.accuracy
      });
    },
    (err) => {
      let msg = 'Location access denied or unavailable.';
      if (err.code === 1) msg = 'Location permission was denied by user.';
      else if (err.code === 2) msg = 'Position unavailable. Check device GPS.';
      else if (err.code === 3) msg = 'Location request timed out.';
      if (onError) onError(msg);
    },
    options
  );
}

// -------------------------------------------------------------
// TOAST NOTIFICATIONS
// -------------------------------------------------------------
function showToast(message, type = 'info') {
  let toastContainer = document.getElementById('maargsetuToastContainer');
  if (!toastContainer) {
    toastContainer = document.createElement('div');
    toastContainer.id = 'maargsetuToastContainer';
    toastContainer.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    toastContainer.style.zIndex = '9999';
    document.body.appendChild(toastContainer);
  }

  const bgClass = type === 'success' ? 'bg-success text-white' :
                  type === 'danger' ? 'bg-danger text-white' :
                  type === 'warning' ? 'bg-warning text-dark' : 'bg-primary text-white';

  const toastEl = document.createElement('div');
  toastEl.className = `toast align-items-center ${bgClass} border-0 shadow-lg`;
  toastEl.setAttribute('role', 'alert');
  toastEl.setAttribute('aria-live', 'assertive');
  toastEl.setAttribute('aria-atomic', 'true');
  toastEl.innerHTML = `
    <div class="d-flex">
      <div class="toast-body fw-medium">${message}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
    </div>
  `;

  toastContainer.appendChild(toastEl);
  const toast = new bootstrap.Toast(toastEl, { delay: 4000 });
  toast.show();

  toastEl.addEventListener('hidden.bs.toast', () => {
    toastEl.remove();
  });
}

// Initialize on DOM Ready
document.addEventListener('DOMContentLoaded', () => {
  applyLanguage(currentLanguage);
  initVoiceSearch();
});
