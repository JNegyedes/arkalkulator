"""Flask alkalmazás: REST API + egyszerű webes felület az árkalkulátorhoz."""
import os

from flask import Flask, jsonify, render_template_string, request

from .calculator import ValidationError, calculate_quote

INDEX_HTML = """<!doctype html>
<html lang="hu"><head><meta charset="utf-8"><title>Árkalkulátor</title>
<style>body{font-family:sans-serif;max-width:560px;margin:2rem auto;padding:0 1rem}
input,button{padding:.4rem;margin:.2rem 0}pre{background:#f4f4f4;padding:1rem}</style></head>
<body><h1>Árajánlat-kalkulátor</h1>
<p>Verzió: <code>{{ version }}</code></p>
<label>Egységár (Ft) <input id="price" type="number" value="25000"></label><br>
<label>Mennyiség <input id="qty" type="number" value="5"></label><br>
<label>Kedvezménykód <input id="code" placeholder="pl. WELCOME10"></label><br>
<button onclick="calc()">Számol</button>
<pre id="out">Az eredmény itt jelenik meg.</pre>
<script>
async function calc(){
  const body={items:[{unit_price:+price.value,quantity:+qty.value}],discount_code:code.value||null};
  const r=await fetch('/api/quote',{method:'POST',
    headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  out.textContent=JSON.stringify(await r.json(),null,2);
}
</script></body></html>"""


def create_app() -> Flask:
    app = Flask(__name__)
    version = os.environ.get("APP_VERSION", "dev")

    @app.get("/")
    def index():
        return render_template_string(INDEX_HTML, version=version)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/api/version")
    def get_version():
        return jsonify(version=version)

    @app.post("/api/quote")
    def quote():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Érvénytelen JSON kérés."), 400
        try:
            result = calculate_quote(data.get("items"), data.get("discount_code"))
        except ValidationError as exc:
            return jsonify(error=str(exc)), 400
        return jsonify(result)

    return app


app = create_app()
