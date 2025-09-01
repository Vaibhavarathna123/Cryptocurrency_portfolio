from flask import Flask, render_template, request
import pandas as pd
import requests

app = Flask(__name__)
CSV_FILE = 'portfolio_data.csv'

def get_crypto_price(symbol):
    url = f'https://api.coingecko.com/api/v3/simple/price?ids={symbol}&vs_currencies=inr'
    response = requests.get(url)
    data = response.json()
    return data.get(symbol, {}).get('inr', 0)

@app.route('/')
def index():
    df = pd.read_csv(CSV_FILE)
    prices = []
    total_value = 0

    for _, row in df.iterrows():
        price = get_crypto_price(row['symbol'])
        value = row['amount'] * price
        prices.append({'name': row['name'], 'symbol': row['symbol'], 'amount': row['amount'], 'price': price, 'value': value})
        total_value += value

    return render_template('index.html', portfolio=prices, total_value=total_value)

@app.route('/calculate', methods=['POST'])
def calculate():
    name = request.form['name']
    symbol = request.form['symbol'].lower()
    amount = float(request.form['amount'])

    new_data = pd.DataFrame([[name, symbol, amount]], columns=['name', 'symbol', 'amount'])
    new_data.to_csv(CSV_FILE, mode='a', header=False, index=False)

    return index()

@app.route('/report')
def report():
    df = pd.read_csv(CSV_FILE)
    return render_template('report.html', data=df.to_dict(orient='records'))

if __name__ == '__main__':
    app.run(debug=True)
