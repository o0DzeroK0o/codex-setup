"""Optional network phase for Setup.cmd. Only used for the current Windows user."""
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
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
    try:
        run('winget.exe', 'install', '--id', package, '--source', source, '--exact', '--silent',
            '--accept-package-agreements', '--accept-source-agreements', '--disable-interactivity')
    except subprocess.CalledProcessError as exc:
        # No applicable update / installed version is already newer. Still probe the tool below.
        if (exc.returncode & 0xffffffff) not in (0x8A15002B, 0x8A15004F):
            raise
    refresh_path()


def ensure(tool, package):
    if tool != 'git.exe' or not shutil.which(tool):
        winget(package)
    if not shutil.which(tool):
        raise ValueError('Missing after installation: ' + tool)
    run(tool, '--version' if tool != 'ffmpeg.exe' else '-version', capture=True, timeout=30)


def desktop():
    def present():
        return bool(run('powershell.exe', '-NoProfile', '-NonInteractive', '-Command',
                        '(Get-AppxPackage -Name OpenAI.Codex).PackageFullName', capture=True, timeout=40))
    winget('9PLM9XGG6VKS', 'msstore')
    if not present():
        raise ValueError('Check Codex in Microsoft Store')


def cli():
    run('npm.cmd', 'install', '--global', '--no-fund', '--no-audit', '--prefer-online', '@openai/codex@latest')
    refresh_path()
    run(codex(), '--version', timeout=30)


def codex():
    cmd = shutil.which('codex.cmd') or shutil.which('codex.exe')
    if not cmd:
        raise ValueError('Codex CLI missing')
    return cmd


def plugin_release(name, source):
    tags = run('git.exe', 'ls-remote', '--tags', source, capture=True, timeout=90)
    prefix = {'ecc': 'v', 'rea': 'rea-agents-'}[name]
    pattern = r'([a-f0-9]{40})\s+refs/tags/' + prefix + r'(\d+\.\d+\.\d+)(\^\{\})?'
    versions = []
    for line in tags.splitlines():
        match = re.fullmatch(pattern, line)
        if match:
            versions.append((tuple(map(int, match[2].split('.'))), bool(match[3]), match[2], match[1]))
    if not versions:
        raise ValueError('No stable release for ' + name)
    return max(versions)[2:]


def plugin(root, name, meta):
    cfg = tomllib.loads((root / 'config.toml').read_text('utf-8-sig'))
    old = cfg.get('marketplaces', {}).get(name)
    key = name + '@' + name
    if old and old.get('source', '').lower().rstrip('/').removesuffix('.git') != meta['source'].lower().removesuffix('.git'):
        raise ValueError('Different marketplace already configured: ' + name)
    if cfg.get('plugins', {}).get(key, {}).get('enabled') is False:
        print('Kept disabled plugin:', key)
        return
    version, ref = plugin_release(name, meta['source'])
    cache = root / 'plugins/cache' / name / name / version
    refresh = not old or old.get('ref') != ref
    if refresh:
        run(codex(), 'plugin', 'marketplace', 'add', meta['source'], '--ref', ref, timeout=1200)
    if refresh or not cache.is_dir() or key not in cfg.get('plugins', {}):
        run(codex(), 'plugin', 'add', key, timeout=1200)
    cfg = tomllib.loads((root / 'config.toml').read_text('utf-8-sig'))
    if (not cache.is_dir() or not cfg.get('plugins', {}).get(key, {}).get('enabled')
            or cfg.get('marketplaces', {}).get(name, {}).get('ref') != ref):
        raise ValueError('Check plugin registration: ' + key + ' ' + version)


def browser(root, upgrade=False):
    os.environ['PUPPETEER_CHROME_HEADLESS_SHELL_SKIP_DOWNLOAD'] = 'true'
    package = root / 'tools/puppeteer'
    module = package / 'node_modules/chrome-devtools-mcp'
    if upgrade:
        run('npm.cmd', 'install', '--prefer-online', '--no-save', '--package-lock=false',
            '--no-fund', '--no-audit', '--ignore-scripts', 'puppeteer@latest',
            'chrome-devtools-mcp@latest', cwd=package)
    elif not module.is_dir() or not (package / 'node_modules/puppeteer/package.json').is_file():
        run('npm.cmd', 'ci', '--no-fund', '--no-audit', '--ignore-scripts', cwd=package)
    script = module / 'build/src/bin/chrome-devtools-mcp.js'
    if (module / 'package.json').is_file():
        entry = json.loads((module / 'package.json').read_bytes())['bin']
        script = (module / (entry if isinstance(entry, str) else entry['chrome-devtools-mcp'])).resolve()
        if not script.is_relative_to(module.resolve()):
            raise ValueError('Unexpected MCP executable path')
    node = shutil.which('node.exe')
    if not node or not script.is_file():
        raise ValueError('Missing Chrome DevTools MCP')
    command = "import('puppeteer').then(async m=>console.log(await m.default.executablePath()))"
    chrome = Path(run(node, '-e', command, cwd=package, capture=True))
    if not chrome.is_file():
        run(node, 'node_modules/puppeteer/install.mjs', cwd=package)
        chrome = Path(run(node, '-e', command, cwd=package, capture=True))
    if not chrome.is_file():
        raise ValueError('Missing Puppeteer browser')
    return dict(command=node, args=[str(script), '--executablePath', str(chrome), '--headless', '--isolated',
                                   '--no-usage-statistics', '--no-performance-crux'],
                env={'CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS': '1'})


def refresh_browser_config(original, root, params):
    """Refresh generated browser paths only. Verify all other parsed settings are unchanged."""
    text = original.decode('utf-8-sig')
    config = tomllib.loads(text)
    server = config.get('mcp_servers', {}).get('chrome-devtools', {})
    old = server.get('args', [])
    new = params['args']
    module = root / 'tools/puppeteer/node_modules/chrome-devtools-mcp'
    if (server.get('command') != params['command'] or old == new or not isinstance(old, list)
            or len(old) != 7 or old[1] != '--executablePath' or old[3:] != new[3:]
            or not Path(old[0]).resolve().is_relative_to(module.resolve())):
        return original
    pattern = r'(?m)^args\s*=\s*\[[^\r\n]*\]'
    for match in re.finditer(pattern, text):
        if tomllib.loads(match[0]).get('args') != old:
            continue
        changed = text[:match.start()] + 'args = ' + json.dumps(new) + text[match.end():]
        server['args'] = new
        if tomllib.loads(changed) == config:
            return changed.encode('utf-8-sig' if original.startswith(b'\xef\xbb\xbf') else 'utf8')
    return original


def deskdive(info):
    from install import atomic
    exe = Path(os.environ['LOCALAPPDATA']) / 'DeskDive/bin/deskdive.exe'
    with urllib.request.urlopen('https://api.github.com/repos/lymvista/DeskDive/releases/latest', timeout=45) as response:
        release = json.loads(response.read(2 * 1024**2))
    tag = release['tag_name']
    name = 'deskdive-x86_64-pc-windows-msvc.zip'
    url = f'https://github.com/lymvista/DeskDive/releases/download/{tag}/{name}'
    assets = [a for a in release['assets'] if a['name'] == name and a['browser_download_url'] == url]
    if (not re.fullmatch(r'v\d+\.\d+\.\d+', tag) or release.get('prerelease') or len(assets) != 1
            or not re.fullmatch(r'sha256:[0-9a-f]{64}', assets[0].get('digest') or '')):
        raise ValueError('Unverified DeskDive release')
    with urllib.request.urlopen(url, timeout=120) as response:
        archive = response.read(64 * 1024**2)
    if 'sha256:' + sha256(archive).hexdigest() != assets[0]['digest']:
        raise ValueError('SHA256 mismatch: DeskDive package')
    with zipfile.ZipFile(BytesIO(archive)) as package:
        names = [n for n in package.infolist() if Path(n.filename).name == 'deskdive.exe']
        if len(names) != 1 or names[0].file_size > 128 * 1024**2:
            raise ValueError('DeskDive archive has unexpected contents')
        data = package.read(names[0])
    if tag == 'v' + info.get('deskdive', '') and sha256(data).hexdigest() != info['deskdive_exe_sha256']:
        raise ValueError('SHA256 mismatch: deskdive.exe')
    if not exe.is_file() or exe.read_bytes() != data:
        atomic(exe, data)
    run(exe, '--version', timeout=30)
    return dict(command=str(exe), args=['mcp'])


def runtime(root, name):
    venv = root / 'runtimes' / name / 'venv'
    python = venv / 'Scripts/python.exe'
    skill = root / 'skills' / name
    if not python.is_file():
        if name == 'local-decisions':
            # The model conversion and its locked wheel set were tested together on 3.12.
            run('uv.exe', 'venv', '--python', '3.12', '--seed', venv)
        else:
            run(sys.executable, '-I', '-m', 'venv', venv)
    requirements = ['-r', skill / 'assets/requirements.txt'] if name == 'local-decisions' else ['playwright']
    run(python, '-I', '-m', 'pip', 'install', '--upgrade', '--only-binary=:all:', '--disable-pip-version-check',
        *requirements)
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
        if name == 'chrome-devtools':
            changed = refresh_browser_config(changed, root, params)
        if changed != old:
            commit(home, [(path, old, changed)])
        installed = tomllib.loads(path.read_text('utf-8-sig'))['mcp_servers'][name]
        if installed.get('command') != params['command'] or installed.get('args') != params['args']:
            raise ValueError('Kept existing MCP settings: ' + name)

    step('Git', ensure, 'git.exe', 'Git.Git')
    step('Node.js', ensure, 'node.exe', 'OpenJS.NodeJS.LTS')
    step('Codex CLI', cli)
    step('Codex desktop', desktop)
    step('FFmpeg', ensure, 'ffmpeg.exe', 'Gyan.FFmpeg')
    step('uv', ensure, 'uv.exe', 'astral-sh.uv')
    step('pip', run, sys.executable, '-I', '-m', 'ensurepip', '--upgrade')
    step('project-workflow', run, sys.executable, '-m', 'pip', 'install', '--upgrade',
         '--only-binary=:all:', 'pip', '-r', root / 'project-workflow/requirements.txt')
    step('Check project-workflow', run, sys.executable, '-B', '-c', 'import markdown_it')
    for name, meta in info['marketplaces'].items():
        step(name, plugin, root, name, meta)
    for name, builder, args in [('deskdive', deskdive, (info,)), ('chrome-devtools', browser, (root, True))]:
        config = step(name, builder, *args)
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
    return 0
