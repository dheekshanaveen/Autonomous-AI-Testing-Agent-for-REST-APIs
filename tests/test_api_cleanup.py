"""Regression coverage for Windows cleanup and honest case accounting."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.error import URLError
from urllib.request import urlopen

import pytest
from local_agent import api_workflow as api

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / 'examples/store_api'


def test_cleanup_lock_preserves_result_and_reports_warning(monkeypatch):
    config = json.loads((REPO / 'api-agent.json').read_text())
    spec = json.loads((REPO / 'openapi.json').read_text())
    case = api.discover(spec, config)[0]
    real_service = api.Service
    retained = []
    class LockedCleanup(real_service):
        def __enter__(self):
            result = super().__enter__()
            original = self.tmp.cleanup
            retained.append(original)
            def locked():
                raise PermissionError(32, 'simulated temporary file lock')
            self.tmp.cleanup = locked
            return result
    monkeypatch.setattr(api, 'Service', LockedCleanup)
    warnings = []
    try:
        result = api.run_case(REPO, config, case, warnings)
        assert result['outcome'] == 'VIOLATION'
        assert any('results are preserved' in message.lower() for message in warnings)
    finally:
        for cleanup in retained:
            cleanup()


def test_blocked_case_stays_in_result_count(tmp_path, monkeypatch):
    config = json.loads((REPO / 'api-agent.json').read_text())
    spec = json.loads((REPO / 'openapi.json').read_text())
    cases = api.discover(spec, config)[:2]
    frozen = tmp_path / 'plan.json'
    frozen.write_text(json.dumps(cases))
    def run(repo, config, case, cleanup_warnings=None):
        if case['kind'] == 'ownership':
            raise api.SetupGap('test execution blocked')
        return {'outcome': 'PASS', 'signature': {'status':201, 'errors':[]}, 'evidence':[]}
    monkeypatch.setattr(api, 'run_case', run)
    report = api.scan_api(REPO, tmp_path / 'report', frozen=frozen)
    assert report['cases_generated'] == len(report['checks']) == 2
    assert report['cases_completed'] == 1
    assert report['cases_blocked'] == 1
    assert report['checks'][0]['status'] == 'SETUP_GAP'
    assert api.result_code(report) == 2


def test_catalog_source_does_not_include_unrelated_purchase_function():
    catalog = api.source_locations(REPO, '/catalog')
    assert any('do_GET' in location for location in catalog)
    assert not any('read_purchase' in location for location in catalog)
    assert any('read_purchase' in location for location in api.source_locations(REPO, '/purchases/{purchase_id}'))


@pytest.mark.skipif(os.name != 'nt', reason='Windows process tree cleanup regression')
def test_windows_launcher_child_stops_and_releases_files(tmp_path):
    repo = tmp_path / 'repo'
    shutil.copytree(REPO, repo)
    (repo / 'launcher.py').write_text('import subprocess, sys\np = subprocess.Popen([sys.executable, "server.py", "--port", sys.argv[1]])\nopen("child.pid", "w").write(str(p.pid))\np.wait()\n')
    config = json.loads((repo / 'api-agent.json').read_text())
    config['start'] = ['{python}', 'launcher.py', '{port}']
    child_pid = None
    try:
        with api.Service(repo, config) as service:
            base = service.base
            child_pid = int((service.copy / 'child.pid').read_text())
            temp = service.copy.parent
        assert not temp.exists()
        with pytest.raises((URLError, OSError)):
            urlopen(base + '/health', timeout=1)
    finally:
        if child_pid:
            subprocess.run(['taskkill', '/PID', str(child_pid), '/T', '/F'], capture_output=True)
