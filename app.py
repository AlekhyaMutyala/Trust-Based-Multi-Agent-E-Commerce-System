from flask import Flask, render_template_string, request
import random

app = Flask(__name__)

class SellerAgent:
    def __init__(self, name, base_price, min_price, reputation):
        self.name = name
        self.base_price = base_price
        self.min_price = min_price
        self.reputation = reputation
        self.successful_transactions = random.randint(10, 40)
        self.total_transactions = random.randint(40, 80)

    def calculate_trust(self):
        success_ratio = self.successful_transactions / self.total_transactions
        trust = (0.6 * self.reputation) + (0.4 * success_ratio)
        return round(trust, 2)

    def negotiate(self, offer):
        if offer >= self.min_price:
            return "ACCEPT"
        return "REJECT"

class BuyerAgent:
    def __init__(self, budget, trust_threshold):
        self.budget = budget
        self.trust_threshold = trust_threshold

    def negotiate_with_seller(self, seller):
        log = []
        trust = seller.calculate_trust()

        if trust < self.trust_threshold:
            return {
                "seller": seller.name,
                "trust": trust,
                "status": "Rejected (Low Trust)",
                "log": ["Trust below threshold → Seller Rejected"]
            }

        offer = seller.base_price * 0.6

        while offer <= self.budget:
            response = seller.negotiate(offer)
            log.append(f"Offer: {round(offer,2)} → {response}")

            if response == "ACCEPT":
                return {
                    "seller": seller.name,
                    "trust": trust,
                    "status": f"Deal Successful at {round(offer,2)}",
                    "log": log
                }

            offer += 5

        return {
            "seller": seller.name,
            "trust": trust,
            "status": "Failed (Budget Exceeded)",
            "log": log
        }

def run_simulation(budget, trust_threshold):
    sellers = [
        SellerAgent("Seller A", 100, 80, 0.9),
        SellerAgent("Seller B", 120, 95, 0.6),
        SellerAgent("Seller C", 90, 75, 0.8),
    ]

    buyer = BuyerAgent(budget, trust_threshold)

    results = []
    for seller in sellers:
        results.append(buyer.negotiate_with_seller(seller))

    return results

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Trust-Based Multi-Agent E-Commerce</title>
<style>
body {
    font-family: Arial;
    background: linear-gradient(135deg, #141e30, #243b55);
    color: white;
    text-align: center;
}

.container {
    width: 80%%;
    margin: auto;
}

.card {
    background: #1f2a40;
    padding: 20px;
    margin: 20px;
    border-radius: 12px;
    box-shadow: 0px 0px 15px rgba(0,0,0,0.5);
}

.progress {
    width: 100%%;
    background: #444;
    border-radius: 10px;
}

.progress-bar {
    height: 20px;
    border-radius: 10px;
    background: #00ff99;
}

.success { color: #00ff99; }
.fail { color: #ff4d4d; }
.reject { color: orange; }

button {
    padding: 10px 20px;
    border: none;
    border-radius: 8px;
    background: #00ff99;
    cursor: pointer;
    font-weight: bold;
}
</style>
</head>
<body>

<div class="container">
<h1>🤖 Trust-Based Multi-Agent Simulation</h1>

<form method="post">
    Budget: <input type="number" name="budget" required>
    Trust Threshold (0-1): <input type="number" step="0.1" name="trust" required>
    <button type="submit">Run Simulation</button>
</form>

{% if results %}
<h2>Simulation Results</h2>

{% for r in results %}
<div class="card">
    <h3>{{ r.seller }}</h3>
    <p>Trust Score: {{ r.trust }}</p>

    <div class="progress">
        <div class="progress-bar" style="width: {{ r.trust*100 }}%%;"></div>
    </div>

    {% if "Successful" in r.status %}
        <p class="success">{{ r.status }}</p>
    {% elif "Rejected" in r.status %}
        <p class="reject">{{ r.status }}</p>
    {% else %}
        <p class="fail">{{ r.status }}</p>
    {% endif %}

    <h4>Negotiation Log:</h4>
    <ul>
        {% for line in r.log %}
        <li>{{ line }}</li>
        {% endfor %}
    </ul>
</div>
{% endfor %}

{% endif %}
</div>

</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    results = None
    if request.method == "POST":
        budget = float(request.form["budget"])
        trust_threshold = float(request.form["trust"])
        results = run_simulation(budget, trust_threshold)
    return render_template_string(HTML, results=results)

if __name__ == "__main__":
    app.run(debug=True)
