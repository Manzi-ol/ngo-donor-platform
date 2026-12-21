"""NGO Donor Desk - Programs, donations and funding progress"""
from flask import Response, flash, redirect, request, session, url_for
import kit
from kit import create_app as _create_app, execute, get_row, insert, money, one, page, query, rows, update_row

SPEC = {'title': 'NGO Donor Desk', 'subtitle': 'Programs, donations and funding progress', 'tables': {'donors': {'label': 'Donors', 'display': 'name', 'columns': {'name': {'label': 'Donor', 'type': 'text', 'required': True}, 'email': {'label': 'Email', 'type': 'email'}, 'phone': {'label': 'Phone', 'type': 'text'}}}, 'programs': {'label': 'Programs', 'display': 'name', 'columns': {'name': {'label': 'Program', 'type': 'text', 'required': True}, 'goal': {'label': 'Goal', 'type': 'money', 'required': True}, 'description': {'label': 'Description', 'type': 'textarea'}}}, 'donations': {'label': 'Donations', 'columns': {'donor_id': {'label': 'Donor', 'type': 'relation', 'relation': 'donors', 'display': 'name'}, 'program_id': {'label': 'Program', 'type': 'relation', 'relation': 'programs', 'display': 'name'}, 'amount': {'label': 'Amount', 'type': 'money', 'required': True}, 'date': {'label': 'Date', 'type': 'date'}}}}, 'stats': [{'label': 'Raised', 'sql': 'SELECT COALESCE(SUM(amount),0) FROM donations', 'money': True}, {'label': 'Donors', 'sql': 'SELECT COUNT(*) FROM donors'}, {'label': 'Programs', 'sql': 'SELECT COUNT(*) FROM programs'}], 'seed': {'donors': [{'name': 'Aline Uwase', 'email': 'aline@example.rw', 'phone': '0788000071'}, {'name': 'Eric Niyonzima', 'email': 'eric@example.rw', 'phone': '0788000072'}], 'programs': [{'name': 'School books', 'goal': 2000000, 'description': 'Books for 400 learners'}, {'name': 'Clean water', 'goal': 5000000, 'description': 'Two village water points'}], 'donations': [{'donor_id': 1, 'program_id': 1, 'amount': 750000, 'date': '2026-10-10'}, {'donor_id': 2, 'program_id': 2, 'amount': 1200000, 'date': '2026-11-01'}]}}

def create(db_path=None):
    app = _create_app(SPEC, db_path=db_path)
    def raised(program_id):
        return one("SELECT COALESCE(SUM(amount),0) AS n FROM donations WHERE program_id=?", (program_id,))["n"]


    @app.route("/programs/<int:pid>")
    def program(pid):
        p = get_row("programs", pid)
        if not p:
            return page("Not found", "<p>Program not found.</p>"), 404
        total = raised(pid)
        pct = min(100, round(total * 100 / p["goal"])) if p["goal"] else 0
        donors = rows("donors")
        options = "".join("<option value='%d'>%s</option>" % (d["id"], kit.esc(d["name"])) for d in donors)
        body = "<div class='card'><p>%s</p><p><strong>%s</strong> raised of %s (%d%%)</p>" % (
            kit.esc(p["description"] or ""), kit.money(total), kit.money(p["goal"]), pct)
        body += "<div style='height:10px;background:#21262d;border-radius:99px;overflow:hidden'><div style='height:10px;width:%d%%;background:#6ee7a0'></div></div></div>" % pct
        body += "<div class='card' style='margin-top:16px'><h2>Donate</h2><form method='post' action='/donate'>"             "<input type='hidden' name='program_id' value='%d'><select name='donor_id'>%s</select>"             "<input name='amount' type='number' min='1' step='0.01' style='margin-top:8px'>"             "<button class='btn' type='submit' style='margin-top:8px'>Donate</button></form></div>" % (pid, options)
        body += "<h2 style='margin-top:20px'>Donations</h2><table><thead><tr><th>Donor</th><th>Amount</th><th>Date</th></tr></thead><tbody>"
        for d in query("SELECT donations.*, donors.name FROM donations JOIN donors ON donors.id=donations.donor_id WHERE program_id=? ORDER BY date DESC", (pid,)):
            body += "<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (kit.esc(d["name"]), kit.money(d["amount"]), kit.esc(d["date"]))
        body += "</tbody></table>"
        return page(p["name"], body, "Program funding")


    @app.route("/donate", methods=["POST"])
    def donate():
        try:
            pid = int(request.form.get("program_id", "0"))
        except ValueError:
            pid = 0
        try:
            did = int(request.form.get("donor_id", "0"))
        except ValueError:
            did = 0
        try:
            amount = float(request.form.get("amount", "0"))
        except ValueError:
            amount = None
        if not get_row("programs", pid) or not get_row("donors", did):
            flash("Choose a program and a donor.", "error")
        elif amount is None or amount <= 0:
            flash("Donation must be positive.", "error")
        else:
            insert("donations", {"donor_id": did, "program_id": pid, "amount": amount, "date": kit.today_iso()})
            flash("Donation recorded.", "success")
        return redirect("/programs/%d" % pid if pid else "/t/programs/")


    @app.route("/programs")
    def programs_page():
        items = rows("programs")
        body = "<div class='grid'>"
        for p in items:
            total = raised(p["id"])
            pct = min(100, round(total * 100 / p["goal"])) if p["goal"] else 0
            body += ("<div class='card'><h2>%s</h2><p>%s of %s</p>"
                     "<div style='height:8px;background:#21262d;border-radius:99px;overflow:hidden'>"
                     "<div style='height:8px;width:%d%%;background:#6ee7a0'></div></div>"
                     "<p style='margin-top:10px'><a class='btn ghost' href='/programs/%d'>Open</a></p></div>") % (
                kit.esc(p["name"]), kit.money(total), kit.money(p["goal"]), pct, p["id"])
        body += "</div>"
        return page("Programs", body, "Every donation is linked to a program.")
    return app

app = create()

if __name__ == "__main__":
    app.run(debug=True)

