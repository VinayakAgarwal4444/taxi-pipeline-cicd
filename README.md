# Taxi pipeline CI/CD

NYC yellow taxi trips, loaded and tested with DuckDB and dbt in Docker, and shipped by GitHub Actions.
The project buidls on skills for docker, dbt and CI/CD. Docker is used for containarization and volume use and also so containers can be published on GHCR. DBT helps in data transformation and data checks and testing. Finally github actions are used for CI/CD so each PR passes all tests and is only then merged.  

## Roadmap

Each step is finished when its "Done when" is true.

- [x] **1. Docker basics.** Write a Dockerfile that runs a Python script. Done when `docker run` prints the DuckDB version.
- [x] **2. Ingest.** Download one month of trips into a Docker volume and load it into DuckDB. Done when a rerun leaves the row count unchanged.
- [x] **3. Compose.** Replace the long `docker run` command. Done when `docker compose up` does the whole load.
- [x] **4. dbt.** Build staging and fact models. Done when bad fares and impossible dates are handled on purpose.
- [x] **5. Tests.** Add dbt tests and a small sample with bad rows. Done when a bad file makes the run fail.
- [x] **6. CI.** Run lint, build and tests on every pull request. Done when GitHub blocks a bad pull request.
- [x] **7. CD.** Scan the image, tag it with the commit and push it to GHCR on merge. Done when the image can be pulled and run.
- [x] **8. Scale.** Load a full year incrementally. Done when the row count and load time are recorded here.

## Step 1: Docker basics

Write two files:

1. `ingest.py`: import `duckdb` and print its version.
2. `Dockerfile`, with these instructions in order:
   - `FROM` a slim Python 3.12 image
   - `WORKDIR` to choose a folder inside the image
   - `RUN` to install `duckdb` with pip
   - `COPY` to bring in `ingest.py`
   - `CMD` to run it

Then run:

```
docker build -t taxi-pipeline .
docker run --rm taxi-pipeline
```

Experiment: change the text that `ingest.py` prints and build again. Which steps say `CACHED`? Now move `COPY` above `RUN` and repeat. What changed, and why does the order matter?

Test yourself:  
docker run --rm --pull always -e MONTHS=2025-01 -v taxi-demo:/data ghcr.io/vinayakagarwal4444/taxi-pipeline-cicd:latest
docker run --rm -v taxi-demo:/data -w /app/dbt ghcr.io/vinayakagarwal4444/taxi-pipeline-cicd:latest dbt build       

What I built:
 Raw trips loaded │ 52,390,973 across 13 months              │
├──────────────────┼──────────────────────────────────────────┤
│ Clean trips      │ 51,336,871 (2.01% removed)               │
├──────────────────┼──────────────────────────────────────────┤
│ Rerun time       │ 28 seconds down to 2                     │
├──────────────────┼──────────────────────────────────────────┤
│ Tests            │ 7, run on every pull request             │
├──────────────────┼──────────────────────────────────────────┤
│ Delivery         │ scanned, then published to GHCR on merge  

There were some trips which had 2 rows and the 2 rows total fare would cancel to 0, these are probably cancelled fares/trips, for now I have only removed the negative total fair rows which inflates the actual total revenue, in future might need to work on a solution to handle these trips. 