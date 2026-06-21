from flask import Flask, render_template, request, jsonify
import pickle
import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# ── Download NLTK data (only needed once) ─────────────────────
nltk.download("stopwords", quiet=True)
nltk.download("wordnet", quiet=True)
nltk.download("omw-1.4", quiet=True)

# ── Create Flask app ────────────────────────────────────────────
app = Flask(__name__)

# ── Load model and vectorizer once when the server starts ──────
with open("model.pkl", "rb") as f:
    model = pickle.load(f)

with open("vectorizer.pkl", "rb") as f:
    vectorizer = pickle.load(f)

# ── Text cleaning function (same as Stage 1) ────────────────────
STOPWORDS = set(stopwords.words("english"))
KEEP_WORDS = {"no", "not", "nor", "never", "neither",
              "without", "hardly", "barely"}
STOPWORDS -= KEEP_WORDS
LEMMATIZER = WordNetLemmatizer()

def clean_text(text):
    text = text.lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"<.*?>", "", text)
    contractions = {
        "won't": "will not", "can't": "cannot", "n't": " not",
        "'re": " are", "'s": " is", "'d": " would",
        "'ll": " will", "'ve": " have", "'m": " am"
    }
    for pat, rep in contractions.items():
        text = text.replace(pat, rep)
    text = re.sub(r"[%s]" % re.escape(string.punctuation), " ", text)
    text = re.sub(r"\d+", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    tokens = [LEMMATIZER.lemmatize(t) for t in text.split()
              if t not in STOPWORDS and len(t) > 1]
    return " ".join(tokens)


# ── Route 1: Show the homepage ──────────────────────────────────
@app.route("/")
def home():
    # render_template() loads templates/index.html and sends it to the browser
    return render_template("index.html")


# ── Route 2: Handle the prediction request ──────────────────────
@app.route("/predict", methods=["POST"])
def predict():
    # Get the review text sent from the webpage (as JSON)
    data = request.get_json()
    review_text = data.get("review", "")

    if not review_text.strip():
        return jsonify({"error": "Please enter a review"}), 400

    # Clean the text using the same pipeline as training
    cleaned = clean_text(review_text)

    # Convert to TF-IDF numbers
    vectorized = vectorizer.transform([cleaned])

    # Predict sentiment
    prediction = model.predict(vectorized)[0]

    # Get confidence scores for all classes
    probabilities = model.predict_proba(vectorized)[0]
    prob_dict = dict(zip(model.classes_, probabilities))
    confidence = max(probabilities) * 100

    # Send back the result as JSON — the webpage JavaScript will read this
    return jsonify({
        "sentiment": prediction,
        "confidence": round(confidence, 1),
        "probabilities": {
            "Positive": round(prob_dict.get("Positive", 0) * 100, 1),
            "Neutral":  round(prob_dict.get("Neutral", 0) * 100, 1),
            "Negative": round(prob_dict.get("Negative", 0) * 100, 1)
        },
        "cleaned_text": cleaned
    })


# ── Run the app ──────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True)
