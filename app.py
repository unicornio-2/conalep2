from flask import Flask, request, jsonify, render_template_string
import sqlite3, os

app = Flask(__name__)
DB = "conalep.db"

def conectar():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def crear_bd():
    con = conectar()
    con.execute("""CREATE TABLE IF NOT EXISTS servicios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        area TEXT NOT NULL,
        horario TEXT NOT NULL)""")
    if con.execute("SELECT COUNT(*) FROM servicios").fetchone()[0] == 0:
        con.executemany("INSERT INTO servicios (nombre, area, horario) VALUES (?,?,?)", [
            ("Constancia de estudios", "Escolares", "Lun-Vie 9:00-14:00"),
            ("Credencial escolar", "Escolares", "Lun-Vie 9:00-14:00"),
            ("Préstamo de libros", "Biblioteca", "Lun-Vie 8:00-15:00"),
            ("Orientación vocacional", "Psicopedagogía", "Lun-Vie 9:00-13:00"),
            ("Uso de laboratorios", "Académica", "Según horario de grupo"),
        ])
    con.commit(); con.close()

PAGINA = """
<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CONALEP Plantel 2</title>
<style>
body{font-family:Arial;margin:0;background:#f4f6f5}
header{background:#007a33;color:#fff;padding:24px;text-align:center}
main{max-width:800px;margin:auto;padding:20px}
.card{background:#fff;border-radius:10px;padding:16px;margin:12px 0;box-shadow:0 2px 6px #0002}
input,button{padding:10px;margin:4px;border-radius:6px;border:1px solid #ccc}
button{background:#007a33;color:#fff;border:0;cursor:pointer}
</style></head><body>
<header><h1>CONALEP Plantel 2</h1><p>Portal de Servicios Escolares en la Nube</p></header>
<main>
<h2>Servicios disponibles</h2><div id="lista"></div>
<h2>Registrar nuevo servicio</h2>
<input id="nombre" placeholder="Nombre"><input id="area" placeholder="Área">
<input id="horario" placeholder="Horario">
<button onclick="agregar()">Registrar</button>
</main>
<script>
async function cargar(){
  const r = await fetch('/api/servicios'); const datos = await r.json();
  document.getElementById('lista').innerHTML = datos.map(s =>
    `<div class="card"><b>${s.nombre}</b><br>Área: ${s.area}<br>Horario: ${s.horario}</div>`).join('');
}
async function agregar(){
  const body = {nombre:nombre.value, area:area.value, horario:horario.value};
  const r = await fetch('/api/servicios',{method:'POST',
    headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
  alert(r.status === 201 ? 'Servicio registrado' : 'Faltan campos');
  cargar();
}
cargar();
</script></body></html>
"""

@app.route("/")
def inicio():
    return render_template_string(PAGINA)

@app.route("/api/servicios", methods=["GET"])
def listar():
    con = conectar()
    filas = con.execute("SELECT * FROM servicios").fetchall()
    con.close()
    return jsonify([dict(f) for f in filas]), 200

@app.route("/api/servicios", methods=["POST"])
def registrar():
    datos = request.get_json(silent=True) or {}
    if not all(datos.get(c) for c in ("nombre", "area", "horario")):
        return jsonify({"error": "Faltan campos obligatorios"}), 400
    con = conectar()
    cur = con.execute("INSERT INTO servicios (nombre, area, horario) VALUES (?,?,?)",
                      (datos["nombre"], datos["area"], datos["horario"]))
    con.commit(); con.close()
    return jsonify({"mensaje": "Servicio registrado", "id": cur.lastrowid}), 201

crear_bd()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))