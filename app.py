from flask import Flask, redirect, request, render_template
import requests, json, os

app = Flask(__name__)
CONFIG = {
    "app_id": "TERA_FB_APP_ID",
    "app_secret": "TERA_FB_APP_SECRET",
    "redirect_uri": "http://localhost:5000/callback",
    "page_access_token": "TERA_PAGE_ACCESS_TOKEN"
}
LOG_FILE = 'users.json'

def log_user(user):
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'w') as f: json.dump([], f)
    data = json.load(open(LOG_FILE))
    if user['id'] not in [u['id'] for u in data]:
        data.append(user)
        with open(LOG_FILE, 'w') as f: json.dump(data, f, indent=2)

def send_welcome(psid, name):
    url = f"https://graph.facebook.com/v18.0/me/messages?access_token={CONFIG['page_access_token']}"
    payload = {
        "recipient": {"id": psid},
        "message": {"text": f"नमस्ते {name}, हमारे ऐप में आपका स्वागत है!"}
    }
    headers = {"Content-Type": "application/json"}
    requests.post(url, headers=headers, json=payload)

@app.route('/')
def login():
    fb_url = (
        f"https://www.facebook.com/v18.0/dialog/oauth?"
        f"client_id={CONFIG['app_id']}&redirect_uri={CONFIG['redirect_uri']}&scope=public_profile"
    )
    return f'''
    <html><head><link rel="stylesheet" href="/themes/rainbow.css"></head><body>
    <img src="/static/banner.png" width="100%">
    <h1>🎉 Facebook से लॉगिन करें</h1>
    <a href="{fb_url}"><button>Login with Facebook</button></a>
    </body></html>
    '''

@app.route('/callback')
def callback():
    code = request.args.get('code')
    token_url = (
        f"https://graph.facebook.com/v18.0/oauth/access_token?"
        f"client_id={CONFIG['app_id']}&redirect_uri={CONFIG['redirect_uri']}&client_secret={CONFIG['app_secret']}&code={code}"
    )
    token = requests.get(token_url).json()['access_token']
    user = requests.get(f"https://graph.facebook.com/me?fields=id,name,picture&access_token={token}").json()
    log_user(user)
    send_welcome(user['id'], user['name'])
    return redirect('/dashboard')

@app.route('/dashboard')
def dashboard():
    users = json.load(open(LOG_FILE))
    rows = ''.join([
        f"<tr><td>{u['name']}</td><td><img src='{u['picture']['data']['url']}' width='50'></td></tr>"
        for u in users
    ])
    return f'''
    <html><head><link rel="stylesheet" href="/themes/rainbow.css"></head><body>
    <h1>🌈 लॉगिन किए हुए यूज़र्स</h1>
    <table border="1"><tr><th>नाम</th><th>प्रोफाइल फोटो</th></tr>{rows}</table>
    </body></html>
    '''
