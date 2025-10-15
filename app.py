from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "cambia_esto_por_una_clave_segura_y_larga"

BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, "kardex.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Crea la tabla si no existe."""
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS persona (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT,
            fecha_nac TEXT
        );
    """)
    conn.commit()
    conn.close()

def get_persona_or_none(persona_id):
    conn = get_db_connection()
    persona = conn.execute("SELECT * FROM persona WHERE id = ?", (persona_id,)).fetchone()
    conn.close()
    return persona

@app.route("/")
def index():
    conn = get_db_connection()
    personas = conn.execute("SELECT * FROM persona ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", personas=personas)

@app.route("/create", methods=("GET", "POST"))
def create():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        telefono = request.form.get("telefono", "").strip()
        fecha_nac = request.form.get("fecha_nac", "").strip()  

        if not nombre:
            flash("El nombre es obligatorio.", "danger")
            return redirect(url_for("create"))

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO persona (nombre, telefono, fecha_nac) VALUES (?,?,?)",
            (nombre, telefono, fecha_nac)
        )
        conn.commit()
        conn.close()
        flash("Persona creada correctamente.", "success")
        return redirect(url_for("index"))

    return render_template("create.html")

@app.route("/edit/<int:persona_id>", methods=("GET", "POST"))
def edit(persona_id):
    persona = get_persona_or_none(persona_id)
    if persona is None:
        flash("Registro no encontrado.", "warning")
        return redirect(url_for("index"))

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        telefono = request.form.get("telefono", "").strip()
        fecha_nac = request.form.get("fecha_nac", "").strip()

        if not nombre:
            flash("El nombre es obligatorio.", "danger")
            return redirect(url_for("edit", persona_id=persona_id))

        conn = get_db_connection()
        conn.execute(
            "UPDATE persona SET nombre = ?, telefono = ?, fecha_nac = ? WHERE id = ?",
            (nombre, telefono, fecha_nac, persona_id)
        )
        conn.commit()
        conn.close()
        flash("Persona actualizada correctamente.", "success")
        return redirect(url_for("index"))

    return render_template("edit.html", persona=dict(persona))

@app.route("/delete/<int:persona_id>", methods=("POST",))
def delete(persona_id):
    persona = get_persona_or_none(persona_id)
    if persona is None:
        flash("Registro no encontrado.", "warning")
        return redirect(url_for("index"))

    conn = get_db_connection()
    conn.execute("DELETE FROM persona WHERE id = ?", (persona_id,))
    conn.commit()
    conn.close()
    flash("Persona eliminada.", "info")
    return redirect(url_for("index"))

if __name__ == "__main__":
    
    init_db()
    app.run(debug=True, port=5001)