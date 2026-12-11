"""Deadline-planner: een eigen app voor het DevOps-project.

Draait achter Traefik en Authelia. Authelia stuurt de header Remote-User mee,
zodat de app weet wie er ingelogd is. Elke gebruiker ziet alleen zijn eigen deadlines.
"""
import os
import sqlite3
from datetime import date

from flask import Flask, g, redirect, render_template, request, url_for
from werkzeug.middleware.proxy_fix import ProxyFix

from logic import status, tekst_dagen


def create_app(db_pad: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config["DB_PAD"] = db_pad or os.environ.get("DEADLINES_DB", "/data/deadlines.db")

    # Traefik zet X-Forwarded-Prefix (/deadlines) en X-Forwarded-Proto (https).
    # ProxyFix zorgt dat Flask daarmee de juiste links maakt.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

    def db() -> sqlite3.Connection:
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PAD"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def sluit_db(_exc):
        verbinding = g.pop("db", None)
        if verbinding is not None:
            verbinding.close()

    with app.app_context():
        db().execute(
            """CREATE TABLE IF NOT EXISTS deadlines (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   gebruiker TEXT NOT NULL,
                   vak TEXT NOT NULL,
                   titel TEXT NOT NULL,
                   datum TEXT NOT NULL,
                   klaar INTEGER NOT NULL DEFAULT 0
               )"""
        )
        db().commit()

    def gebruiker() -> str:
        # Komt van Authelia. Lokaal zonder Authelia heet de gebruiker "lokaal".
        return request.headers.get("Remote-User", "lokaal")

    @app.get("/")
    def overzicht():
        vandaag = date.today()
        rijen = db().execute(
            "SELECT * FROM deadlines WHERE gebruiker = ? ORDER BY klaar, datum",
            (gebruiker(),),
        ).fetchall()
        items = []
        for rij in rijen:
            datum = date.fromisoformat(rij["datum"])
            items.append(
                {
                    "id": rij["id"],
                    "vak": rij["vak"],
                    "titel": rij["titel"],
                    "datum": datum.strftime("%d/%m/%Y"),
                    "klaar": bool(rij["klaar"]),
                    "status": status(datum, vandaag, bool(rij["klaar"])),
                    "tekst": tekst_dagen(datum, vandaag),
                }
            )
        return render_template("index.html", items=items, gebruiker=gebruiker())

    @app.post("/toevoegen")
    def toevoegen():
        vak = request.form.get("vak", "").strip()
        titel = request.form.get("titel", "").strip()
        datum = request.form.get("datum", "").strip()
        try:
            date.fromisoformat(datum)
        except ValueError:
            return "Ongeldige datum", 400
        if not vak or not titel:
            return "Vak en titel zijn verplicht", 400
        db().execute(
            "INSERT INTO deadlines (gebruiker, vak, titel, datum) VALUES (?, ?, ?, ?)",
            (gebruiker(), vak[:50], titel[:200], datum),
        )
        db().commit()
        return redirect(url_for("overzicht"))

    @app.post("/<int:item_id>/klaar")
    def wissel_klaar(item_id: int):
        db().execute(
            "UPDATE deadlines SET klaar = 1 - klaar WHERE id = ? AND gebruiker = ?",
            (item_id, gebruiker()),
        )
        db().commit()
        return redirect(url_for("overzicht"))

    @app.post("/<int:item_id>/verwijderen")
    def verwijderen(item_id: int):
        db().execute(
            "DELETE FROM deadlines WHERE id = ? AND gebruiker = ?",
            (item_id, gebruiker()),
        )
        db().commit()
        return redirect(url_for("overzicht"))

    @app.get("/health")
    def health():
        db().execute("SELECT 1")
        return {"status": "ok"}

    return app
