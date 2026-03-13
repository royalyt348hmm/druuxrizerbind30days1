from flask import Flask, request, Response
import requests

app = Flask(__name__)

# লক্ষ্য URL (যেখানে রিকোয়েস্ট ফরোয়ার্ড হবে)
TARGET_URL = "https://100067.connect.garena.com/game/account_security/bind:send_otp"

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS'])
def proxy(path):
    """
    যেকোনো পাথ ও মেথড হ্যান্ডেল করে এবং রিকোয়েস্টটি TARGET_URL-এ ফরোয়ার্ড করে।
    """
    # ক্লায়েন্টের রিকোয়েস্ট থেকে হেডার ও ডেটা নিয়ে প্রস্তুত করা
    headers = {key: value for key, value in request.headers if key.lower() not in ['host', 'content-length']}
    
    # TARGET_URL-এ রিকোয়েস্ট পাঠানো
    try:
        resp = requests.request(
            method=request.method,
            url=TARGET_URL,
            headers=headers,
            data=request.get_data(),
            cookies=request.cookies,
            allow_redirects=True,      # রিডাইরেক্ট ফলো করবে
            timeout=30
        )
    except Exception as e:
        # কোনো ত্রুটি ঘটলে 500 এরর দেখানো
        return Response(f"Proxy error: {str(e)}", status=500)

    # রেসপন্স থেকে কিছু হেডার বাদ দেওয়া (যেমন এনকোডিং, কন্টেন্ট-লেন্থ) – Flask নিজেই হ্যান্ডেল করবে
    excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
    response_headers = [(name, value) for name, value in resp.raw.headers.items() if name.lower() not in excluded_headers]

    # Flask-এর Response অবজেক্ট তৈরি করে ফেরত দেওয়া
    return Response(resp.content, status=resp.status_code, headers=response_headers)