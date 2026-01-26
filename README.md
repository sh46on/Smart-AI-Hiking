![Django](https://img.shields.io/badge/Django-5.x-darkgreen)
![Backend](https://img.shields.io/badge/Backend-Django-darkgreen)

# Smart Ai Hiking App

Smart Hiking is a full-stack Django + ASGI application designed to assist hikers and trekkers with AI-powered planning, safety insights, and real-time assistance.
The platform combines route intelligence, weather awareness, device battery prediction, and AI recommendations to deliver a safer and smarter hiking experience.

It supports real-time updates using WebSockets, offline map caching, and an AI Copilot chat for on-trail guidance.

## Key Features
### AI-Powered Intelligence
- AI Route Planning – Suggests optimal hiking routes based on distance, difficulty, elevation, and user preferences
- AI Weather & Rain Prediction – Predicts rain and weather risk for selected trails using weather data and AI analysis
- Battery Usage Prediction – Estimates mobile device battery consumption based on hike duration, GPS usage, and terrain
- Top Hike Recommendations – AI suggests the best hikes to visit based on season, popularity, difficulty, and user history
- AI Copilot Chat Support – Built-in chat assistant to help users with:
  * Trail guidance
  * Safety tips
  * Weather alerts
  * Hiking preparation advice
- Real-time notifications via WebSockets


## Hiking & Navigation
- Trail metadata (distance, elevation, difficulty score)
- Offline-capable map caching for remote areas
- Saved hikes and personalized favorites
= Difficulty scoring and risk indicators

## 👤 User Experience
- Secure user authentication
- Personalized dashboard
- Saved routes and hiking history
- Notifications and alerts
- Analytical datas

## ⚡ Real-Time Capabilities
- WebSocket-based real-time notifications
- Live updates for weather alerts and safety warnings
- ASGI support using Daphne

## 🛠️ Tech Stack
- Backend: Django, ASGI
- Real-time: Django Channels, WebSockets
- AI Layer: AI/ML logic for predictions and recommendations
- Database: SQLite (development), MySQL (production)
- Server: Daphne (ASGI)
- Optional: Docker & Docker Compose


## Prerequisites
- Python 3.13 (use pyenv/venv)
- pip
- SQLite (for quick dev)
- (Optional) Docker & docker-compose

## Quickstart (local)
1. Clone repo
2. Create virtualenv and install:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
3. Create `.env` (example keys below)
4. Apply migrations and create superuser:
```bash
python manage.py migrate
python manage.py createsuperuser
```
5. Start Redis (if using channels)
6. Run development server:
```bash
python manage.py runserver 0.0.0.0:8000
```

## Running with Daphne (ASGI)
Use Daphne for production or to serve channels:
```bash
# bind to all interfaces on port 8000
daphne -b 0.0.0.0 -p 8000 smart_hiking.asgi:application

or

daphne -p 8000 smart_hiking.asgi:application
```

## Environment variables (.env example)
```
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

## Database
- Recommended: Sqlite3 for dev, Postgres for production.
- Configure `DATABASES` in settings.py or via env vars.

## Static files
Collect static for production:
```bash
python manage.py collectstatic --noinput
```

## Tests & Quality
- Run tests:
```bash
python manage.py test
```
- Lint/format:
```bash
flake8
black .
```

## Docker (optional)
Provide a docker-compose.yml for production: Postgres, Redis, Daphne, and a static file service. Run:
```bash
docker-compose up --build
```

## Migrations & Releases
- Bump migrations on model changes:
```bash
python manage.py makemigrations
python manage.py migrate
```
- Backup DB and run migrations on deploy.

# 📸 Screenshots
## 1. Index Page

<img width="1901" height="926" alt="Screenshot 2026-01-25 182653" src="https://github.com/user-attachments/assets/c2540ccf-23e8-41a2-88be-c26ed919e2c8" />

---
## 2. Contact Us

<img width="1588" height="914" alt="Screenshot 2026-01-25 185047" src="https://github.com/user-attachments/assets/738b2021-2925-4b34-bd0e-05fb30aac0c1" />

---
## 3. About

<img width="1902" height="781" alt="Screenshot 2026-01-25 185210" src="https://github.com/user-attachments/assets/91c0805e-fd6e-4c69-a744-46dc61321d14" />

---
## 4. Blogs

<img width="1887" height="846" alt="Screenshot 2026-01-25 185258" src="https://github.com/user-attachments/assets/9bc6eeb2-7e15-4954-af1f-24db992b907f" />

---
## 5. Gallery

<img width="1896" height="923" alt="Screenshot 2026-01-25 185400" src="https://github.com/user-attachments/assets/83d0f927-8af3-4473-9a79-9609440a10b4" />

---
## 6. Login

<img width="1821" height="900" alt="Screenshot 2026-01-25 185442" src="https://github.com/user-attachments/assets/f80fe3f6-7d0d-49b5-92e7-7f530fca2431" />

# Admin

## 1. Home Page

<img width="1766" height="888" alt="Screenshot 2026-01-25 185702" src="https://github.com/user-attachments/assets/0dcea7d6-6f86-4c01-8435-3c8d93fa29cf" />

---
## 2. User Management

<img width="1842" height="777" alt="Screenshot 2026-01-25 185739" src="https://github.com/user-attachments/assets/abde2083-acdd-4068-a771-69b29598b106" />

---
## 3. Manage Reviews

<img width="1889" height="918" alt="Screenshot 2026-01-25 185822" src="https://github.com/user-attachments/assets/46c8170e-5be1-4bd9-bedc-43d7f12530a1" />

## 4. Manage Hazard Reports

<img width="1894" height="917" alt="Screenshot 2026-01-25 185904" src="https://github.com/user-attachments/assets/4617ca29-783f-4c62-912b-bede06b6dede" />

## 5. Enquiries

<img width="1886" height="918" alt="Screenshot 2026-01-25 185932" src="https://github.com/user-attachments/assets/34c01ec8-bc0d-4500-a87b-79a600b8c57f" />

---
## 6. Add WildLife Risks

<img width="1210" height="881" alt="Screenshot 2026-01-25 190031" src="https://github.com/user-attachments/assets/24aa8c76-ef74-470a-a362-2edc1b3f9967" />

## 7. Manage WildLife Risks

<img width="1092" height="905" alt="Screenshot 2026-01-25 190118" src="https://github.com/user-attachments/assets/dd03e8f2-2d2b-462b-a8d0-e86344a601d5" />

---
## 7. Manage Trails

<img width="1374" height="917" alt="Screenshot 2026-01-25 190218" src="https://github.com/user-attachments/assets/668f7f6d-913f-4a95-a757-94e7a8f2d988" />

## 8. Add Trails

<img width="882" height="735" alt="Screenshot 2026-01-25 190310" src="https://github.com/user-attachments/assets/211bb742-894a-49e5-a485-3957dbb9efb7" />

## 9. Manage Trail Bookings

<img width="1672" height="750" alt="Screenshot 2026-01-25 190518" src="https://github.com/user-attachments/assets/949667bd-bb8a-4fc4-b2c1-2a246ebef94f" />

---
## 10. Manage Achievements

<img width="1858" height="847" alt="Screenshot 2026-01-25 190600" src="https://github.com/user-attachments/assets/5c295d5f-8b5d-477e-8fdf-4cb371d26b84" />

## 11. Manage Gallery

<img width="1855" height="817" alt="Screenshot 2026-01-25 190656" src="https://github.com/user-attachments/assets/ba3574f3-d88b-4540-8317-e4c1bc156afe" />

---

## 12. Manage SOS Alerts

<img width="1695" height="829" alt="Screenshot 2026-01-25 190747" src="https://github.com/user-attachments/assets/d4239d95-8575-49f6-af0b-ca495cf22cb0" />

---
## 13. Send Notifications

<img width="1566" height="615" alt="Screenshot 2026-01-25 190830" src="https://github.com/user-attachments/assets/e90fcb46-3394-4221-bdfd-255c473156b7" />

---

# User

## 1. User Home 

<img width="635" height="827" alt="Screenshot 2026-01-25 190953" src="https://github.com/user-attachments/assets/7ad427cc-8033-461f-ab94-2dee1f30887b" />

---
## 2. User Dashboard

<img width="1139" height="914" alt="Screenshot 2026-01-25 191050" src="https://github.com/user-attachments/assets/cd199750-2065-451a-9e4b-d72ec706d146" />

---
## 3. Smart Trail Finder

<img width="933" height="831" alt="Screenshot 2026-01-25 191139" src="https://github.com/user-attachments/assets/144d5a89-0ca8-4998-aca8-629e6cd0080f" />

## 4. My Plans & Schedules

<img width="1868" height="903" alt="Screenshot 2026-01-25 191435" src="https://github.com/user-attachments/assets/9e9c1fd1-1a3c-45a6-bd24-0fcdf214689c" />

## 5. Offline Safety Hazards & First Aid

<img width="1777" height="927" alt="Screenshot 2026-01-25 191526" src="https://github.com/user-attachments/assets/42cd43ef-1550-4a1e-8ce6-c178c24a5d03" />

## 6. Trek Booking History

<img width="1788" height="801" alt="Screenshot 2026-01-25 191618" src="https://github.com/user-attachments/assets/880f9595-2efe-4ad8-b360-f807458b40e3" />

---
## 7. My Achievements

<img width="1855" height="842" alt="Screenshot 2026-01-25 191742" src="https://github.com/user-attachments/assets/731610a6-8614-49a4-86d0-7d573248ec67" />

---
## 8. Notifications

<img width="1837" height="777" alt="Screenshot 2026-01-25 191812" src="https://github.com/user-attachments/assets/d5206857-a38e-4e82-a80f-09668ba7e2bb" />

---
## 9. Emergency SoS Alerts

<img width="1160" height="904" alt="Screenshot 2026-01-25 191850" src="https://github.com/user-attachments/assets/3014e81d-4045-47d6-a034-ab30026d8c93" />

## 10. Go Hike (Ai powered Hiking Companian)

<img width="1847" height="923" alt="Screenshot 2026-01-25 191958" src="https://github.com/user-attachments/assets/e0c4f075-e994-4293-868d-ffa62a03445a" />

---
## 11. WildLife Detection

<img width="1503" height="745" alt="Screenshot 2026-01-25 192053" src="https://github.com/user-attachments/assets/d467c5c4-5d23-463c-bd08-59af8a91f455" />

---
## 12. Weather & Battery Predictions (+6 Hours)

<img width="1052" height="880" alt="Screenshot 2026-01-25 192538" src="https://github.com/user-attachments/assets/3edfda8f-a625-48d1-bf62-f9e0d71ba3d4" />

---

## Troubleshooting
- Ensure Redis is running for WebSockets.
- Check `DJANGO_SECRET_KEY` and `ALLOWED_HOSTS` in production.
- Check Daphne logs for ASGI issues.
- Ensure environment variables are loaded correctly

## Contributing
- Fork the repository
- Create a feature branch
- Follow code style and add tests
- Submit a pull request

---

## 📄 License

This project is for **educational and experimental purposes**. Feel free to fork and adapt.

---

## 🙌 Author

**Sharon Varghese**
Full‑Stack Developer (React + Django)

If you like this project, don’t forget to ⭐ the repository!
