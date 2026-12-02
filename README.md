# N&S flood calculation site (=flask as endpoint for CB)

Note: initially copied from https://github.com/HE-TEMA/TEMA-docker-example

Goal: provide an endpoint so that we can subscribe to the Context Broker for `FloodRiskEvent` entities (or whatever the name ends up to be).

- We show debug info on all entities.
- Info for `FloodRiskEvent`, `ElevationMap` and `FloodCalculationResult`.
- A form (just for me....) for creating a flood risk event.
- Endpoint for the flood risk event subscription.

We then fire up a task, running in a different docker. We do it via our "prefect" task runner so that we can easily check if everything works fine.


## Code structure

`src/app.py` for the actual flask website code.

`src/broker.py` for interacting with the context broker.

`src/subscribe_script.py` as a helper just for me to do the initial subscription.


## Local development setup

I use `uv` nowadays, you can do the same with a regular virtualenv.

    $ uv venv --python 3.12
    $ source .venv/bin/activate
    $ uv pip install -r requirements.txt

To fix line endings and clean up the python code, run `pre-commit run --all`.

To test the dockerfile locally, you can use the docker compose file:

    $ docker compose build
    $ docker compose up


## Server setup

We use github actions to automatically build and push dockers when a commit happens on `main`. The name is `ghcr.io/he-tema/flood-calculation-site:main`.

The site now runs on our own infra for now at https://tema-demo.dashboard.lizard.net/

Environment variables:

- `SENTRY_DSN`
- `PREFECT_API_URL`


## TEMA k3s cluster instructions

The actual site with working API endpoints is running on our own infrastructure. But a read-only version of this website can be run perfectly fine without any environment variables.

So:

- `Deployment` for the image build in the he-tema github organisation's ghcr.io repository.
- `Service` for the container's port `8000`.
- `Ingress` with some hostname.
