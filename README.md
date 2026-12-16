# mini-project-4-backend-cloud

Backend server 2 of **EE471 Mini Project 4: Digi Vincent**.

A small Django API that runs in a Docker container on an Azure Linux VM.
The Flutter app sends it the image that Stable Diffusion painted, and the
server returns information about that image or a converted copy.

## Endpoints

| Method | URL | Request | Response |
|---|---|---|---|
| GET | `/` | none | `{"service": "backend-cloud", "version": "X.Y.Z"}` |
| POST | `/get/resolution` | multipart file field `image` | `{"width": 768, "height": 384, "resolution": "768x384", "format": "PNG", "mode": "RGB"}` |
| POST | `/convert/grayscale` | multipart file field `image` | The image in grayscale as `image/png`, size in the `X-Image-Resolution` header |

A missing or broken image returns status 400 with `{"error": "..."}`.

```bash
curl -F "image=@painting.png" http://YOUR-VM-IP:8000/get/resolution
curl -F "image=@painting.png" -o gray.png http://YOUR-VM-IP:8000/convert/grayscale
```

## Run locally

```bash
python -m venv .venv
.venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python manage.py test
python manage.py runserver 0.0.0.0:8000
```

## Run with Docker

```bash
docker build -t backend-cloud .
docker run -d --name backend-cloud -p 8000:8000 backend-cloud
docker logs -f backend-cloud
```

## Deployment

The one-time setup of the Azure VM (Docker, open port 8000, self-hosted
runner) is described in [AZURE_SETUP.md](AZURE_SETUP.md).

## CI/CD

| Workflow | Trigger | What it does |
|---|---|---|
| CI Linting (`ci_linting.yaml`) | Pull request to `main` | ruff lint and format checks, pre-commit on all files, Django tests |
| CI Semantic Versioning (`ci_version.yaml`) | Push to `main` | semantic-release: next version from the commit messages, `CHANGELOG.md`, `VERSION`, git tag, GitHub Release |
| CD Azure VM (`cd_azure_vm.yaml`) | CI Semantic Versioning succeeded | On the VM's self-hosted runner: build the image, replace the container, health check |

Commit messages follow Conventional Commits: `fix:` raises the patch version,
`feat:` the minor version and `BREAKING CHANGE:` the major version.

## Repository layout

```
cloudsite/            Django project: settings, URLs, WSGI entry point
imagetools/           Django app: views, URLs and tests of the image API
publish/              bump_version.py, called by semantic-release
.github/workflows/    CI and CD workflows
Dockerfile            Container image (Python 3.12 + gunicorn)
```
