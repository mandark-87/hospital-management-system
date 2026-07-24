// ============================================================
//  script.js — Frontend JavaScript Logic
//  TIER 1: PRESENTATION LAYER
// ============================================================

// WHAT IS JAVASCRIPT IN A WEB APP?
// HTML = Structure (skeleton)
// CSS  = Styles (skin/appearance)
// JS   = Behaviour (muscles/actions)
//
// JavaScript in the browser:
// 1. Reacts to user actions (clicks, form submits)
// 2. Sends requests to our Python API (fetch API)
// 3. Updates HTML based on responses (DOM manipulation)
//
// WHAT IS THE DOM?
// DOM = Document Object Model
// The browser converts HTML into a tree of objects.
// JavaScript can read/modify this tree to change the page.
// document.getElementById('myId') → finds element by id

// ============================================================
// GLOBAL CONFIGURATION
// ============================================================

// Base URL of our Python Flask backend
// When developing locally, Flask runs on port 5000
const API_BASE_URL = 'http://52.66.41.76:5000/api';

// WHAT IS localStorage?
// A mini-database in the browser.
// Stores key-value pairs that PERSIST even after closing tab.
// We use it to store the JWT token (keeps user "logged in")

// ============================================================
// SECTION NAVIGATION
// ============================================================

// WHAT IS A FUNCTION?
// A reusable block of code. Define once, call many times.

/**
 * Shows a section and hides all others.
 * This creates a "Single Page Application" feel.
 * @param {string} sectionName - which section to show
 */
function showSection(sectionName) {
    // Get ALL elements with class "section"
    // querySelectorAll returns a NodeList (like an array)
    const sections = document.querySelectorAll('.section');

    // Loop through each section and hide it
    // forEach = run a function for each item in the list
    sections.forEach(section => {
        section.style.display = 'none';  // Hide element
    });

    // Show the requested section
    // Template literal: backtick strings with ${variable}
    const targetSection = document.getElementById(`${sectionName}Section`);
    if (targetSection) {
        targetSection.style.display = 'block';
    }

    // Load doctors when doctors section opens
    if (sectionName === 'doctors') {
        loadDoctors();
    }

    // Check login when appointments section opens
    if (sectionName === 'appointments') {
        checkLoginForBooking();
        loadDoctorsForBooking();
    }

    // Load user's appointments when dashboard opens
    if (sectionName === 'dashboard') {
        loadMyAppointments();
    }
}

// ============================================================
// AUTHENTICATION HELPERS
// ============================================================

/**
 * Get the stored JWT token from localStorage.
 * Returns null if not logged in.
 */
function getToken() {
    return localStorage.getItem('hospital_token');
}

/**
 * Get the stored patient info from localStorage.
 */
function getPatient() {
    const data = localStorage.getItem('hospital_patient');
    // JSON.parse converts JSON string back to JavaScript object
    return data ? JSON.parse(data) : null;
}

/**
 * Check if user is currently logged in.
 */
function isLoggedIn() {
    return getToken() !== null;
}

/**
 * Update navbar based on login status.
 * Shows/hides Login, Register, Logout buttons.
 */
function updateNavbar() {
    const loginItem    = document.getElementById('loginNavItem');
    const registerItem = document.getElementById('registerNavItem');
    const logoutItem   = document.getElementById('logoutNavItem');

    if (isLoggedIn()) {
        // Logged in → hide Login/Register, show Logout
        loginItem.style.display    = 'none';
        registerItem.style.display = 'none';
        logoutItem.style.display   = 'block';

        // Optionally add "My Appointments" link
        const patient = getPatient();
        if (patient) {
            // Could add dynamic nav item here
        }
    } else {
        loginItem.style.display    = 'block';
        registerItem.style.display = 'block';
        logoutItem.style.display   = 'none';
    }
}

/**
 * Logout: clear stored data and redirect to home.
 */
function logout() {
    // Remove items from localStorage
    localStorage.removeItem('hospital_token');
    localStorage.removeItem('hospital_patient');

    updateNavbar();
    showSection('home');
    showAlert('loginAlert', 'Logged out successfully!', 'success');
}

// ============================================================
// ALERT HELPER
// ============================================================

/**
 * Show a success or error message in a form.
 * @param {string} alertId  - the id of the alert div
 * @param {string} message  - text to show
 * @param {string} type     - 'success' or 'error'
 */
function showAlert(alertId, message, type = 'error') {
    const alertEl = document.getElementById(alertId);
    if (!alertEl) return;

    alertEl.textContent = message;
    // Set class dynamically
    alertEl.className = `alert alert-${type}`;
    alertEl.style.display = 'block';

    // Auto-hide after 4 seconds
    // setTimeout runs a function after delay (in milliseconds)
    setTimeout(() => {
        alertEl.style.display = 'none';
    }, 4000);
}

// ============================================================
// API CALL HELPER — THE MOST IMPORTANT FUNCTION
// ============================================================

/**
 * Makes HTTP requests to our Python Flask API.
 * WHAT IS fetch()?
 * fetch() is the browser's built-in HTTP client.
 * It sends requests to URLs and returns responses.
 * It's ASYNCHRONOUS — uses Promises (async/await).
 *
 * WHAT IS async/await?
 * Network requests take time. Instead of blocking everything,
 * async functions "pause" at await and continue when done.
 * async = this function is asynchronous
 * await = wait for this Promise to resolve before continuing
 *
 * @param {string} endpoint  - API path e.g. '/patients/login'
 * @param {string} method    - HTTP method (GET, POST, PUT, DELETE)
 * @param {object} body      - Request body data (for POST/PUT)
 * @param {boolean} auth     - Whether to send JWT token
 * @returns {object}         - { data, error, status }
 */
async function apiCall(endpoint, method = 'GET', body = null, auth = false) {
    try {
        // Build request headers
        // WHAT ARE HEADERS?
        // Extra info sent with the request (like a letter's envelope info)
        const headers = {
            'Content-Type': 'application/json'  // Tell server we're sending JSON
        };

        // Add Authorization header if auth required
        if (auth && getToken()) {
            headers['Authorization'] = `Bearer ${getToken()}`;
        }

        // Build request options
        const options = {
            method: method,
            headers: headers
        };

        // Add body for POST/PUT requests
        // JSON.stringify() converts JS object → JSON string
        if (body) {
            options.body = JSON.stringify(body);
        }

        // Make the actual HTTP request
        // await = wait for response before continuing
        const response = await fetch(`${API_BASE_URL}${endpoint}`, options);

        // Parse JSON response body
        // response.json() returns a Promise, so we await it
        const data = await response.json();

        // Check if request was successful (HTTP status 200-299)
        if (!response.ok) {
            return { error: data.error || 'Something went wrong', data: null };
        }

        return { data: data, error: null };

    } catch (error) {
        // catch = runs if anything above throws an error
        // This usually means network is down or server is off
        console.error('API Error:', error);
        return { error: 'Cannot connect to server. Is Flask running?', data: null };
    }
}

// ============================================================
// PATIENT: REGISTER
// ============================================================

/**
 * Handles the register form submission.
 * @param {Event} event - the form submit event
 */
async function registerPatient(event) {
    // WHAT IS event.preventDefault()?
    // By default, form submit reloads the page.
    // preventDefault() stops that so our JS handles it.
    event.preventDefault();

    // Get values from form fields using their id
    const formData = {
        name:          document.getElementById('regName').value.trim(),
        email:         document.getElementById('regEmail').value.trim(),
        phone:         document.getElementById('regPhone').value.trim(),
        password:      document.getElementById('regPassword').value,
        gender:        document.getElementById('regGender').value,
        date_of_birth: document.getElementById('regDOB').value,
        address:       document.getElementById('regAddress').value.trim()
    };

    // Simple frontend validation
    // (Backend also validates — "Defence in Depth" pattern)
    if (!formData.name || !formData.email || !formData.phone || !formData.password || !formData.gender) {
        showAlert('registerAlert', '⚠️ Please fill all required fields', 'error');
        return; // Stop function here
    }

    if (formData.password.length < 6) {
        showAlert('registerAlert', '⚠️ Password must be at least 6 characters', 'error');
        return;
    }

    // Show loading state on button
    const btn = event.target;
    const originalText = btn.textContent;
    btn.textContent = 'Creating account...';
    btn.disabled = true;

    // Call the API
    const { data, error } = await apiCall('/patients/register', 'POST', formData);

    // Restore button
    btn.textContent = originalText;
    btn.disabled = false;

    if (error) {
        showAlert('registerAlert', `❌ ${error}`, 'error');
        return;
    }

    // SUCCESS!
    showAlert('registerAlert', '✅ Account created! Redirecting to login...', 'success');

    // Wait 1.5 seconds then redirect to login
    setTimeout(() => showSection('login'), 1500);
}

// ============================================================
// PATIENT: LOGIN
// ============================================================

async function loginPatient(event) {
    event.preventDefault();

    const formData = {
        email:    document.getElementById('loginEmail').value.trim(),
        password: document.getElementById('loginPassword').value
    };

    if (!formData.email || !formData.password) {
        showAlert('loginAlert', '⚠️ Please enter email and password', 'error');
        return;
    }

    const btn = event.target;
    btn.textContent = 'Logging in...';
    btn.disabled = true;

    const { data, error } = await apiCall('/patients/login', 'POST', formData);

    btn.textContent = 'Login';
    btn.disabled = false;

    if (error) {
        showAlert('loginAlert', `❌ ${error}`, 'error');
        return;
    }

    // Store token and patient info in localStorage
    // localStorage.setItem(key, value) — both must be strings
    localStorage.setItem('hospital_token', data.token);
    localStorage.setItem('hospital_patient', JSON.stringify(data.patient));

    updateNavbar();
    showAlert('loginAlert', `✅ Welcome ${data.patient.name}!`, 'success');

    // Redirect to dashboard after login
    setTimeout(() => {
        showSection('dashboard');
        updateWelcomeMessage();
    }, 1000);
}

// ============================================================
// LOAD DOCTORS (for doctors section)
// ============================================================

// Store all doctors globally for filtering
let allDoctors = [];

async function loadDoctors() {
    const { data, error } = await apiCall('/doctors/');

    if (error) {
        document.getElementById('doctorsGrid').innerHTML =
            `<p style="color:red">Error loading doctors: ${error}</p>`;
        return;
    }

    allDoctors = data.doctors;

    // Load specializations into filter dropdown
    loadSpecializations();

    // Render doctor cards
    renderDoctors(allDoctors);
}

async function loadSpecializations() {
    const { data } = await apiCall('/doctors/specializations');
    if (!data) return;

    const select = document.getElementById('specialtyFilter');
    // Add each specialization as an option
    data.specializations.forEach(spec => {
        const option = document.createElement('option');  // Create new HTML element
        option.value = spec;
        option.textContent = spec;
        select.appendChild(option);  // Add to select dropdown
    });
}

/**
 * Render doctor cards into the grid.
 * WHAT IS innerHTML?
 * It sets the HTML content inside an element.
 * template literal makes it easy to build HTML strings.
 */
function renderDoctors(doctors) {
    const grid = document.getElementById('doctorsGrid');

    if (doctors.length === 0) {
        grid.innerHTML = '<p style="color: var(--gray-600); text-align:center">No doctors found.</p>';
        return;
    }

    // map() transforms each item in array → new item
    // join('') combines array of strings into one string
    grid.innerHTML = doctors.map(doc => `
        <div class="doctor-card">
            <div class="doctor-avatar">👨‍⚕️</div>
            <div class="doctor-name">${doc.name}</div>
            <div class="doctor-specialty">${doc.specialization}</div>
            <div class="doctor-info">📅 Available: ${doc.available_days || 'Mon-Fri'}</div>
            <div class="doctor-fee">₹${doc.fee} consultation</div>
            <button class="btn btn-primary"
                onclick="bookWithDoctor(${doc.id}, '${doc.name}')">
                Book Appointment
            </button>
        </div>
    `).join('');
}

/**
 * Filter doctors based on search input and specialty.
 * Runs on every keystroke (oninput in HTML).
 */
function filterDoctors() {
    const searchText  = document.getElementById('doctorSearch').value.toLowerCase();
    const specialty   = document.getElementById('specialtyFilter').value;

    // Array .filter() = returns only items that pass the condition
    const filtered = allDoctors.filter(doc => {
        const matchesName = doc.name.toLowerCase().includes(searchText);
        const matchesSpec = !specialty || doc.specialization === specialty;
        // && = AND (both must be true)
        return matchesName && matchesSpec;
    });

    renderDoctors(filtered);
}

// ============================================================
// BOOKING
// ============================================================

function checkLoginForBooking() {
    const notLoggedIn = document.getElementById('notLoggedIn');
    const bookingForm = document.getElementById('bookingForm');

    if (isLoggedIn()) {
        notLoggedIn.style.display = 'none';
        bookingForm.style.display = 'block';

        // Set minimum date to today (can't book in the past)
        const today = new Date().toISOString().split('T')[0]; // 'YYYY-MM-DD'
        document.getElementById('bookDate').min = today;
    } else {
        notLoggedIn.style.display = 'block';
        bookingForm.style.display = 'none';
    }
}

async function loadDoctorsForBooking() {
    if (!isLoggedIn()) return;

    const { data } = await apiCall('/doctors/');
    if (!data) return;

    const select = document.getElementById('bookDoctor');
    select.innerHTML = '<option value="">Choose a doctor...</option>';

    data.doctors.forEach(doc => {
        const option = document.createElement('option');
        option.value = doc.id;
        option.textContent = `${doc.name} — ${doc.specialization} (₹${doc.fee})`;
        select.appendChild(option);
    });
}

// When a doctor clicks "Book Appointment" from the doctors page
function bookWithDoctor(doctorId, doctorName) {
    if (!isLoggedIn()) {
        showSection('login');
        return;
    }
    showSection('appointments');

    // Pre-select the doctor in the dropdown
    setTimeout(() => {
        document.getElementById('bookDoctor').value = doctorId;
    }, 300);
}

let selectedSlot = null; // Track which time slot is selected

async function loadSlots() {
    const doctorId = document.getElementById('bookDoctor').value;
    const date = document.getElementById('bookDate').value;

    if (!doctorId || !date) return;

    const slotsContainer = document.getElementById('slotsContainer');
    const slotsGrid = document.getElementById('slotsGrid');

    slotsGrid.innerHTML = '<p>Loading slots...</p>';
    slotsContainer.style.display = 'block';

    const { data, error } = await apiCall(`/doctors/${doctorId}/slots?date=${date}`);

    if (error || !data) {
        slotsGrid.innerHTML = '<p style="color:red">Error loading slots</p>';
        return;
    }

    selectedSlot = null; // Reset selection

    if (data.available_slots.length === 0) {
        slotsGrid.innerHTML = '<p style="color:orange">No slots available for this date.</p>';
        return;
    }

    // Render time slot buttons
    slotsGrid.innerHTML = data.available_slots.map(slot => `
        <button class="slot-btn" onclick="selectSlot(this, '${slot}')">
            ${slot}
        </button>
    `).join('');
}

function selectSlot(btn, slot) {
    // Remove 'selected' class from all slot buttons
    document.querySelectorAll('.slot-btn').forEach(b => b.classList.remove('selected'));

    // Add 'selected' to clicked button
    btn.classList.add('selected');
    selectedSlot = slot;
}

async function bookAppointment() {
    if (!isLoggedIn()) {
        showSection('login');
        return;
    }

    const doctorId = document.getElementById('bookDoctor').value;
    const date     = document.getElementById('bookDate').value;
    const symptoms = document.getElementById('bookSymptoms').value;

    // Validate all fields filled
    if (!doctorId || !date || !selectedSlot) {
        showAlert('bookAlert', '⚠️ Please select a doctor, date, and time slot', 'error');
        return;
    }

    const bookingData = {
        doctor_id:        parseInt(doctorId),  // parseInt converts string → integer
        appointment_date: date,
        time_slot:        selectedSlot,
        symptoms:         symptoms
    };

    // auth = true because this endpoint requires JWT token
    const { data, error } = await apiCall('/appointments/book', 'POST', bookingData, true);

    if (error) {
        showAlert('bookAlert', `❌ ${error}`, 'error');
        return;
    }

    showAlert('bookAlert', '✅ Appointment booked successfully!', 'success');

    // Reset form
    selectedSlot = null;
    document.getElementById('bookDoctor').value = '';
    document.getElementById('bookDate').value = '';
    document.getElementById('slotsContainer').style.display = 'none';

    // Go to dashboard to see the appointment
    setTimeout(() => showSection('dashboard'), 1500);
}

// ============================================================
// MY APPOINTMENTS DASHBOARD
// ============================================================

function updateWelcomeMessage() {
    const patient = getPatient();
    if (patient) {
        document.getElementById('welcomeUser').textContent =
            `Welcome, ${patient.name}! Here are your appointments.`;
    }
}

async function loadMyAppointments() {
    if (!isLoggedIn()) {
        showSection('login');
        return;
    }

    updateWelcomeMessage();

    const list = document.getElementById('appointmentsList');
    list.innerHTML = '<p>Loading your appointments...</p>';

    // auth = true — needs JWT token
    const { data, error } = await apiCall('/patients/my-appointments', 'GET', null, true);

    if (error) {
        list.innerHTML = `<p style="color:red">Error: ${error}</p>`;
        return;
    }

    if (data.appointments.length === 0) {
        list.innerHTML = `
            <div style="text-align:center; padding: 2rem; color: var(--gray-600)">
                <p style="font-size:3rem">📋</p>
                <p>No appointments yet.</p>
                <button class="btn btn-primary" style="margin-top:1rem"
                    onclick="showSection('appointments')">
                    Book Your First Appointment
                </button>
            </div>`;
        return;
    }

    // Render appointment cards
    list.innerHTML = data.appointments.map(appt => `
        <div class="appointment-card">
            <div>
                <strong>${appt.doctor_name}</strong>
                <div style="color: var(--gray-600); font-size:0.9rem">
                    ${appt.specialization}
                </div>
                <div style="margin-top: 0.5rem">
                    📅 ${appt.appointment_date} &nbsp; 🕐 ${appt.time_slot}
                </div>
                ${appt.symptoms ?
                    `<div style="color: var(--gray-600); font-size:0.85rem; margin-top:0.3rem">
                        Symptoms: ${appt.symptoms}
                    </div>` : ''
                }
            </div>
            <div style="display:flex; flex-direction:column; align-items:flex-end; gap:0.5rem">
                <span class="appt-status status-${appt.status.toLowerCase()}">
                    ${appt.status}
                </span>
                ${appt.status === 'Pending' || appt.status === 'Confirmed' ?
                    `<button class="cancel-btn"
                        onclick="cancelAppointment(${appt.id})">
                        Cancel
                    </button>` : ''
                }
            </div>
        </div>
    `).join('');
}

async function cancelAppointment(apptId) {
    // confirm() shows browser confirmation dialog
    if (!confirm('Are you sure you want to cancel this appointment?')) return;

    const { data, error } = await apiCall(
        `/appointments/${apptId}/cancel`, 'PUT', null, true
    );

    if (error) {
        alert(`Error: ${error}`);
        return;
    }

    alert('Appointment cancelled successfully.');
    loadMyAppointments(); // Reload the list
}

// ============================================================
// UTILITY: Toggle password visibility
// ============================================================

function togglePassword(inputId) {
    const input = document.getElementById(inputId);
    // Ternary operator: condition ? valueIfTrue : valueIfFalse
    input.type = input.type === 'password' ? 'text' : 'password';
}

// ============================================================
// INITIALISE ON PAGE LOAD
// ============================================================

// WHAT IS DOMContentLoaded?
// Fires when the HTML is fully loaded and parsed.
// We wait for this before running JS that touches the DOM.
document.addEventListener('DOMContentLoaded', function() {
    console.log('🏥 Hospital Management System loaded!');

    // Update navbar based on existing login state
    updateNavbar();

    // Show home section by default
    showSection('home');

    // If user is already logged in (token in localStorage),
    // add a Dashboard link to the nav
    if (isLoggedIn()) {
        const patient = getPatient();
        console.log(`Welcome back, ${patient?.name}`);
    }
});

// ============================================================
// KEY CONCEPTS LEARNED IN THIS FILE:
// 1. fetch() / async-await — HTTP requests from browser
// 2. localStorage — persistent client-side storage
// 3. DOM manipulation — getElementById, innerHTML, style
// 4. Event handling — addEventListener, onclick, oninput
// 5. Array methods — forEach, map, filter, join
// 6. JSON.stringify / JSON.parse — convert between obj and string
// 7. Template literals (``) — build HTML strings with variables
// 8. Ternary operator — condition ? a : b
// 9. JWT in frontend — storing and sending tokens
// 10. SPA pattern — show/hide sections instead of page reload
// ============================================================
