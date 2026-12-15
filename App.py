import os
from flask import Flask, request, render_template_string
from supabase import create_client

app = Flask(__name__)
url = os.environ.get("https://xlucdrsttzaxcgmnrctg.supabase.co", "")
key = os.environ.get("sb_publishable_w5MJ6Jl3NyCG3RPwHNO50w_l_V3422x", "")
sb = create_client(url, key) if url and key else None

HTML = """
<!doctype html>
<html lang="es">
<head><meta charset="utf-8"><title>Funciones Residente</title></head>
<body style="font-family:sans-serif;max-width:800px;margin:20px auto;padding:0 15px;">
  <h2>Funciones del Residente de Obra (Peru)</h2>
  <form method="get">
    <input name="q" value="{{q}}" placeholder="Buscar tema o palabra..." style="padding:6px;width:55%;">
    <select name="norma" style="padding:6px;">
      <option value="">Todas las normas</option>
      <option value="Ley 30225" {% if norma=='Ley 30225' %}selected{% endif %}>Ley 30225</option>
      <option value="Ley 32069" {% if norma=='Ley 32069' %}selected{% endif %}>Ley 32069</option>
    </select>
    <button type="submit" style="padding:6px 12px;">Buscar</button>
  </form><hr>
  {% for r in filas %}
    <div style="border:1px solid #ccc;padding:10px;margin-bottom:10px;border-radius:5px;">
      <strong>[{{r.norma}} - {{r.articulo}}] {{r.tema}}</strong>
      <p style="margin:5px 0 0;">{{r.detalle}}</p>
    </div>
  {% else %}
    <p>No se encontraron registros.</p>
  {% endfor %}
</body></html>
"""

@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    norma = request.args.get("norma", "").strip()
    if not sb:
        return "Faltan variables SUPABASE_URL o SUPABASE_KEY"
    query = sb.table("funciones_residente").select("*")
    if norma:
        query = query.eq("norma", norma)
    if q:
        query = query.ilike("detalle", f"%{q}%")
    filas = query.execute().data
    return render_template_string(HTML, filas=filas, q=q, norma=norma)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
