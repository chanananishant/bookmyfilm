# BookMyFilm

BookMyFilm is a movie listings application. Its Vue frontend displays movies and their details, while a Django REST-style API serves movie and showtime data backed by PostgreSQL. The Django admin is used to manage records and import spreadsheet data.

## Stack

- Frontend: Vue 3, Vue Router, Vite, Tailwind CSS
- Backend: Python 3.11, Django 4.2
- Database: PostgreSQL 16
- Local development and reverse proxy: Docker Compose and Nginx

## Run locally with Docker Compose

1. Install Docker with the Compose plugin.
2. Create a `.env` file in the project root with PostgreSQL credentials:

   ```dotenv
   POSTGRES_DB=bookmyfilm
   POSTGRES_USER=bookmyfilm
   POSTGRES_PASSWORD=change-this-local-password
   ```

   Use your own password; do not commit `.env` or real credentials.
3. Start the development services:

   ```sh
   docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
   ```

4. In a separate terminal, apply database migrations and create an admin account:

   ```sh
   docker compose -f docker-compose.yml -f docker-compose.dev.yml exec backend python manage.py migrate
   docker compose -f docker-compose.yml -f docker-compose.dev.yml exec backend python manage.py createsuperuser
   ```

### Local URLs

- Application: <http://localhost:8082>
- Django admin: <http://localhost:8082/admin/>
- Vite development server: <http://localhost:5173>
- PostgreSQL: `localhost:5332`

The database service is named `postgres` on the Compose network. The Django settings use that service name as the database host.

## API

- `GET /api/movies` — list movies
- `GET /api/movies/<movie_title>` — get movie details and showtimes

The frontend's API client targets `http://localhost:8082/api`.

## Spreadsheet imports

Use the Django admin to import movie, movie-theater, and showtime spreadsheets. A movie can be associated with multiple theaters; showtimes are associated with a movie, theater, and screen. Import spreadsheets should include the columns expected by the corresponding admin import resource.

## Production compose configuration

The production override can be started with:

```sh
docker compose -f docker-compose.yml -f docker-compose.prod.yml up --build -d
```

Review and harden Django's security settings and secrets for your deployment before exposing the application publicly.

## Frontend deployment (Cloudflare Workers)

The frontend is deployed as static assets on Cloudflare Workers (`frontend/wrangler.jsonc`). Use these Workers Builds settings:

- Root directory: `frontend`
- Build command: `npm run build`
- Deploy command: `npx wrangler deploy`
- Preview command (non-production branches): `npx wrangler preview`
