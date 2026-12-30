const thought = document.getElementById("thought");
const count = document.getElementById("count");
const moodButtons = document.querySelectorAll(".mood");
const continueButton = document.getElementById("continue");
const note = document.getElementById("note");

let selectedMood = "Cozy";

// Character counter
thought.addEventListener("input", () => {
    count.textContent = thought.value.length;
});

// Mood selection
moodButtons.forEach((button) => {
    button.addEventListener("click", () => {

        moodButtons.forEach((item) => {
            item.setAttribute("aria-pressed", "false");
        });

        button.setAttribute("aria-pressed", "true");
        selectedMood = button.dataset.mood;
    });
});

// Connect Page 2 with Python Backend
// Send the choice to the backend and open Page 3
continueButton.addEventListener("click", async () => {
    continueButton.disabled = true;

    // Basic result, used if the server is off
    let data = {
        label: selectedMood,
        songs: [],
        quote: "Take things one step at a time.",
        breathing: "Take a deep breath and relax.",
        trigger_suggestion: "Enjoy a warm drink."
    };

    try {
        const response = await fetch("http://127.0.0.1:8000/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                thought: thought.value.trim(),
                selected_mood: selectedMood
            })
        });
        if (!response.ok) throw new Error("Backend request failed");

        const result = await response.json();
        const emojiMood = { Excited: "Happy", Cozy: "Calm", Sleepy: "Tired", Sad: "Sad", Calm: "Calm" };

        data = {
            // Emoji name is shown unless the text gave a different mood
            label: result.mood === emojiMood[selectedMood] ? selectedMood : result.mood,
            songs: result.music.map((song) => [song.name, song.link]),
            quote: result.quote,
            breathing: result.breathing,
            trigger_suggestion: result.trigger_suggestion
        };
        note.textContent = data.quote;
    } catch (error) {
        console.error("Backend Error:", error);
        note.textContent = "Server is off, showing a basic result.";
    }

    localStorage.setItem("mood", selectedMood);
    localStorage.setItem("result", JSON.stringify(data));
    setTimeout(() => {
        window.location.href = "page3.html";
    }, 3000);
});