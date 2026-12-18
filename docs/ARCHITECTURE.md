# uMuse architecture

These diagrams describe the code as of 18 December 2026. The source of each one is a Mermaid
file in [`diagrams/`](diagrams/), so it can be edited and rendered again with
`mmdc -i diagrams/<name>.mmd -o diagrams/<name>.png -c diagrams/mermaid-config.json -s 2 -b white`.

1. [Analysis pipeline](#1-analysis-pipeline)
2. [Data schema](#2-data-schema)
3. [Hosting](#3-hosting)
4. [Melody permission flow](#4-melody-permission-flow)

## 1. Analysis pipeline

![Analysis pipeline, from the upload form to the reading page](diagrams/1-pipeline.png)

An upload goes from `web/app.py` to `scripts/pipeline.py`. One track is analysed at a time, and a
file that does not decode never reaches the vault. Each step adds to a single reading.
`check.py` has to pass before `results/<code>.json` is replaced, so a failed run leaves any saved
reading as it was. A recording marked as a short sketch skips both corpus comparisons, and
section-length comparisons need at least three detected sections.

## 2. Data schema

![The fields of a reading record and how they nest](diagrams/2-schema.png)

uMuse has no database. Each reading is one JSON file, `results/<code>.json`, and
[`data/EXAMPLE.schema.json`](../data/EXAMPLE.schema.json) lists every field with a placeholder
that describes it. Every section and every comparison carries `available`. When a part could not
be produced, `reason_if_unavailable` says why, and the page shows that reason. The `melody`
section only appears when melody is switched on for the installation.

## 3. Hosting

![Hosting: the browser, the Oracle server, the researcher's laptop and GitHub](diagrams/3-hosting.png)

The hosted app runs on an Oracle Cloud free-tier server at https://158.101.5.250, set up on
18 December 2026. nginx serves it over HTTPS and passes requests to the Docker container, which
listens only on the server itself. Uploads and readings live in `/srv/umuse/data`, outside the
container. Every page except `/healthz` needs the researcher sign-in.

The researcher's laptop runs the same app in local mode. It is the only place where vocal
separation and melody run, and it holds the private vault with the audio, participant codes and
consent records, all outside the repository.

The Sprint 1 deployment on Railway no longer responds at its address (checked 18 December 2026).
The Railway deploy workflow is still in `.github/workflows/deploy.yml`, switched off.

## 4. Melody permission flow

![Melody permission flow, from the installation flags to the deleted vocal stem](diagrams/4-melody.png)

Melody needs two switches on the installation (`UMUSE_SEPARATION=1` and `UMUSE_MELODY=1`) and a
ticked permission box for each recording. Every choice, yes or no, is appended to
`consents/<code>.jsonl`. The artist's own consent is recorded separately, on the consent form.
The vocal stem exists only in a temporary folder while the melody is read, and it is deleted
afterwards, including after a failure or a timeout.
