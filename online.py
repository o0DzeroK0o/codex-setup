"""Optional network phase for Setup.cmd. Only used for the current Windows user."""
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib
import urllib.request
import zipfile

GUIDE_REVIEW = 3


def run(*cmd, cwd=None, capture=False, timeout=1800):
    if str(cmd[0]).endswith('.cmd'):
        cmd = (shutil.which(str(cmd[0])) or cmd[0], *cmd[1:])
    result = subprocess.run(list(map(str, cmd)), cwd=cwd, check=True, timeout=timeout,
                            stdout=subprocess.PIPE if capture else None)
    if capture:
        return result.stdout.decode('utf8').strip()


def refresh_path():
    import winreg
    entries = os.environ['PATH'].split(os.pathsep)
    for hive, key in [(winreg.HKEY_CURRENT_USER, 'Environment'),
                      (winreg.HKEY_LOCAL_MACHINE, r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment')]:
        with winreg.OpenKey(hive, key) as reg:
            try:
                values = winreg.QueryValueEx(reg, 'Path')[0]
            except FileNotFoundError:
                continue
            for entry in os.path.expandvars(values).split(os.pathsep):
                if entry and entry not in entries:
                    entries.append(entry)
    entries.extend([str(Path(os.environ['APPDATA']) / 'npm'),
                    str(Path(os.environ['LOCALAPPDATA']) / 'Microsoft/WinGet/Links')])
    os.environ['PATH'] = os.pathsep.join(dict.fromkeys(entries))


def winget(package, source='winget'):
    run('winget.exe', 'install', '--id', package, '--source', source, '--exact', '--silent',
        '--accept-package-agreements', '--accept-source-agreements')
    refresh_path()


def ensure(tool, package):
    if not shutil.which(tool):
        winget(package)
    if not shutil.which(tool):
        raise ValueError('Missing after installation: ' + tool)
    run(tool, '--version' if tool != 'ffmpeg.exe' else '-version', capture=True, timeout=30)


def desktop():
    def present():
        return bool(run('powershell.exe', '-NoProfile', '-NonInteractive', '-Command',
                        '(Get-AppxPackage -Name OpenAI.Codex).PackageFullName', capture=True, timeout=40))
    if not present():
        winget('9PLM9XGG6VKS', 'msstore')
    if not present():
        raise ValueError('Check Codex in Microsoft Store')


def cli(version):
    if not shutil.which('codex.cmd') and not shutil.which('codex.exe'):
        run('npm.cmd', 'install', '--global', '--no-fund', '--no-audit', '@openai/codex@' + version)
        refresh_path()
    run(codex(), '--version', timeout=30)


def codex():
    cmd = shutil.which('codex.cmd') or shutil.which('codex.exe')
    if not cmd:
        raise ValueError('Codex CLI missing')
    return cmd


def plugin(root, name, meta):
    cfg = tomllib.loads((root / 'config.toml').read_text('utf-8-sig'))
    old = cfg.get('marketplaces', {}).get(name)
    key = name + '@' + name
    if old and old.get('source', '').lower().rstrip('/').removesuffix('.git') != meta['source'].lower().removesuffix('.git'):
        raise ValueError('Different marketplace already configured: ' + name)
    if cfg.get('plugins', {}).get(key, {}).get('enabled') is False:
        print('Kept disabled plugin:', key)
        return
    if not old:
        run(codex(), 'plugin', 'marketplace', 'add', meta['source'], '--ref', meta['ref'], timeout=600)
    cache = root / 'plugins/cache' / name / name / meta['version']
    if not cache.is_dir() or key not in cfg.get('plugins', {}):
        run(codex(), 'plugin', 'add', key, timeout=600)
    cfg = tomllib.loads((root / 'config.toml').read_text('utf-8-sig'))
    if not cache.is_dir() or not cfg.get('plugins', {}).get(key, {}).get('enabled'):
        raise ValueError('Check plugin registration: ' + key + ' ' + meta['version'])


def browser(root):
    os.environ['PUPPETEER_CHROME_HEADLESS_SHELL_SKIP_DOWNLOAD'] = 'true'
    package = root / 'tools/puppeteer'
    script = package / 'node_modules/chrome-devtools-mcp/build/src/bin/chrome-devtools-mcp.js'
    if not script.is_file() or not (package / 'node_modules/puppeteer/package.json').is_file():
        run('npm.cmd', 'ci', '--no-fund', '--no-audit', '--ignore-scripts', cwd=package)
    node = shutil.which('node.exe')
    if not node or not script.is_file():
        raise ValueError('Missing Chrome DevTools MCP')
    command = "Promise.resolve(require('puppeteer').executablePath()).then(p=>console.log(p))"
    chrome = Path(run(node, '-e', command, cwd=package, capture=True))
    if not chrome.is_file():
        run(node, 'node_modules/puppeteer/install.mjs', cwd=package)
        chrome = Path(run(node, '-e', command, cwd=package, capture=True))
    if not chrome.is_file():
        raise ValueError('Missing Puppeteer browser')
    return dict(command=node, args=[str(script), '--executablePath', str(chrome), '--headless', '--isolated',
                                   '--no-usage-statistics', '--no-performance-crux'],
                env={'CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS': '1'})


def deskdive(info):
    exe = Path(os.environ['LOCALAPPDATA']) / 'DeskDive/bin/deskdive.exe'
    if not exe.is_file():
        zipname = 'deskdive-x86_64-pc-windows-msvc.zip'
        url = f"https://github.com/lymvista/DeskDive/releases/download/v{info['deskdive']}/{zipname}"
        with urllib.request.urlopen(url, timeout=120) as response:
            with zipfile.ZipFile(BytesIO(response.read(64 * 1024**2))) as package:
                names = [n for n in package.namelist() if Path(n).name == 'deskdive.exe']
                if len(names) != 1:
                    raise ValueError('DeskDive archive has unexpected contents')
                data = package.read(names[0])
        if sha256(data).hexdigest() != info['deskdive_exe_sha256']:
            raise ValueError('SHA256 mismatch: deskdive.exe')
        exe.parent.mkdir(parents=True, exist_ok=True)
        with exe.open('xb') as handle:
            handle.write(data)
    run(exe, '--version', timeout=30)
    return dict(command=str(exe), args=['mcp'])


def runtime(root, name):
    venv = root / 'runtimes' / name / 'venv'
    python = venv / 'Scripts/python.exe'
    skill = root / 'skills' / name
    if not python.is_file():
        run(sys.executable, '-I', '-m', 'venv', venv)
    run(python, '-I', '-m', 'pip', 'install', '--only-binary=:all:', '--disable-pip-version-check',
        '-r', skill / 'assets/requirements.txt')
    run(python, '-I', '-m', 'pip', 'check')
    if name == 'local-decisions':
        run(sys.executable, '-I', '-B', skill / 'scripts/model_files.py', '--fetch')
        run(python, '-I', '-B', '-c', 'import laya, torch')
    else:
        run(python, '-I', '-B', '-c', 'from playwright.sync_api import sync_playwright')


def setup(home, info, safe_path, merge_config, commit):
    root = home / '.codex'
    os.environ['CODEX_HOME'] = str(root)
    os.environ['GIT_TERMINAL_PROMPT'] = '0'
    os.environ['GCM_INTERACTIVE'] = 'never'
    refresh_path()
    issues = []

    def step(label, operation, *args):
        print('\n>>', label, flush=True)
        try:
            return operation(*args)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError, zipfile.BadZipFile) as err:
            issues.append(label)
            print('INCOMPLETE:', label, err, flush=True)

    def register(name, params):
        path = safe_path(home, '.codex/config.toml')
        old = path.read_bytes()
        changed = merge_config(old, {'mcp_servers': {name: params}})
        if changed != old:
            commit(home, [(path, old, changed)])
        installed = tomllib.loads(path.read_text('utf-8-sig'))['mcp_servers'][name]
        if installed.get('command') != params['command'] or installed.get('args') != params['args']:
            raise ValueError('Kept existing MCP settings: ' + name)

    step('Git', ensure, 'git.exe', 'Git.Git')
    step('Node.js', ensure, 'node.exe', 'OpenJS.NodeJS.LTS')
    step('Codex CLI', cli, info['cli'])
    step('Codex desktop', desktop)
    step('FFmpeg', ensure, 'ffmpeg.exe', 'Gyan.FFmpeg')
    step('uv', ensure, 'uv.exe', 'astral-sh.uv')
    step('project-workflow', run, sys.executable, '-m', 'pip', 'install',
         '--only-binary=:all:', '-r', root / 'project-workflow/requirements.txt')
    step('Check project-workflow', run, sys.executable, '-B', '-c', 'import markdown_it')
    for name, meta in info['marketplaces'].items():
        step(name, plugin, root, name, meta)
    for name, builder, arg in [('deskdive', deskdive, info), ('chrome-devtools', browser, root)]:
        config = step(name, builder, arg)
        if config:
            step('MCP ' + name, register, name, config)
    files = info['files']
    for name in ('web-api-check', 'local-decisions'):
        needed = ['SKILL.md', 'assets/requirements.txt']
        if name == 'local-decisions':
            needed.append('scripts/model_files.py')
        if all(f'codex/skills/{name}/{path}' in files for path in needed):
            step(name, runtime, root, name)
    checks = ['SKILL.md', 'scripts/check_install.py', 'scripts/check_guides.py', 'scripts/check_routes.py']
    if all('codex/skills/lauren-verify/' + path in files for path in checks):
        print('\n>> Validate guides', flush=True)
        try:
            run(sys.executable, '-I', '-B', root / 'skills/lauren-verify/scripts/check_install.py')
        except subprocess.CalledProcessError as exc:
            if exc.returncode == 1 and not issues:
                print('GUIDE REVIEW. Check references in AGENTS.md after removing skills.')
                return GUIDE_REVIEW
            issues.append('Validate guides')
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            print('INCOMPLETE: Validate guides', exc)
            issues.append('Validate guides')
    if issues:
        print('\nFiles restored. Retry Setup.cmd after resolving:', ', '.join(issues))
        return 2
    print('\nSETUP OK. Restart Codex and sign in. Review plugin permissions in Codex.')
    return 0
