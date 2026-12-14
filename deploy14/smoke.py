import urllib.request,json
with urllib.request.urlopen('http://127.0.0.1:8080/healthz/',timeout=10) as r:
    assert json.load(r)=={'status':'ok'}
with urllib.request.urlopen('http://127.0.0.1:8080/accounts/login/',timeout=10) as r:
    assert r.status==200
print('Health and login smoke checks passed')
