$ErrorActionPreference = 'Stop'
if (-not $env:SETUP_TEST_PYTHON -or (Test-Path -LiteralPath 'install.py')) {
    throw 'Use test_latest.py with a fresh isolated directory.'
}
$text = [IO.File]::ReadAllText((Join-Path $pwd 'Setup.cmd'))
$body = ($text -split '(?m)^# Windows bootstrap\r?$',2)[1]
$parts = $body -split '(?m)^# Run in an empty directory\..*$',2
if ($parts.Count -ne 2) { throw 'Missing launcher entry' }
. ([scriptblock]::Create($parts[0]))
$env:CODEX_REPLACE = ''
$stale = Join-Path $pwd 'install.py'
New-Item -ItemType File -Path $stale -Value 'raise SystemExit("Stale installer ran")' | Out-Null
$py = $env:SETUP_TEST_PYTHON
$revision = 'a' * 40
if ((Get-StablePython @('Python.Python.3.9 3.9.9','Python.Python.3.14 3.14.1','Python.Python.3.15 3.15.0rc2','Python.Python.3.13 3.13.7')) -ne '3.14') {
    throw 'Selected pre-release or wrong Python'
}
function Initialize-WinGet { $script:ready = $true }
function Install-SetupPackage($id) { $script:installed += $id }
function Get-SetupPython { return $py }
function Invoke-LoginManager($arguments,$interactive) {
    if ($interactive) {
        if ($arguments -notmatch '--browser --username o0DzeroK0o') { throw 'Wrong login' }
        $script:signins++
        if ($case -eq 'cancel') { throw 'Canceled' }
    } elseif ($script:signins -or $case -ne 'first') {
        if ($case -ne 'cancel') { return 'fixture' }
    }
}
function Invoke-RestMethod($Uri,$Headers,$MaximumRedirection,$TimeoutSec) {
    if ($Uri -match '/user$') {
        if ($case -eq 'wrong') { return @{ login='other' } }
        return @{ login=$owner }
    }
    if ($Uri -match '/git/ref/heads/main$') { return @{ ref='refs/heads/main'; object=@{sha=$revision} } }
    return @{ id=1513393310; full_name=$repository; visibility='private'; private=($case -ne 'public'); permissions=@{push=$true} }
}
function git.exe {
    $global:LASTEXITCODE = 0
    if ($args -contains 'credential-manager') {
        if ($case -eq 'first' -and $script:installed -notcontains 'Git.GCM') { $global:LASTEXITCODE = 1 }
    } elseif ($args -contains 'clone') {
        if ($case -eq 'offline') { $global:LASTEXITCODE = 1; return }
        if ($args -notcontains '--no-checkout' -or $args -notcontains 'main') { throw 'Unsafe clone' }
        [void](New-Item -Type Directory -Path $args[-1])
    } elseif ($args -contains 'rev-parse') {
        if ($case -eq 'race') { return ('b'*40) }
        return $revision
    } elseif ($args -contains 'ls-tree') {
        '100644 blob fake install.py'
        if ($case -eq 'link') { '120000 blob fake symlink' }
    } elseif ($args -contains 'checkout') {
        $dir = $args[[array]::IndexOf($args, '-C') + 1]
        foreach ($file in @('online.py','enable_sync.py','sync.py','snapshot.json')) {
            New-Item -Type File -Path (Join-Path $dir $file) | Out-Null
        }
        $code = 'from pathlib import Path;import sys;Path("../restored").write_text("latest "+str(sys.argv[1:]))'
        Set-Content -LiteralPath (Join-Path $dir 'install.py') -Encoding ASCII -Value $code
    } else { throw 'Unexpected command' }
}
foreach ($case in @('first','repeat','cancel','wrong','public','offline','race','link')) {
    $dir = New-Item -Type Directory -Path $case
    Push-Location -LiteralPath $dir.FullName
    try {
        $script:signins = 0
        $script:installed = @()
        $script:setupResult = 1
        $env:CODEX_REPLACE = if ($case -eq 'repeat') { '1' } else { '' }
        $failure = ''
        try { Invoke-OnlineSetup } catch { $failure = $_.Exception.Message }
        $restored = Test-Path -LiteralPath 'restored'
        $ok = $case -in @('first','repeat')
        if ($ok -ne $restored -or $ok -ne ($script:setupResult -eq 0)) { throw "Bad result for $case. $failure" }
        if ($ok -and ((Get-Content restored -Raw) -match '--replace') -ne ($case -eq 'repeat')) { throw 'Bad options' }
        if ($script:signins -ne [int]($case -in @('first','cancel'))) { throw "Wrong browser count for $case" }
        if ($case -eq 'first' -and $script:installed -notcontains 'Git.GCM') { throw 'Missing GCM' }
        if (-not $ok -and -not $failure) { throw "Missing failure for $case" }
        Write-Host $case $restored $failure
    } finally { Pop-Location }
}
Write-Host 'LAUNCHER OK'
