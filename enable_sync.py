"""Install the limited, per-user task only for the owner of the private repository."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import sync
from install import PROFILE, atomic, snapshot

NAME = 'Codex-ProfileSync-o0DzeroK0o'
REGISTER = r"""
$ErrorActionPreference = 'Stop'
$name = $env:PROFILE_SYNC_NAME
$exe = $env:PROFILE_SYNC_EXE
$folder = $env:PROFILE_SYNC_FOLDER
$arguments = '-I -B -X utf8 "' + (Join-Path $folder 'sync.py') + '" --run'
$user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$previous = Get-ScheduledTask -TaskName $name -TaskPath '\' -ErrorAction SilentlyContinue
if ($null -ne $previous) {
    if ($previous.Actions.Count -ne 1 -or $previous.Actions[0].Execute -ne $exe -or
        $previous.Actions[0].Arguments -ne $arguments -or $previous.Principal.RunLevel -ne 'Limited') {
        throw 'Different scheduled task already exists'
    }
    Write-Output ('Existing task: ' + $previous.State)
    exit 0
}
if ($env:PROFILE_SYNC_CHECK -eq 'yes') { exit 0 }
$action = New-ScheduledTaskAction -Execute $exe -Argument $arguments -WorkingDirectory $folder
$trigger = New-ScheduledTaskTrigger -Once -At ((Get-Date).AddSeconds(30)) -RepetitionInterval (New-TimeSpan -Minutes 2)
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 10)
$description = 'Back up selected personal Codex files to the private repository o0DzeroK0o/codex-setup. See %LOCALAPPDATA%\CodexProfileSync\status.json.'
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description $description | Out-Null
(Get-ScheduledTaskInfo -TaskName $name).NextRunTime
"""


def install_task(current):
    folder = Path(os.environ['LOCALAPPDATA']) / 'CodexProfileSync'
    desktop_python = Path(sys.executable).with_name('pythonw.exe')
    if sync.linked(folder) or not desktop_python.is_file():
        raise sync.Blocked('unexpected install path or missing pythonw.exe')
    env = dict(os.environ, PROFILE_SYNC_NAME=NAME, PROFILE_SYNC_EXE=str(desktop_python),
               PROFILE_SYNC_FOLDER=str(folder))
    shell = Path(os.environ['SystemRoot']) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
    cmd = [shell, '-NoProfile', '-NonInteractive', '-Command', REGISTER]
    subprocess.run(cmd, env=dict(env, PROFILE_SYNC_CHECK='yes'), check=True, timeout=60)
    folder.mkdir(exist_ok=True)
    baseline = folder / 'baseline.json'
    info = snapshot()
    if not baseline.exists():
        if next(sync.absent(Path.home(), info['files']), None) is not None:
            raise sync.Blocked('restore the profile before enabling deletion sync')
        atomic(baseline, sync.encoded(info))
    # Only retain digests of pre-existing matches verified against the private copy.
    verified = {k: v for k, v in info['files'].items() if current['files'].get(k) == v}
    blob_ids = {}
    lines = sync.known_lines(PROFILE, verified, blob_ids)
    sync.remember_blobs(folder, blob_ids)
    atomic(folder / 'known-lines.json', sync.encoded(lines))
    source = (ROOT / 'sync.py').read_bytes()
    installed = folder / 'sync.py'
    if not installed.exists() or installed.read_bytes() != source:
        atomic(installed, source)
    subprocess.run(cmd, env=dict(env, PROFILE_SYNC_CHECK='no'), check=True, timeout=60)
    print('Task:', NAME)


def browser_login(*, rejected):
    git = shutil.which('git.exe')
    if not git:
        raise sync.Blocked('Git missing')
    cmd = [git, 'credential-manager', 'github', 'login', '--browser', '--username', sync.OWNER]
    if rejected:
        cmd.append('--force')
    print(f'Opening GitHub in your browser. Sign in as {sync.OWNER} and authorize '
          'Git Credential Manager. Keep this window open.', flush=True)
    # Only this child may prompt. Never echo OAuth output to the installer.
    env = dict(os.environ, GCM_INTERACTIVE='true', GIT_TERMINAL_PROMPT='1',
               GCM_GUI_PROMPT='1', GCM_TRACE_SECRETS='0')
    try:
        result = subprocess.run(cmd, env=env, timeout=600, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        raise sync.Blocked('GitHub sign-in timed out') from None
    if result.returncode:
        raise sync.Blocked('GitHub sign-in canceled or failed. Check Git Credential Manager and your browser.')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--enable', action='store_true', required=True)
    cli.add_argument('--browser-login', action='store_true', help='Allow one browser sign-in during setup')
    args = cli.parse_args()
    try:
        try:
            _, current = sync.GitHub().latest()
        except sync.AuthenticationRequired as exc:
            if not args.browser_login:
                raise
            browser_login(rejected=exc.rejected)
            # A successful OAuth exit alone does not prove access to this private repo.
            _, current = sync.GitHub().latest()
        if not current.get('files') or not current.get('preferences'):
            raise sync.Blocked('invalid remote manifest')
        install_task(current)
        return 0
    except Exception as exc:
        print('Sync not configured:', str(exc) if isinstance(exc, sync.Blocked) else type(exc).__name__)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
