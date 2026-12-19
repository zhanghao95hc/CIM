# RUNTIME_NODE, RUNTIME_NODE_MODULES, RUNTIME_PYTHON and SKILL_DIR refer to the local presentation runtime.
$ErrorActionPreference='Stop'
foreach ($key in 'RUNTIME_NODE','RUNTIME_NODE_MODULES','RUNTIME_PYTHON','SKILL_DIR'){
    if (-not (Test-Path -LiteralPath ([Environment]::GetEnvironmentVariable($key)))) {throw "Set $key"}
}
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$runtime=Split-Path (Split-Path (Split-Path (Split-Path $env:RUNTIME_NODE_MODULES))) -Leaf
$work=Join-Path $root ("tmp/atlas-"+$runtime)
New-Item -ItemType Directory -Force -Path $work | Out-Null
& $env:RUNTIME_PYTHON -X utf8 "$PSScriptRoot/build.py"
if ($LASTEXITCODE) {throw 'Data check failed'}
Copy-Item -LiteralPath "$root/tmp/atlas/data.json" -Destination "$work/data.json"
if (-not (Test-Path -LiteralPath "$work/node_modules")) {
    New-Item -ItemType Junction -Path "$work/node_modules" -Target $env:RUNTIME_NODE_MODULES | Out-Null
}
Copy-Item -LiteralPath "$PSScriptRoot/slides.mjs" -Destination "$work/slides.mjs"
& $env:RUNTIME_NODE --check "$work/slides.mjs"
if ($LASTEXITCODE) {throw 'Syntax error'}
& $env:RUNTIME_NODE "$work/slides.mjs"
if ($LASTEXITCODE) {throw 'Presentation build failed'}
