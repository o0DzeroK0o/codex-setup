@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "CODEX_LAUNCHER=%~f0"
set "CODEX_REPLACE="
if "%~1"=="" goto online
if "%~1"=="--replace" if "%~2"=="" (
    set "CODEX_REPLACE=1"
    goto online
)
rem All other argument combinations go to the local, offline parser.
if not exist "%~dp0install.py" (
    echo Offline modes require the extracted ZIP.
    exit /b 1
)
py.exe -3 -I -B -c "import sys;sys.exit(sys.version_info[:2] < (3,12))" >nul 2>&1
if not errorlevel 1 goto launcher
for /f "delims=" %%P in ('where.exe python.exe 2^>nul ^| findstr.exe /i /v WindowsApps') do (
    "%%P" -I -B -c "import sys;sys.exit(sys.version_info[:2] < (3,12))" >nul 2>&1
    if not errorlevel 1 (
        set "PY=%%P"
        goto local
    )
)
for /d %%D in ("%LocalAppData%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do (
    "%%~fD\python.exe" -I -B -c "import sys;sys.exit(sys.version_info[:2] < (3,12))" >nul 2>&1
    if not errorlevel 1 (
        set "PY=%%~fD\python.exe"
        goto local
    )
)
echo Python 3.12 or newer is required for offline modes.
exit /b 1
:local
"%PY%" -I -B -X utf8 "%~dp0install.py" %*
exit /b %errorlevel%
:launcher
py.exe -3 -I -B -X utf8 "%~dp0install.py" %*
exit /b %errorlevel%
:online
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -Command "$s=[IO.File]::ReadAllText($env:CODEX_LAUNCHER); & ([scriptblock]::Create(($s -split '(?m)^# Windows bootstrap\r?$',2)[1]))"
set "result=%errorlevel%"
if not "%result%"=="0" echo Setup incomplete. See details above. Exit code %result%.
if "%~1"=="" pause
exit /b %result%

# Windows bootstrap
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$owner = 'o0DzeroK0o'
$repository = "$owner/codex-setup"
$env:GCM_TRACE_SECRETS = '0'
$env:GIT_TERMINAL_PROMPT = '0'
$env:GCM_INTERACTIVE = 'never'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

function Update-SetupPath {
    $env:Path = @([Environment]::GetEnvironmentVariable('Path','User'),
        [Environment]::GetEnvironmentVariable('Path','Machine'),
        "$env:LOCALAPPDATA\Microsoft\WindowsApps", "$env:LOCALAPPDATA\Programs\Git\cmd",
        "$env:ProgramFiles\Git\cmd", $initialPath) -join ';'
}

function Test-WinGetReady {
    try {
        if (Get-Command winget.exe -ErrorAction SilentlyContinue) {
            winget.exe --version | Out-Null
            return $LASTEXITCODE -eq 0
        }
    } catch { Write-Host 'WinGet needs repair.' }
    return $false
}

function Initialize-WinGet {
    Update-SetupPath
    if (Test-WinGetReady) { return }
    Write-Host 'Registering Windows App Installer...'
    try {
        Add-AppxPackage -RegisterByFamilyName -MainPackage Microsoft.DesktopAppInstaller_8wekyb3d8bbwe
    } catch { Write-Host 'App Installer is not registered yet.' }
    if (Test-WinGetReady) { return }
    Write-Host 'Installing WinGet from Microsoft.WinGet.Client...'
    Install-PackageProvider -Name NuGet -Scope CurrentUser -MinimumVersion 2.8.5.201 -Force | Out-Null
    Install-Module -Name Microsoft.WinGet.Client -Repository PSGallery -Scope CurrentUser -Force
    Import-Module Microsoft.WinGet.Client
    Repair-WinGetPackageManager -Latest -Force
    Update-SetupPath
    if (-not (Test-WinGetReady)) { throw 'WinGet unavailable. Check App Installer and Windows policy.' }
}

function Install-SetupPackage([string]$id) {
    Write-Host "Installing or updating $id..."
    winget.exe install --id $id --exact --source winget --silent --accept-source-agreements --accept-package-agreements --disable-interactivity
    if ($LASTEXITCODE -notin @(0,-1978335189,-1978335153)) {
        throw "WinGet failed for $id ($LASTEXITCODE)."
    }
    Update-SetupPath
}

function Get-StablePython([string[]]$catalog) {
    $versions = foreach ($line in $catalog) {
        if ($line -match '\bPython\.Python\.(3\.\d+)\s+(3\.\d+)\.\d+(?:\s|$)' -and
            $Matches[1] -eq $Matches[2] -and [version]$Matches[1] -ge [version]'3.12') {
            [version]$Matches[1]
        }
    }
    if (-not $versions) { throw 'No supported stable Python in WinGet.' }
    return ($versions | Sort-Object -Descending | Select-Object -First 1).ToString()
}

function Get-SetupPython {
    $catalog = winget.exe search --query Python.Python.3 --source winget --accept-source-agreements --disable-interactivity
    if ($LASTEXITCODE -ne 0) { throw 'Could not read the WinGet Python catalog.' }
    $version = Get-StablePython $catalog
    Install-SetupPackage "Python.Python.$version" | Out-Host
    $suffix = $version.Replace('.','')
    $paths = @("$env:LOCALAPPDATA\Programs\Python\Python$suffix\python.exe","$env:ProgramFiles\Python$suffix\python.exe")
    $current = $paths | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
    if (-not $current) { throw "Python $version not found after installation." }
    & $current -I -B -c "import sys, tomllib; sys.exit('%d.%d' % sys.version_info[:2] != '$version')"
    if ($LASTEXITCODE -ne 0) { throw 'Python version check failed.' }
    # Keep the interpreter of a pre-existing task. The installer rechecks its exact action.
    $task = Get-ScheduledTask -TaskPath '\' -TaskName "Codex-ProfileSync-$owner" -ErrorAction SilentlyContinue
    if ($task -and $task.Actions.Count -eq 1) {
        $exe = $task.Actions[0].Execute
        foreach ($prefix in @("$env:LOCALAPPDATA\Programs\Python","$env:ProgramFiles")) {
            if ($exe -match ('^' + [regex]::Escape($prefix) + '\\Python3(1[2-9]|[2-9]\d)\\pythonw\.exe$')) {
                $existing = Join-Path (Split-Path -Parent $exe) 'python.exe'
                if (Test-Path -LiteralPath $existing -PathType Leaf) { return $existing }
            }
        }
    }
    return $current
}

function Invoke-LoginManager([string]$arguments, [bool]$interactive) {
    $proc = New-Object Diagnostics.Process
    $start = $proc.StartInfo
    $start.FileName = (Get-Command git.exe).Source
    $start.WorkingDirectory = $pwd.Path
    $start.Arguments = "credential-manager $arguments"
    $start.UseShellExecute = $false
    $start.RedirectStandardInput = $true
    $start.RedirectStandardOutput = $true
    $start.RedirectStandardError = $true
    $wait = 40000
    if ($interactive) {
        $start.EnvironmentVariables['GCM_INTERACTIVE'] = 'true'
        $start.EnvironmentVariables['GIT_TERMINAL_PROMPT'] = '1'
        $start.EnvironmentVariables['GCM_GUI_PROMPT'] = '1'
        $wait = 600000
    }
    try {
        [void]$proc.Start()
        $output = $proc.StandardOutput.ReadToEndAsync()
        $errors = $proc.StandardError.ReadToEndAsync()
        if (-not $interactive) {
            $proc.StandardInput.WriteLine("protocol=https" + [char]10 + "host=github.com" + [char]10 + "username=$owner" + [char]10)
        }
        $proc.StandardInput.Close()
        if (-not $proc.WaitForExit($wait)) {
            $proc.Kill()
            throw 'GitHub sign-in timed out.'
        }
        if ($interactive) {
            if ($proc.ExitCode -ne 0) { throw 'GitHub sign-in canceled or failed.' }
        } elseif ($proc.ExitCode -eq 0 -and $output.Result -match '(?m)^password=([^\r\n]+)') {
            return $Matches[1]
        }
    } finally { $proc.Dispose() }
}

function Get-VerifiedHead {
    for ($attempt = 0; $attempt -lt 2; $attempt++) {
        $secret = Invoke-LoginManager 'get' $false
        if ($secret) {
            $headers = @{ Authorization = "Bearer $secret"; Accept = 'application/vnd.github+json' }
            try {
                $user = Invoke-RestMethod 'https://api.github.com/user' -Headers $headers -MaximumRedirection 0 -TimeoutSec 40
                if ($user.login -cne $owner) { throw 'Wrong GitHub account.' }
                $endpoint = "https://api.github.com/repos/$repository"
                $repo = Invoke-RestMethod $endpoint -Headers $headers -MaximumRedirection 0 -TimeoutSec 40
                if ($repo.id -ne 1513393310 -or $repo.full_name -cne $repository -or $repo.visibility -ne 'private' -or
                    $repo.private -ne $true -or $repo.archived -or $repo.permissions.push -ne $true) {
                    throw 'Expected the private, writable Codex backup repository.'
                }
                $ref = Invoke-RestMethod "$endpoint/git/ref/heads/main" -Headers $headers -MaximumRedirection 0 -TimeoutSec 40
                if ($ref.ref -cne 'refs/heads/main' -or $ref.object.sha -cnotmatch '^[0-9a-f]{40}$') { throw 'Invalid GitHub revision.' }
                return $ref.object.sha
            } catch {
                if ([int]$_.Exception.Response.StatusCode -ne 401) { throw 'Cannot verify GitHub account, repository access or branch. Check access and network.' }
            } finally { $headers = $null }
        }
        if ($attempt -eq 1) { throw 'Could not authenticate the GitHub owner.' }
        Write-Host "Opening GitHub. Sign in as $owner and authorize Git Credential Manager."
        $login = "github login --browser --username $owner"
        if ($secret) { $login += ' --force' }
        Invoke-LoginManager $login $true
    }
}

function Get-SetupSource([string]$destination) {
    $head = Get-VerifiedHead
    Write-Host "Downloading verified main $head..."
    $opts = @('-c','credential.helper=','-c','credential.helper=manager','-c',"credential.username=$owner",
              '-c','core.longpaths=true','-c','core.autocrlf=false','-c','http.followRedirects=false')
    git.exe @opts clone --quiet --no-checkout --no-tags --depth 1 --single-branch --branch main "https://github.com/$repository.git" $destination
    if ($LASTEXITCODE -ne 0) { throw 'Download failed. No local snapshot will be restored.' }
    $actual = git.exe -C $destination rev-parse HEAD
    if ($LASTEXITCODE -ne 0 -or $actual -cne $head) { throw 'GitHub revision changed during download. Reopen Setup.cmd.' }
    $tree = git.exe -C $destination ls-tree -r HEAD
    if ($LASTEXITCODE -ne 0 -or -not $tree -or ($tree -notmatch '^100(644|755) blob ')) { throw 'Invalid files or links in Git tree.' }
    git.exe @opts -C $destination checkout --quiet --detach $head
    if ($LASTEXITCODE -ne 0) { throw 'Could not extract the verified source.' }
    foreach ($item in @('install.py','online.py','sync.py','enable_sync.py','snapshot.json')) {
        if (-not (Test-Path -LiteralPath (Join-Path $destination $item) -PathType Leaf)) { throw "Missing $item" }
    }
}

function Invoke-OnlineSetup {
    Initialize-WinGet
    Install-SetupPackage 'Git.Git' | Out-Host
    try {
        git.exe credential-manager --version 2>$null | Out-Null
        $hasManager = $LASTEXITCODE -eq 0
    } catch { $hasManager = $false }
    if (-not $hasManager) {
        Install-SetupPackage 'Git.GCM' | Out-Host
        git.exe credential-manager --version | Out-Host
        if ($LASTEXITCODE -ne 0) { throw 'Git Credential Manager unavailable.' }
    }
    $source = Join-Path $pwd 'latest'
    Get-SetupSource $source
    $python = Get-SetupPython
    $options = @()
    if ($env:CODEX_REPLACE -eq '1') { $options += '--replace' }
    Push-Location -LiteralPath $source
    try {
        & $python -I -B -X utf8 (Join-Path $source 'install.py') @options
        $script:setupResult = $LASTEXITCODE
    } finally { Pop-Location }
}

# Run in an empty directory. Neither the ZIP nor the caller's Git checkout is modified.
$initialPath = $env:Path
$script:setupResult = 1
$tempRoot = [IO.Path]::GetFullPath([IO.Path]::GetTempPath())
$name = 'cx-' + [guid]::NewGuid().ToString('N').Substring(0,12)
$work = New-Item -ItemType Directory -Path (Join-Path $tempRoot $name)
Push-Location -LiteralPath $work.FullName
try {
    Invoke-OnlineSetup
} catch {
    Write-Host "SETUP FAILED. $($_.Exception.Message)"
} finally {
    Pop-Location
    $resolved = (Resolve-Path -LiteralPath $work.FullName).ProviderPath
    if ($resolved -eq [IO.Path]::Combine($tempRoot,$name) -and -not ((Get-Item -LiteralPath $resolved).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        Remove-Item -LiteralPath $resolved -Recurse -Force -ErrorAction SilentlyContinue
    }
}
exit $script:setupResult
