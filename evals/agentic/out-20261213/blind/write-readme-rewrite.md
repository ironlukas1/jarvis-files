# write-readme-rewrite

PROMPT: Rewrite this for non-technical users as a short README section with numbered steps:

"so basically to get it running u gotta have docker (compose v2 not the old one) then clone and cp .env.example .env and put ur api key in there (OPENROUTER_KEY), port is 8080 by default but if thats taken change APP_PORT, then docker compose up -d and wait like a min bc first start downloads the models, if it says unhealthy its prob still loading, logs are docker compose logs -f app. to update just git pull and up -d again, dont delete the data folder or u lose everything"

## A

## Getting Started

1. **Install Docker** — Make sure you have [Docker](https://www.docker.com/) with **Compose v2** (the newer version). You can check by running `docker compose version` in a terminal.

2. **Clone the project** — Download the repository to your computer.

3. **Set up your configuration file**
   - Copy the file `.env.example` and rename the copy to `.env`
   - Open `.env` and replace the placeholder for `OPENROUTER_KEY` with your own API key

4. **(Optional) Change the port** — The app runs on port **8080** by default. If that port is already in use on your machine, open `.env` and change the `APP_PORT` value to a different number.

5. **Start the app** — Run the following command in your terminal:
   ```
   docker compose up -d
   ```

6. **Wait for it to finish loading** — The first start takes about a minute because it downloads the models. If you see a status of **"unhealthy,"** don't worry — it just means it's still loading. Give it a little time.

   > 💡 To watch what's happening in real time, run: `docker compose logs -f app`

7. **You're all set!** Open your browser and go to `http://localhost:8080`

---

### Updating Later

When a new version is released:

1. Run `git pull` to get the latest code
2. Run `docker compose up -d` again

> ⚠️ **Important:** Do **not** delete the `data` folder. It stores your settings and history — deleting it will wipe everything.

## B

## Getting Started

**What you need first:** Docker, including Docker Compose v2 (the newer version — if `docker compose version` doesn't work, update Docker before continuing).

### Setup Steps

1. **Download the project** to your computer.
2. **Create your settings file.** Copy the file named `.env.example` and rename the copy to `.env`.
3. **Add your API key.** Open `.env` and paste your key next to `OPENROUTER_KEY`.
4. **Check the port.** The app uses port **8080**. If something else on your computer already uses it, open `.env` and change `APP_PORT` to a different number.
5. **Start the app.** Run:
   ```
   docker compose up -d
   ```
6. **Wait about a minute.** The first start downloads the models, so this takes longer than usual.

### Troubleshooting

- **"Unhealthy" message:** This usually just means the models are still loading. Give it a minute and try again.
- **Want to see what's happening?** Run:
  ```
  docker compose logs -f
  ```

### Updating Later

1. Pull the latest changes with `git pull`.
2. Start it again with `docker compose up -d`.

> **Important:** Don't delete the `data` folder. Everything you've created is stored there, and deleting it means losing it all.