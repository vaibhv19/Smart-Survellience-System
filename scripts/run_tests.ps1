param(
    [string]$Target = "all"
)

$ErrorActionPreference = "Stop"

if ($Target -eq "links") {
    python scripts/check_links.py
    exit $LASTEXITCODE
}

python -m pytest
exit $LASTEXITCODE
