# List the available recipes
default:
    @just --list

# Serve the documentation with live reload, e.g. `just docs -a localhost:8001` for another port
docs *args:
    uv run zensical serve {{ args }}

# Build the documentation into site/
build:
    uv run zensical build

# Generate a new project from the template
template:
    uv run cookiecutter . -f --no-input --verbose

# Remove build artifacts, the generated project and git-ignored files in the template
clean:
    rm -rf build dist *.egg-info
    rm -rf project_name
    rm -rf .ruff_cache
    cd '{{{{ cookiecutter.project_name }}' && find . -type f -print0 | git check-ignore -z --stdin | xargs -0 rm -f
