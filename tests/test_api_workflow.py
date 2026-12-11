"""Live HTTP regression tests for policy evidence and safe result classification."""
import json
from pathlib import Path
import shutil

from local_agent.api_workflow import scan_api, result_code

ROOT = Path(__file__).resolve().parents[1]


def test_live_violation_fix_and_frozen_replay(tmp_path):
    report = scan_api(ROOT / 'examples/store_api', tmp_path / 'faulty', ROOT / 'examples/store_api_fixed')
    assert report['baseline']['exit_code'] == 0
    assert not report['setup_gaps']
    check = report['checks'][0]
    assert check['status'] == 'CONFIRMED_POLICY_VIOLATION'
    assert all(run['owner_control_passed'] and run['other_status'] == 200 and not run['schema_errors'] for run in check['runs'])
    assert check['source_locations']
    assert check['fix_confirmed'] and check['fixed_source_unchanged']
    assert report['source_unchanged']
    contracts = [c for c in report['checks'] if c['route'] == '/catalog']
    assert contracts[0]['status'] == 'CONFIRMED_CONTRACT_VIOLATION'
    assert contracts[0]['fix_confirmed']
    assert report['coverage']['case_counts']['invalid_input'] >= 3
    assert all(c['status'] == 'PASS' for c in report['checks'] if c['check'] == 'invalid_input')
    serialized = json.dumps(report)
    assert 'demo-mia' not in serialized and 'demo-leo' not in serialized
    assert '[REDACTED]' in serialized
    fixed = scan_api(ROOT / 'examples/store_api_fixed', tmp_path / 'fixed', frozen=tmp_path / 'faulty/test_plan.json')
    assert result_code(fixed) == 0
    assert fixed['checks'][0]['status'] == 'PASS'


def test_renamed_routes_and_schema_are_discovered(tmp_path):
    repo = tmp_path / 'other_api'
    shutil.copytree(ROOT / 'examples/store_api', repo)
    for file in ('server.py', 'openapi.json', 'api-agent.json'):
        path = repo / file
        text = path.read_text(encoding='utf-8-sig').replace('/purchases', '/records').replace('Purchase', 'Record').replace('purchase_id}', 'record_id}')
        path.write_text(text, encoding='utf-8')
    report = scan_api(repo, tmp_path / 'other_result')
    assert not report['setup_gaps']
    assert report['checks'][0]['route'] == '/records/{record_id}'
    assert report['checks'][0]['status'] == 'CONFIRMED_POLICY_VIOLATION'


def test_bad_accounts_are_setup_gap(tmp_path):
    repo = tmp_path / 'bad_accounts'
    shutil.copytree(ROOT / 'examples/store_api', repo)
    config_path = repo / 'api-agent.json'
    config = json.loads(config_path.read_text())
    config['accounts'][1]['password'] = 'wrong'
    config_path.write_text(json.dumps(config))
    report = scan_api(repo, tmp_path / 'bad_result')
    assert report['setup_gaps']
    assert not any(c['check'] == 'Object ownership' for c in report['checks'])
    assert not any(c['status'] == 'CONFIRMED_POLICY_VIOLATION' for c in report['checks'])
    assert result_code(report) == 2


def test_repository_inspection_detects_framework_and_routes(tmp_path):
    from local_agent.api_support import inspect_repository
    (tmp_path / 'main.py').write_text('from fastapi import FastAPI\napp = FastAPI()\n@app.get("/things")\ndef things(): return []\n')
    result = inspect_repository(tmp_path)
    assert result['frameworks'] == ['fastapi']
    assert result['route_candidates'][0]['path'] == '/things'
    assert result['suggested_config']['start'][3] == 'main:app'


def test_validator_reports_supported_violations_and_unknown_keywords():
    from local_agent.api_support import validate, unsupported
    schema = {'type': 'object', 'required': ['price'], 'properties': {'price': {'type':'integer', 'minimum':1}}}
    assert validate({'price':0}, schema, {})
    assert validate({'price':True}, schema, {})
    assert not validate({'price':1}, schema, {})
    assert unsupported({'type':'string','format':'email'}, {}) == ['format']


def test_invalid_input_server_error_is_a_contract_violation(tmp_path):
    from local_agent.api_support import discover_protocol
    repo = tmp_path / 'validation_fault'
    shutil.copytree(ROOT / 'examples/store_api_fixed', repo)
    server = repo / 'server.py'
    server.write_text(server.read_text(encoding='utf-8').replace('def create_purchase(user, body):', 'def create_purchase(user, body):\n    if "item" not in body:\n        return 500, {"error": "internal validation failure"}'), encoding='utf-8')
    config = json.loads((repo / 'api-agent.json').read_text())
    spec = json.loads((repo / 'openapi.json').read_text())
    case = next(c for c in discover_protocol(spec, config) if c.get('mutation') == 'missing item')
    frozen = tmp_path / 'saved_case.json'
    frozen.write_text(json.dumps([case]))
    report = scan_api(repo, tmp_path / 'invalid_result', frozen=frozen)
    assert not report['setup_gaps']
    assert report['checks'][0]['status'] == 'CONFIRMED_CONTRACT_VIOLATION'
    assert all(r['signature']['status'] == 500 for r in report['checks'][0]['runs'])


def test_inspection_detects_demo_stdlib_entry():
    from local_agent.api_support import inspect_repository
    inventory = inspect_repository(ROOT / 'examples/store_api')
    assert inventory['frameworks'] == ['stdlib-http']
    assert any(r['path'] == '/catalog' for r in inventory['route_candidates'])
    assert inventory['suggested_config']['start'][1] == 'server.py'
