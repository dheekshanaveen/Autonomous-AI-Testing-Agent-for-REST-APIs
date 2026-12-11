"""API workflow testing for trusted local projects; standard library runtime.

Executes configured commands in disposable copies. This is filesystem hygiene,
not an operating system sandbox. Only run projects you trust in this mode.
"""
import argparse
import copy
import re
import ast
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

try:
    from .api_support import inspect_repository, discover_protocol, coverage_summary, run_protocol, validate
except ImportError:
    from api_support import inspect_repository, discover_protocol, coverage_summary, run_protocol, validate


class SetupGap(Exception):
    pass


def redact(value):
    if isinstance(value, dict):
        return {k: ('[REDACTED]' if any(s in k.lower() for s in ('token', 'password', 'secret', 'authorization')) else redact(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v) for v in value]
    return value


def manifest(root):
    ignored = {'.git', '.venv', 'venv', '__pycache__', '.pytest_cache', 'node_modules'}
    result = {}
    for directory, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ignored]
        for name in files:
            p = Path(directory) / name
            result[p.relative_to(root).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def request(base, method, path, body=None, token=None):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    req = Request(base + path, data=json.dumps(body).encode() if body is not None else None, headers=headers, method=method)
    try:
        response = urlopen(req, timeout=4)
    except HTTPError as exc:
        response = exc
    with response:
        raw = response.read(1024 * 1024)
        try:
            data = json.loads(raw)
        except (ValueError, UnicodeDecodeError):
            data = raw.decode('utf-8', errors='replace')
        return {'method': method, 'path': path, 'request': redact(body), 'status': response.status, 'body': data}


class Service:
    def __init__(self, repo, config):
        self.repo, self.config = repo, config

    def __enter__(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='api_agent_')
        work = Path(self.tmp.name)
        self.copy = work / 'repo'
        shutil.copytree(self.repo, self.copy, ignore=shutil.ignore_patterns('.git', '.venv', 'venv', 'node_modules', '__pycache__', '.pytest_cache'))
        self.log = (work / 'service.log').open('w+', encoding='utf-8')
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        command = [part.replace('{python}', sys.executable).replace('{port}', str(port)) for part in self.config['start']]
        env = os.environ.copy()
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        try:
            self.proc = subprocess.Popen(command, cwd=self.copy, env=env, stdout=self.log, stderr=self.log)
        except OSError as exc:
            self.log.close()
            self.tmp.cleanup()
            raise SetupGap(f'Cannot launch configured application: {exc}') from exc
        self.base = f'http://127.0.0.1:{port}'
        until = time.monotonic() + 12
        while time.monotonic() < until:
            try:
                if request(self.base, 'GET', self.config.get('health', '/health'))['status'] == 200:
                    return self
            except (OSError, URLError):
                pass
            if self.proc.poll() is not None:
                break
            time.sleep(.1)
        self.__exit__(None, None, None)
        raise SetupGap('Application did not become healthy. Check its launch command and dependencies.')

    def __exit__(self, *args):
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
        self.log.close()
        self.tmp.cleanup()


def resolve(schema, spec):
    if '$ref' in schema:
        node = spec
        for part in schema['$ref'].removeprefix('#/').split('/'):
            node = node[part]
        return node
    return schema


def response_schema(operation, spec):
    for status, value in operation.get('responses', {}).items():
        if str(status).startswith('2'):
            return value.get('content', {}).get('application/json', {}).get('schema', {})
    return {}


def discover(spec, config):
    """Match create/read routes by response schema and collection path, not endpoint names."""
    cases = []
    for rule in config.get('ownership', []):
        schema_ref = '#/components/schemas/' + rule['schema']
        for path, operations in spec['paths'].items():
            create = operations.get('post', {})
            if response_schema(create, spec).get('$ref') != schema_ref:
                continue
            for read_path, reads in spec['paths'].items():
                read = reads.get('get', {})
                if read_path.startswith(path + '/{') and read_path.endswith('}') and response_schema(read, spec).get('$ref') == schema_ref:
                    cases.append({'kind': 'ownership', 'create': path, 'read': read_path, 'payload': rule['create_body'], 'owner_field': rule['owner_field'], 'id_field': rule.get('id_field', 'id'), 'rule': rule['policy'], 'allowed_denials': rule.get('denial_statuses', [403, 404])})
    cases.extend(discover_protocol(spec, config))
    return cases


def schema_errors(data, schema, spec, path='$'):
    return validate(data, schema, spec, path)


def run_case(repo, config, case):
    if case['kind'] == 'ownership':
        return run_ownership_case(repo, config, case)
    return run_protocol(repo, config, case, Service, request, SetupGap, redact)


def run_ownership_case(repo, config, case):
    evidence = []
    if len(config.get('accounts', [])) < 2:
        raise SetupGap('Two test accounts must be configured')
    with Service(repo, config) as service:
        tokens, identities = [], []
        for account in config['accounts'][:2]:
            auth = request(service.base, 'POST', config['auth']['path'], account)
            evidence.append(redact(auth))
            if auth['status'] != 200 or not isinstance(auth['body'], dict):
                raise SetupGap('Test account could not authenticate')
            tokens.append(auth['body'][config['auth']['token_field']])
            identities.append(auth['body'][config['auth']['identity_field']])
        if len(set(identities)) != 2:
            raise SetupGap('Ownership test requires two distinct identities')
        created = request(service.base, 'POST', case['create'], case['payload'], tokens[0])
        evidence.append(redact(created))
        if created['status'] not in (200, 201) or not isinstance(created['body'], dict):
            raise SetupGap('Could not create a test resource')
        obj = created['body']
        if obj.get(case['owner_field']) != identities[0]:
            raise SetupGap('Created resource ownership could not be established')
        import urllib.parse
        path = case['read'].split('{')[0] + urllib.parse.quote(str(obj[case['id_field']]), safe='')
        owner = request(service.base, 'GET', path, token=tokens[0])
        other = request(service.base, 'GET', path, token=tokens[1])
        evidence.extend([redact(owner), redact(other)])
        if owner['status'] != 200 or not isinstance(owner['body'], dict) or owner['body'].get(case['id_field']) != obj[case['id_field']]:
            raise SetupGap('Owner control request failed')
        exposed = (other['status'] == 200 and isinstance(other['body'], dict)
                   and other['body'].get(case['id_field']) == obj[case['id_field']]
                   and other['body'].get(case['owner_field']) == identities[0])
        outcome = 'VIOLATION' if exposed else ('PASS' if other['status'] in case['allowed_denials'] else 'INCONCLUSIVE')
        spec = request(service.base, 'GET', config.get('openapi', '/openapi.json'))['body']
        operation = spec['paths'][case['read']]['get']
        errors = schema_errors(other['body'], response_schema(operation, spec), spec) if other['status'] == 200 else []
        return {'outcome': outcome, 'owner_control_passed': True, 'other_status': other['status'], 'schema_errors': errors, 'evidence': evidence}


def source_locations(repo, route):
    locations = []
    for path in repo.rglob('*.py'):
        if any(part in {'.git', '.venv', 'venv'} for part in path.parts):
            continue
        try:
            tree = ast.parse(path.read_text(encoding='utf-8'))
            functions = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
            matches = []
            for node in functions:
                if any(isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value in {route, route.split('{')[0]} for n in ast.walk(node)):
                    matches.append(node)
                    locations.append(f'{path.relative_to(repo).as_posix()}:{node.lineno} ({node.name})')
            called = {n.func.id for node in matches for n in ast.walk(node) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
            for node in functions:
                if node.name in called:
                    locations.append(f'{path.relative_to(repo).as_posix()}:{node.lineno} ({node.name}; called by route handler)')
        except (OSError, SyntaxError, UnicodeError):
            continue
    return locations


def scan_api(repo, output, fixed=None, frozen=None, config_file=None, progress=None):
    notify = progress or (lambda message: None)
    repo, output = Path(repo).resolve(), Path(output).resolve()
    if output == repo or repo in output.parents:
        raise ValueError('Output must be outside the target repository')
    config_path = Path(config_file).resolve() if config_file else repo / 'api-agent.json'
    if config_path.exists():
        config = json.loads(config_path.read_text(encoding='utf-8-sig'))
    else:
        inspection = inspect_repository(repo)
        config = inspection.get('suggested_config', {})
        if not config.get('start'):
            raise SetupGap('No supported launch command found. Run api-inspect and supply api-agent.json or --config.')
    before = manifest(repo)
    output.mkdir(parents=True, exist_ok=True)
    report = {'schema_version': 1, 'repository': str(repo), 'checks': [], 'setup_gaps': [], 'limitations': ['Trusted local process execution; not an OS security sandbox.', 'Ownership rules and accounts are configured by the developer.', 'Response validator supports a documented subset of JSON Schema; unsupported keywords are reported.', 'This profile does not test every route or prove the repository secure.']}
    report['inspection'] = inspect_repository(repo)
    report['configuration_source'] = str(config_path) if config_path.exists() else 'inferred launch configuration'
    try:
        if config.get('baseline'):
            notify('Running the application baseline tests in a temporary copy...')
            with tempfile.TemporaryDirectory(prefix='api_baseline_') as tmp:
                copy = Path(tmp) / 'repo'
                shutil.copytree(repo, copy, ignore=shutil.ignore_patterns('.git', '.venv', 'venv', '__pycache__'))
                command = [s.replace('{python}', sys.executable) for s in config['baseline']]
                result = subprocess.run(command, cwd=copy, capture_output=True, text=True, timeout=30)
                report['baseline'] = {'command': config['baseline'], 'exit_code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr}
                if result.returncode:
                    report['setup_gaps'].append('Existing baseline tests failed; inspect their output before interpreting generated results')
        if frozen:
            notify('Loading saved test cases; expectations will be reused.')
            cases = json.loads(Path(frozen).read_text(encoding='utf-8'))
        else:
            notify('Starting a temporary API server and discovering its OpenAPI operations...')
            with Service(repo, config) as service:
                response = request(service.base, 'GET', config.get('openapi', '/openapi.json'))
                if response['status'] != 200 or not isinstance(response['body'], dict):
                    raise SetupGap('OpenAPI description unavailable')
                spec = response['body']
                report['endpoints_discovered'] = len(spec.get('paths', {}))
                cases = discover(spec, config)
                report['coverage'] = coverage_summary(spec, cases, config)
        (output / 'test_plan.json').write_text(json.dumps(cases, indent=2), encoding='utf-8')
        shutil.copyfile(Path(__file__), output / 'replay.py')
        shutil.copyfile(Path(__file__).with_name('api_support.py'), output / 'api_support.py')
        notify(f'{len(cases)} cases ready. Each case runs twice in fresh application copies.')
        for index, case in enumerate(cases, 1):
            notify(f'[{index}/{len(cases)}] {case["kind"]}: {case["read"]}')
            try:
                runs = [run_case(repo, config, case) for _ in range(2)]
                outcome = runs[0]['outcome'] if (runs[0]['outcome'], runs[0].get('signature')) == (runs[1]['outcome'], runs[1].get('signature')) else 'INCONCLUSIVE'
                ownership = case['kind'] == 'ownership'
                status = ('CONFIRMED_POLICY_VIOLATION' if ownership else 'CONFIRMED_CONTRACT_VIOLATION') if outcome == 'VIOLATION' else outcome
                finding = {'check': 'Object ownership' if ownership else case['kind'], 'status': status,
                           'policy': case['rule'], 'route': case['read'], 'runs': runs,
                           'source_locations': source_locations(repo, case['read']),
                           'diagnosis': ('A different authenticated user received the owner\'s private resource. Inspect object permission enforcement; this is a likely cause, not a proven code diagnosis.' if ownership else 'Observed behavior conflicts with the saved OpenAPI expectation. Inspect the route and serializer or validator; the specification may also be out of date.') if outcome == 'VIOLATION' else 'No repeatable violation of this saved expectation was established.'}
                if fixed:
                    notify('    Checking the same case against the supplied fixed revision...')
                    fixed_repo = Path(fixed).resolve()
                    fixed_before = manifest(fixed_repo)
                    fixed_runs = [run_case(fixed_repo, config, case) for _ in range(2)]
                    finding['fixed_runs'] = fixed_runs
                    finding['fix_confirmed'] = outcome == 'VIOLATION' and all(r['outcome'] == 'PASS' for r in fixed_runs)
                    finding['fixed_source_unchanged'] = fixed_before == manifest(fixed_repo)
                report['checks'].append(finding)
            except (SetupGap, OSError, KeyError, ValueError) as exc:
                report['setup_gaps'].append(str(exc))
        if not cases:
            report['setup_gaps'].append('No eligible API checks could be generated; inspect coverage and configuration')
    except (SetupGap, OSError, KeyError, ValueError, subprocess.TimeoutExpired) as exc:
        report['setup_gaps'].append(str(exc))
    notify('Checking source integrity and writing reports...')
    report['source_unchanged'] = before == manifest(repo)
    report['replay_command'] = f'"{sys.executable}" "{output / "replay.py"}" --repo "{repo}" --plan "{output / "test_plan.json"}" --output "{output.parent / (output.name + "_replay")}"'
    (output / 'api_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    lines = ['# API workflow report', '', f'Repository: {repo}', f'Existing tests: {report.get("baseline", {}).get("exit_code", "not run")} (0 = passed)', f'Source unchanged: {report["source_unchanged"]}', '']
    for check in report['checks']:
        lines += [f'## {check["status"]}: {check["route"]}', '', check['policy'], '', check['diagnosis'], '', 'Likely source references: ' + ', '.join(check['source_locations']), f'Fix confirmed: {check.get("fix_confirmed", "not requested")}', '', '```json', json.dumps(check['runs'], indent=2), '```', '']
    lines += ['## Inspection and coverage', '', '```json', json.dumps({'inspection': report.get('inspection'), 'coverage': report.get('coverage')}, indent=2), '```', '']
    for check in report['checks']:
        if check.get('fixed_runs'):
            lines += ['## Fixed revision evidence: ' + check['route'], '', '```json', json.dumps(check['fixed_runs'], indent=2), '```', '']
    lines += ['## Replay', '', '```', report['replay_command'], '```', '', '## Setup gaps', *report['setup_gaps'], '', '## Coverage limits', *report['limitations']]
    (output / 'api_report.md').write_text('\n'.join(lines), encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description='Test configured API ownership policies in disposable copies')
    parser.add_argument('--repo', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--fixed')
    parser.add_argument('--plan')
    parser.add_argument('--config')
    args = parser.parse_args()
    report = scan_api(args.repo, args.output, args.fixed, args.plan, args.config)
    print(json.dumps({k: v for k, v in report.items() if k not in {'checks'}}, indent=2))
    for item in report['checks']:
        print(item['route'], item['status'], 'fix:', item.get('fix_confirmed', 'not requested'))
    return result_code(report)


def result_code(report):
    if report['setup_gaps'] or not report['source_unchanged'] or any(c['status'] == 'INCONCLUSIVE' for c in report['checks']):
        return 2
    return 1 if any(c['status'].startswith('CONFIRMED_') for c in report['checks']) else 0


if __name__ == '__main__':
    sys.exit(main())
