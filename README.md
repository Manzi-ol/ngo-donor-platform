# NGO Donor Desk

> Project #79 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

An NGO fundraising desk: donor directory, programs with funding goals, donations and a progress view per program.

## Features

- Donor directory
- Programs with funding goals
- Donations linked to a donor and program
- Funding progress bars per program
- Total raised and donor count

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Data is stored in `app.db` (SQLite) next to the code.

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| GET | `/t/donors/` | List Donors |
| GET/POST | `/t/donors/new` | Create Donor |
| GET/POST | `/t/donors/<id>/edit` | Edit Donor |
| POST | `/t/donors/<id>/delete` | Delete Donor |
| GET | `/t/programs/` | List Programs |
| GET/POST | `/t/programs/new` | Create Program |
| GET/POST | `/t/programs/<id>/edit` | Edit Program |
| POST | `/t/programs/<id>/delete` | Delete Program |
| GET | `/t/donations/` | List Donations |
| GET/POST | `/t/donations/new` | Create Donation |
| GET/POST | `/t/donations/<id>/edit` | Edit Donation |
| POST | `/t/donations/<id>/delete` | Delete Donation |
| GET | `/programs` | Program list |
| GET | `/programs/<id>` | Program detail |
| POST | `/donate` | Record donation |

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | App spec, custom routes and business rules |
| `kit.py` | Shared dashboard, CRUD screens, validation and UI |
| `test_app.py` | Tests |
| `requirements.txt` | Flask |

## How it works

A donation links a donor to a program. Progress is `SUM(donations) / goal`, calculated on read, so the dashboard and program page can never disagree.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/ngo-donor-platform)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t ngo-donor-platform .
docker run -p 8000:8000 -e PORT=8000 ngo-donor-platform
```
