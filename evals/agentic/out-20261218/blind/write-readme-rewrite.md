# write-readme-rewrite

PROMPT: Rewrite this for non-technical users as a short README section with numbered steps:

"so basically to get it running u gotta have docker (compose v2 not the old one) then clone and cp .env.example .env and put ur api key in there (OPENROUTER_KEY), port is 8080 by default but if thats taken change APP_PORT, then docker compose up -d and wait like a min bc first start downloads the models, if it says unhealthy its prob still loading, logs are docker compose logs -f app. to update just git pull and up -d again, dont delete the data folder or u lose everything"

## A

## Getting Started

1. **Install Docker** with Docker Compose v2 (not the older Compose version).
2. **Clone the repository** and open the project folder.
3. **Create your configuration file** by running `cp .env.example .env`, then add your API key as `OPENROUTER_KEY`.
4. **Choose a port if needed.** The app uses port `8080` by default. If that port is already in use, set a different port in `APP_PORT`.
5. **Start the app** with `docker compose up -d`.
6. **Wait for it to start.** The first launch can take about a minute while the models download. If the app shows as `unhealthy`, it is probably still loading. To view the logs, run `docker compose logs -f app`.
7. **Update the app when needed.** Run `git pull`, then restart it with `docker compose up -d`.
8. **Keep the `data` folder.** Don’t delete it, or you’ll lose your saved data.