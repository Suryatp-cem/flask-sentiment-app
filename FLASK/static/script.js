// Fill the textarea when an example chip is clicked
function fillExample(el) {
    document.getElementById("reviewInput").value = el.textContent;
}

// Main function — called when "Read the Verdict" button is clicked
async function predictSentiment() {
    const reviewInput = document.getElementById("reviewInput");
    const reviewText = reviewInput.value.trim();
    const warningBox = document.getElementById("warningBox");
    const resultArea = document.getElementById("resultArea");
    const btn = document.getElementById("predictBtn");

    // Hide previous results/warnings
    warningBox.style.display = "none";
    resultArea.style.display = "none";

    // Validate input
    if (reviewText === "") {
        warningBox.textContent = "Enter a review first — the verdict needs something to read.";
        warningBox.style.display = "block";
        return;
    }

    // Disable button while waiting for response
    btn.disabled = true;
    btn.textContent = "Reading...";

    try {
        // Send the review text to the Flask backend's /predict route
        const response = await fetch("/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ review: reviewText })
        });

        const data = await response.json();

        if (data.error) {
            warningBox.textContent = data.error;
            warningBox.style.display = "block";
            return;
        }

        // ── Display the verdict ──────────────────────────────
        const verdictWord = document.getElementById("verdictWord");
        verdictWord.textContent = data.sentiment;
        verdictWord.className = "verdict-word " + data.sentiment.toLowerCase();

        document.getElementById("verdictConfidence").textContent =
            data.confidence + "% confidence";

        // ── Display probability breakdown ────────────────────
        const probBreakdown = document.getElementById("probBreakdown");
        probBreakdown.innerHTML = "";

        ["Positive", "Neutral", "Negative"].forEach(label => {
            const pct = data.probabilities[label];
            const row = document.createElement("div");
            row.className = "prob-row";
            row.innerHTML = `
                <div class="prob-name">${label}</div>
                <div class="prob-track">
                    <div class="prob-fill ${label.toLowerCase()}" style="width:${pct}%;"></div>
                </div>
                <div class="prob-pct">${pct}%</div>
            `;
            probBreakdown.appendChild(row);
        });

        // ── Show "how it read this" details ──────────────────
        document.getElementById("originalTextShown").textContent = reviewText;
        document.getElementById("cleanedTextShown").textContent = data.cleaned_text;

        resultArea.style.display = "block";

    } catch (error) {
        warningBox.textContent = "Something went wrong. Please try again.";
        warningBox.style.display = "block";
        console.error(error);
    } finally {
        btn.disabled = false;
        btn.textContent = "Read the Verdict";
    }
}
