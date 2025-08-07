from flask import Flask, render_template, request, jsonify
import pandas as pd

app = Flask(__name__)

SCOPES = ["Scope 1", "Scope 2", "Scope 3"]

COUNTRIES = [
    "Afghanistan", "Albania", "Algeria", "Andorra", "Angola", "Antigua and Barbuda", "Argentina",
    "Armenia", "Australia", "Austria", "Azerbaijan", "Bahamas", "Bahrain", "Bangladesh", "Barbados",
    "Belarus", "Belgium", "Belize", "Benin", "Bhutan", "Bolivia", "Bosnia and Herzegovina", "Botswana",
    "Brazil", "Brunei", "Bulgaria", "Burkina Faso", "Burundi", "Cabo Verde", "Cambodia", "Cameroon",
    "Canada", "Central African Republic", "Chad", "Chile", "China", "Colombia", "Comoros", "Congo",
    "Costa Rica", "Croatia", "Cuba", "Cyprus", "Czechia", "Democratic Republic of the Congo", "Denmark",
    "Djibouti", "Dominica", "Dominican Republic", "Ecuador", "Egypt", "El Salvador", "Equatorial Guinea",
    "Eritrea", "Estonia", "Eswatini", "Ethiopia", "Fiji", "Finland", "France", "Gabon", "Gambia",
    "Georgia", "Germany", "Ghana", "Greece", "Grenada", "Guatemala", "Guinea", "Guinea-Bissau",
    "Guyana", "Haiti", "Honduras", "Hungary", "Iceland", "India", "Indonesia", "Iran", "Iraq",
    "Ireland", "Israel", "Italy", "Jamaica", "Japan", "Jordan", "Kazakhstan", "Kenya", "Kiribati",
    "Kuwait", "Kyrgyzstan", "Laos", "Latvia", "Lebanon", "Lesotho", "Liberia", "Libya", "Liechtenstein",
    "Lithuania", "Luxembourg", "Madagascar", "Malawi", "Malaysia", "Maldives", "Mali", "Malta",
    "Marshall Islands", "Mauritania", "Mauritius", "Mexico", "Micronesia", "Moldova", "Monaco",
    "Mongolia", "Montenegro", "Morocco", "Mozambique", "Myanmar", "Namibia", "Nauru", "Nepal",
    "Netherlands", "New Zealand", "Nicaragua", "Niger", "Nigeria", "North Korea", "North Macedonia",
    "Norway", "Oman", "Pakistan", "Palau", "Palestine", "Panama", "Papua New Guinea", "Paraguay",
    "Peru", "Philippines", "Poland", "Portugal", "Qatar", "Romania", "Russia", "Rwanda",
    "Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", "Samoa", "San Marino",
    "Sao Tome and Principe", "Saudi Arabia", "Senegal", "Serbia", "Seychelles", "Sierra Leone",
    "Singapore", "Slovakia", "Slovenia", "Solomon Islands", "Somalia", "South Africa", "South Korea",
    "South Sudan", "Spain", "Sri Lanka", "Sudan", "Suriname", "Sweden", "Switzerland", "Syria",
    "Taiwan", "Tajikistan", "Tanzania", "Thailand", "Timor-Leste", "Togo", "Tonga", "Trinidad and Tobago",
    "Tunisia", "Turkey", "Turkmenistan", "Tuvalu", "Uganda", "Ukraine", "United Arab Emirates",
    "United Kingdom", "United States", "Uruguay", "Uzbekistan", "Vanuatu", "Vatican City", "Venezuela",
    "Vietnam", "Yemen", "Zambia", "Zimbabwe"
]

def load_emission_factors():
    df = pd.read_excel('emission_factors.xlsx')
    # Ensure columns: Title, Unit, Factor
    required = {"Title", "Unit", "Factor"}
    if not required.issubset(df.columns):
        raise Exception("Excel must have columns: Title, Unit, Factor")
    # Remove extra spaces if any
    df['Title'] = df['Title'].astype(str).str.strip()
    df['Unit'] = df['Unit'].astype(str).str.strip()
    return df.to_dict('records')

@app.route('/')
def index():
    EMISSION_FACTORS = load_emission_factors()
    activities = sorted({f["Title"]: f for f in EMISSION_FACTORS}.values(), key=lambda x: x["Title"])
    return render_template('index.html', activities=activities, scopes=SCOPES, factors=EMISSION_FACTORS, countries=COUNTRIES)

@app.route('/calculate', methods=['POST'])
def calculate():
    EMISSION_FACTORS = load_emission_factors()
    rows = request.json['rows']
    results = {scope: 0.0 for scope in SCOPES}
    total = 0.0

    for row in rows:
        scope = row['scope']
        title = row['activity']
        qty = float(row['quantity']) if row['quantity'] else 0
        unit = row['unit']
        match = next((f for f in EMISSION_FACTORS if f['Title'] == title and f['Unit'] == unit), None)
        if match:
            try:
                factor = float(match['Factor'])
            except:
                factor = 0
            emission = qty * factor
            results[scope] += emission
            total += emission
    return jsonify({
        'total': round(total, 2),
        'Scope 1': round(results['Scope 1'], 2),
        'Scope 2': round(results['Scope 2'], 2),
        'Scope 3': round(results['Scope 3'], 2),
    })

if __name__ == '__main__':
    app.run(debug=True)
