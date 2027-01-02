![GitHub Workflow Status](https://img.shields.io/github/actions/workflow/status/kornicameister/CV/ci.yml?branch=master)

# CV
Personal CV (src)

The current CV, including the PDF, is at https://kornicameister.github.io/cv/.
GitHub releases are no longer published; the existing ones are outdated.

## Web Version

The CV is published at https://kornicameister.github.io/cv/. The old address, `/CV/`,
serves the redirect page from [`redirect/`](redirect/).

The previous SPA website is kept in `web/` and is no longer deployed.

### Build Web Version

```bash
make web-dev  # Development server
make web      # Production build
```

See [`web/README.md`](web/README.md) for full documentation.
