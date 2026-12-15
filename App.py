import os
from flask import Flask, request, redirect, url_for, render_template_string
from supabase import create_client

app = Flask(__name__)
url = os.environ.get("SUPABASE_URL", "")
key = os.environ.get("SUPABASE_KEY", "")
sb = create_client(url, key) if url and key else None

HTML = """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Funciones Residente</title>
  <style>
    body { font-family: sans-serif; max-width: 850px; margin: 20px auto; padding: 0 15px; color: #222; }
    input, select, textarea { padding: 7px; border: 1px solid #bbb; border-radius: 4px; font-family: inherit; }
    button { padding: 7px 12px; cursor: pointer; border-radius: 4px; border: 1px solid #888; background: #f4f4f4; }
    button.primary { background: #1a73e8; color: white; border-color: #1a73e8; }
    button.danger { background: #d93025; color: white; border-color: #d93025; padding: 4px 8px; font-size: 12px; }
    .card { border: 1px solid #ccc; padding: 12px; margin-bottom: 10px; border-radius: 6px; }
    .box { background: #f9f9f9; border: 1px solid #ddd; padding: 15px; border-radius: 6px; margin-bottom: 20px; }
    .row { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 8px; }
  </style>
</head>
<body>
  <h2>Funciones del Residente de Obra (Peru)</h2>

  <!-- Formulario para Agregar o Editar -->
  <div class="box">
    <strong>{{ 'Editar registro #' ~ edit_item.id if edit_item else 'Agregar nuevo articulo / observacion' }}</strong>
    <form method="post" action="{{ url_for('guardar') }}" style="margin-top:10px;">
      {% if edit_item %}<input type="hidden" name="id" value="{{ edit_item.id }}">{% endif %}
      <div class="row">
        <select name="norma" required>
          <option value="Ley 30225" {% if edit_item and edit_item.norma=='Ley 30225' %}selected{% endif %}>Ley 30225</option>
          <option value="Ley 32069" {% if edit_item and edit_item.norma=='Ley 32069' %}selected{% endif %}>Ley 32069</option>
          <option value="Observacion Obra" {% if edit_item and edit_item.norma=='Observacion Obra' %}selected{% endif %}>Observacion Obra</option>
        </select>
        <input name="articulo" value="{{ edit_item.articulo if edit_item else '' }}" placeholder="Articulo (ej. Art. 177 RLCE)" required style="flex:1;">
        <input name="tema" value="{{ edit_item.tema if edit_item else '' }}" placeholder="Tema (ej. Revision de expediente)" required style="flex:2;">
      </div>
      <div class="row">
        <textarea name="detalle" rows="2" placeholder="Detalle o incumplimiento detectado..." required style="width:100%;">{{ edit_item.detalle if edit_item else '' }}</textarea>
      </div>
      <button type="submit" class="primary">{{ 'Actualizar' if edit_item else 'Guardar registro' }}</button>
      {% if edit_item %}<a href="{{ url_for('index') }}" style="margin-left:10px;font-size:14px;">Cancelar</a>{% endif %}
    </form>
  </div>

  <!-- Buscador -->
  <form method="get" class="row">
    <input name="q" value="{{q}}" placeholder="Buscar por tema, articulo o palabra..." style="flex:1;">
    <select name="norma">
      <option value="">Todas las normas</option>
      <option value="Ley 30225" {% if norma=='Ley 30225' %}selected{% endif %}>Ley 30225</option>
      <option value="Ley 32069" {% if norma=='Ley 32069' %}selected{% endif %}>Ley 32069</option>
      <option value="Observacion Obra" {% if norma=='Observacion Obra' %}selected{% endif %}>Observacion Obra</option>
    </select>
    <button type="submit">Buscar</button>
  </form>
  <hr>

  <!-- Lista de resultados -->
  {% for r in filas %}
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;">
        <strong>[{{r.norma}} - {{r.articulo}}] {{r.tema}}</strong>
        <div>
          <a href="{{ url_for('index', edit=r.id) }}" style="font-size:13px;margin-right:8px;">Editar</a>
          <form method="post" action="{{ url_for('eliminar', item_id=r.id) }}" style="display:inline;" onsubmit="return confirm('Eliminar este registro?');">
            <button type="submit" class="danger">Eliminar</button>
          </form>
        </div>
      </div>
      <p style="margin:6px 0 0;">{{r.detalle}}</p>
    </div>
  {% else %}
    <p>No se encontraron registros.</p>
  {% endfor %}
</body>
</html>
"""

@app.route("/")
def index():
    if not sb:
        return "Faltan variables SUPABASE_URL o SUPABASE_KEY"
    q = request.args.get("q", "").strip()
    norma = request.args.get("norma", "").strip()
    edit_id = request.args.get("edit", "").strip()

    edit_item = None
    if edit_id:
        res_edit = sb.table("funciones_residente").select("*").eq("id", edit_id).execute().data
        if res_edit:
            edit_item = res_edit[0]

    query = sb.table("funciones_residente").select("*").order("id", desc=True)
    if norma:
        query = query.eq("norma", norma)
    if q:
        query = query.or_(f"tema.ilike.%{q}%,detalle.ilike.%{q}%,articulo.ilike.%{q}%")
    filas = query.execute().data
    return render_template_string(HTML, filas=filas, q=q, norma=norma, edit_item=edit_item)

@app.route("/guardar", methods=["POST"])
def guardar():
    datos = {
        "norma": request.form.get("norma", "").strip(),
        "articulo": request.form.get("articulo", "").strip(),
        "tema": request.form.get("tema", "").strip(),
        "detalle": request.form.get("detalle", "").strip(),
    }
    item_id = request.form.get("id", "").strip()
    if item_id:
        sb.table("funciones_residente").update(datos).eq("id", item_id).execute()
    else:
        sb.table("funciones_residente").insert(datos).execute()
    return redirect(url_for("index"))

@app.route("/eliminar/<int:item_id>", methods=["POST"])
def eliminar(item_id):
    sb.table("funciones_residente").delete().eq("id", item_id).execute()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
