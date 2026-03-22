from flask import Flask, request, Response
import requests
import time

app = Flask(__name__)
tunnel_active = False

@app.route('/', methods=['GET', 'POST', 'PUT', 'DELETE'])
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def tunnel(path=''):
    if not tunnel_active:
        return "VOKNOVA TUNNEL - Connect your client first!", 503
    
    # Forward to YOUR LOCAL VOKNOVA (port 5000)
    try:
        resp = requests.request(
            method=request.method,
            url=f"http://localhost:5000/{path}",
            headers={k: v for k, v in request.headers.items() if k.lower() != 'host'},
            data=request.get_data(),
            cookies=request.cookies,
            timeout=10
        )
        
        excluded = ['content-encoding', 'content-length', 'transfer-encoding']
        headers = [(k, v) for k, v in resp.headers.items() if k.lower() not in excluded]
        
        return Response(resp.content, resp.status_code, headers)
    except:
        return "VOKNOVA not responding", 502

@app.route('/ping')
def ping():
    global tunnel_active
    tunnel_active = True
    return "Tunnel connected!"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)