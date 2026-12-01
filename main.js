
// SUMMORA - Main website interactions

// ------------------------------
// 1. LIGHT AND DARK THEME
// ------------------------------

const themeToggle = document.getElementById("themeToggle");
const themeIcon = document.querySelector(".theme-icon");

const savedTheme = localStorage.getItem("summora-theme");
const systemTheme = window.matchMedia("(prefers-color-scheme: dark)");

function updateThemeIcon(theme) {
    if (themeIcon) {
        themeIcon.textContent = theme === "dark" ? "☀" : "☾";
    }

    if (themeToggle) {
        themeToggle.setAttribute(
            "aria-label",
            theme === "dark" ? "Switch to light theme" : "Switch to dark theme"
        );
    }
}

function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    updateThemeIcon(theme);
}

// Use the saved theme, or follow the device theme.
if (savedTheme === "light" || savedTheme === "dark") {
    applyTheme(savedTheme);
} else {
    document.documentElement.removeAttribute("data-theme");
    updateThemeIcon(systemTheme.matches ? "dark" : "light");
}

// Switch theme when the button is clicked.
if (themeToggle) {
    themeToggle.addEventListener("click", function () {
        const currentTheme =
            document.documentElement.getAttribute("data-theme") ||
            (systemTheme.matches ? "dark" : "light");

        const newTheme = currentTheme === "dark" ? "light" : "dark";

        applyTheme(newTheme);
        localStorage.setItem("summora-theme", newTheme);
    });
}

// Follow system changes until the user manually selects a theme.
systemTheme.addEventListener("change", function (event) {
    if (!localStorage.getItem("summora-theme")) {
        document.documentElement.removeAttribute("data-theme");
        updateThemeIcon(event.matches ? "dark" : "light");
    }
});

// ------------------------------
// 2. MOBILE NAVIGATION
// ------------------------------

const menuToggle = document.getElementById("menuToggle");
const navLinks = document.getElementById("navLinks");

function closeMenu() {
    if (!menuToggle || !navLinks) return;

    navLinks.classList.remove("active");
    menuToggle.classList.remove("active");
    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "Open navigation menu");
}

// Open and close the mobile menu.
if (menuToggle && navLinks) {
    menuToggle.addEventListener("click", function () {
        const isOpen = navLinks.classList.toggle("active");

        menuToggle.classList.toggle("active", isOpen);
        menuToggle.setAttribute("aria-expanded", String(isOpen));
        menuToggle.setAttribute(
            "aria-label",
            isOpen ? "Close navigation menu" : "Open navigation menu"
        );
    });

    // Close menu after selecting a navigation link.
    navLinks.querySelectorAll("a").forEach(function (link) {
        link.addEventListener("click", closeMenu);
    });

    // Close menu when Escape is pressed.
    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            closeMenu();
        }
    });
}


// ------------------------------
// 3. WORKSPACE ELEMENTS
// ------------------------------

const originalText = document.getElementById("originalText");
const wordCounter = document.getElementById("wordCounter");
const inputMessage = document.getElementById("inputMessage");

const clearButton = document.getElementById("clearButton");
const generateButton = document.getElementById("generateButton");

const workspaceMessage = document.getElementById("workspaceMessage");
const resultsStatus = document.getElementById("resultsStatus");

const abstractiveOutput = document.getElementById("abstractiveOutput");
const extractiveOutput = document.getElementById("extractiveOutput");

const abstractiveStats = document.getElementById("abstractiveStats");
const extractiveStats = document.getElementById("extractiveStats");

const copyAbstractive = document.getElementById("copyAbstractive");
const copyExtractive = document.getElementById("copyExtractive");

const MAX_WORDS = 1000;


// ------------------------------
// 4. WORD COUNTER
// ------------------------------

function countWords(text) {
    const trimmedText = text.trim();

    if (!trimmedText) {
        return 0;
    }

    return trimmedText.split(/\s+/).length;
}

function updateWordCounter() {
    if (!originalText || !wordCounter) return;

    const wordCount = countWords(originalText.value);

    wordCounter.textContent = `${wordCount} / ${MAX_WORDS} words`;

    if (wordCount > MAX_WORDS) {
        wordCounter.style.color = "#e05252";

        if (inputMessage) {
            inputMessage.textContent = "You have exceeded the 1,000-word limit.";
            inputMessage.style.color = "#e05252";
        }
    } else {
        wordCounter.style.color = "";

        if (inputMessage) {
            inputMessage.textContent = "Maximum 1,000 words";
            inputMessage.style.color = "";
        }
    }
}

if (originalText) {
    originalText.addEventListener("input", function () {
        updateWordCounter();

        if (workspaceMessage) {
            workspaceMessage.textContent = "";
        }

        // Prevent showing old results for changed text.
        if (resultsStatus) {
            resultsStatus.textContent = "Input changed — generate again";
        }
    });

    updateWordCounter();
}


// ------------------------------
// 5. CLEAR INPUT AND RESULTS
// ------------------------------

function resetResults() {
    if (abstractiveOutput) {
        abstractiveOutput.innerHTML =
            "<p>Your abstractive summary will appear here after generation.</p>";
    }

    if (extractiveOutput) {
        extractiveOutput.innerHTML =
            "<p>Your extractive summary will appear here after generation.</p>";
    }

    if (abstractiveStats) {
        abstractiveStats.textContent = "0 words";
    }

    if (extractiveStats) {
        extractiveStats.textContent = "0 words";
    }

    if (resultsStatus) {
        resultsStatus.textContent = "Waiting for your text";
    }
}

if (clearButton) {
    clearButton.addEventListener("click", function () {
        if (originalText) {
            originalText.value = "";
        }

        updateWordCounter();
        resetResults();

        if (workspaceMessage) {
            workspaceMessage.textContent = "Text and results cleared.";
        }
    });
}


// ------------------------------
// 6. GENERATE BUTTON VALIDATION
// ------------------------------

if (generateButton) {
    generateButton.addEventListener("click", function () {

        if (!originalText) return;

        const text = originalText.value.trim();
        const wordCount = countWords(text);

        if (!text) {
            workspaceMessage.textContent = "Please enter some text first.";
            originalText.focus();
            return;
        }

        if (wordCount > MAX_WORDS) {
            workspaceMessage.textContent =
                "Your text exceeds the 1,000-word limit. Please shorten it.";
            originalText.focus();
            return;
        }

        const selectedLength = document.querySelector(
            'input[name="summaryLength"]:checked'
        );

        if (!selectedLength) {
            workspaceMessage.textContent =
                "Please select a summary length.";
            return;
        }

        workspaceMessage.textContent =
            "Input validated! The summarisation engine will be connected next.";

        if (resultsStatus) {
            resultsStatus.textContent = "Ready for engine integration";
        }
    });
}


// ------------------------------
// 7. COPY SUMMARY
// ------------------------------

async function copySummary(outputElement, button) {

    if (!outputElement || !button) return;

    const summaryText = outputElement.innerText.trim();

    if (
        !summaryText ||
        summaryText.includes("will appear here after generation")
    ) {
        workspaceMessage.textContent =
            "There is no generated summary to copy yet.";
        return;
    }

    try {
        await navigator.clipboard.writeText(summaryText);

        const originalButtonText = button.textContent;
        button.textContent = "Copied!";

        setTimeout(function () {
            button.textContent = originalButtonText;
        }, 1500);

    } catch (error) {
        workspaceMessage.textContent =
            "Copy failed. Please select and copy the text manually.";
    }
}

if (copyAbstractive) {
    copyAbstractive.addEventListener("click", function () {
        copySummary(abstractiveOutput, copyAbstractive);
    });
}

if (copyExtractive) {
    copyExtractive.addEventListener("click", function () {
        copySummary(extractiveOutput, copyExtractive);
    });
}
