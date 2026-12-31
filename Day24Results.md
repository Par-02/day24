# Day 24, Challenge A: results

## Files written
- `Dockerfile` — builds the pinned Python dependencies, prepares the runtime data, and runs the API as a non-root user.
- `.dockerignore` — excludes local environment secrets, the virtual environment, and Git metadata from the build context.
- `docker-compose.yml` — defines the API and Streamlit dashboard services, including health-ordered startup and their network settings.
- `Day24Results.md` — records the checker output, answers, and run status.

## Checker output
```text
Dockerfile: ok
.dockerignore: ok
docker-compose.yml: ok
Docker check: clean
```

## Check questions
### Q1. Name one mistake in these files that check_docker would NOT catch.
A mistaken API port mapping such as `9000:8000` would pass: the checker only checks whether a published port string ends in `8000`. It would nevertheless make the API unavailable at the expected host address `127.0.0.1:8000`.

### Q2. Which line in docker-compose.yml makes the dashboard container run Streamlit instead of the API?
The dashboard's `command` line starts `streamlit run app/dashboard.py` and passes the server binding and port options. That overrides the image's default API command for this service.

### Q3. Why does the dashboard set STORE_API_URL in `environment` when `.env` already has a STORE_API_URL= line? Which one wins?
The dashboard needs the API's Compose service address, `http://api:8000`, rather than a host-local address, so it sets that URL for this container. Compose gives a value set by the service's `environment` attribute precedence over the same variable supplied through `env_file`, so `http://api:8000` wins (per the [Compose environment-variable precedence documentation](https://docs.docker.com/compose/how-tos/environment-variables/envvars-precedence/)).

## Run status (for the user to fill in)
- pytest tests/test_day24_docker.py: (not run by agent)
- docker compose up --build: (not run by agent)
- python -m app.smoke: (not run by agent)

## Challenge B: CI pipeline

### Files changed
.github/workflows/ci.yml — added a Docker image build job that waits for the test job.

### Checker output
Not run: terminal commands were explicitly prohibited.

### Check questions
#### Q1. Day 11's tests.yml is still in .github/workflows. On GitHub, how many times would the tests run per push? Why do we keep it?
The tests run twice per push: once in the Day 11 `tests.yml` workflow and once in this `ci.yml` workflow, since both trigger on `push`. The Day 11 workflow is kept because the client tests depend on it; the duplicate run consumes additional runner time and CI resources.

#### Q2. If you used Copilot for the build job: what, if anything, did you change before you saved it, and why?
I used Copilot to help write the build job and checked that it waits for `test`, checks out the code first, uses `ubuntu-latest`, and runs the required Docker build command. I left out any secret values because the job does not need them.

#### Q3. Delete the needs line for a moment, make one test fail, then commit and push. What does the Actions tab show for the two jobs?
Without `needs: test`, GitHub would start `build` alongside `test` rather than waiting. If the test fails, the build could still succeed, so the Actions tab would show the test job failed and the build job's independent result; this is the expected behavior, not an experiment I ran.

### Run status (for the user to fill in)
- pytest tests/test_day24_ci.py: (not run by agent)
- git push and the Actions tab result: (not run by agent)
- Q3 observed result: (fill in after the experiment)
