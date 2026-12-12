"""Interactive presentation menu; delegates execution to the same API scanner."""
from contextlib import ExitStack
from datetime import datetime
from html import escape
import json
from pathlib import Path
import webbrowser

from local_agent.api_support import inspect_repository
from local_agent.api_workflow import Service, scan_api

ROOT = Path(__file__).resolve().parents[1]
FAULTY = ROOT / 'examples' / 'store_api'
FIXED = ROOT / 'examples' / 'store_api_fixed'


def show_summary(report, output):
    baseline = report.get('baseline', {})
    issues = [c for c in report['checks'] if c['status'].startswith('CONFIRMED_')]
    passed = sum(c['status'] == 'PASS' for c in report['checks'])
    print('\n' + '=' * 62)
    print('RESULTS')
    print('Application baseline: ' + ('PASSED' if baseline.get('exit_code') == 0 else 'FAILED / NOT RUN'))
    print(f"Cases generated: {report.get('cases_generated', len(report['checks']))} | Completed: {report.get('cases_completed', len(report['checks']))} | Blocked: {report.get('cases_blocked', 0)}")
    print(f"Passed: {passed} | Confirmed findings: {len(issues)}")
    for issue in issues:
        print(f"\nFOUND: {issue['check']} at {issue['route']}")
        print('  ' + issue['policy'])
        if 'fixed_runs' in issue:
            print('  Supplied fix: ' + ('VERIFIED' if issue.get('fix_confirmed') else 'NOT VERIFIED'))
    if not issues and report['checks'] and all(c['status'] == 'PASS' for c in report['checks']):
        print('All attempted saved checks passed.')
    for gap in report['setup_gaps']:
        print('SETUP GAP: ' + gap)
    for warning in report.get('cleanup_warnings', []):
        print('CLEANUP WARNING: ' + warning)
    inconclusive = sum(c['status'] == 'INCONCLUSIVE' for c in report['checks'])
    if inconclusive:
        print(f'Inconclusive cases: {inconclusive}')
    print('Original source unchanged: ' + str(report['source_unchanged']))
    print('Reports: ' + str(output))
    print('=' * 62)


def html_report(report, output):
    """Render saved evidence as escaped, readable HTML for presentation."""
    def text(value):
        return escape(str(value))
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>API test results</title>',
             '<style>body{font:17px system-ui;max-width:1000px;margin:40px auto;padding:0 24px;color:#20382c;background:#f7f6f2}h1{font-size:36px}section{border-top:1px solid #bbb;padding:18px 0}pre{background:#fff;padding:20px;overflow:auto;white-space:pre-wrap}summary{cursor:pointer;padding:12px 0}code{font-size:15px}</style>',
             '<h1>API test results</h1>', '<p>Repository: ' + text(report['repository']) + '</p>',
             '<p>Only attempted checks are assessed. Fixtures and supplied fixes are authored examples.</p>',
             '<p>Baseline exit code: ' + text(report.get('baseline', {}).get('exit_code', 'not run')) + ' (0 means passed). Source unchanged: ' + text(report['source_unchanged']) + '</p>']
    for check in report['checks']:
        parts += ['<section><h2>' + text(check['status']) + ' — ' + text(check['route']) + '</h2>',
                  '<p>' + text(check['policy']) + '</p>', '<p>' + text(check['diagnosis']) + '</p>']
        if 'fixed_runs' in check:
            label = 'VERIFIED' if check.get('fix_confirmed') else ('PASS — no fix needed for this case' if check['status'] == 'PASS' and all(r['outcome'] == 'PASS' for r in check['fixed_runs']) else 'Not verified')
            parts.append('<p>Corrected revision: <strong>' + text(label) + '</strong></p>')
        parts += ['<p>Source candidates: ' + text(', '.join(check['source_locations']) or 'not located') + '</p>',
                  '<details><summary>Original request and response evidence</summary><pre>' + text(json.dumps(check['runs'], indent=2)) + '</pre></details>']
        if check.get('fixed_runs'):
            parts.append('<details><summary>Corrected revision evidence</summary><pre>' + text(json.dumps(check['fixed_runs'], indent=2)) + '</pre></details>')
        parts.append('</section>')
    parts += ['<p>Cases generated: ' + text(report.get('cases_generated', len(report['checks']))) + '; completed: ' + text(report.get('cases_completed', len(report['checks']))) + '; blocked: ' + text(report.get('cases_blocked', 0)) + '</p>', '<h2>Cleanup warnings</h2><pre>' + text(json.dumps(report.get('cleanup_warnings', []), indent=2)) + '</pre>', '<h2>Setup gaps</h2><pre>' + text(json.dumps(report['setup_gaps'], indent=2)) + '</pre>',
              '<details><summary>Inspection and coverage</summary><pre>' + text(json.dumps({'inspection': report.get('inspection'), 'coverage': report.get('coverage')}, indent=2)) + '</pre></details>',
              '<h2>Limits</h2><pre>' + text('\n'.join(report['limitations'])) + '</pre></html>']
    path = output / 'results.html'
    path.write_text('\n'.join(parts), encoding='utf-8')
    return path


def run_menu():
    latest = None
    opened = {}
    with ExitStack() as servers:
        while True:
            print('''
API TESTING AGENT
Authored demo: real HTTP checks against faulty and supplied fixed apps.

  1. Run complete demo: baseline, API checks and fix verification
  2. Open faulty application in browser
  3. Open corrected application in browser
  4. Inspect a repository
  5. Test another API repository
  6. Open latest results in browser
  7. Replay latest saved tests against corrected demo
  8. Clean up / reset demo apps (keep saved reports)
  0. Exit and stop demo servers
''')
            try:
                choice = input('Choose a number: ').strip()
                if choice == '0':
                    print('Stopped demo servers. Goodbye.')
                    return 0
                if choice == '1':
                    output = ROOT / 'reports' / ('presentation_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
                    report = scan_api(FAULTY, output, fixed=FIXED, progress=lambda message: print(message, flush=True))
                    latest = (report, output, True)
                    show_summary(report, output)
                    html_report(report, output)
                    print('Choose 6 to open the evidence report, or 7 to replay the saved cases.')
                elif choice in {'2', '3'}:
                    if choice not in opened:
                        repo = FAULTY if choice == '2' else FIXED
                        config = json.loads((repo / 'api-agent.json').read_text(encoding='utf-8'))
                        service = servers.enter_context(Service(repo, config))
                        opened[choice] = service
                    url = opened[choice].base
                    print(('Faulty' if choice == '2' else 'Corrected') + ' app: ' + url)
                    print('Select Mia -> Sign in -> Create purchase -> View purchase.')
                    print('Then select Leo -> Sign in -> View the same ID. Expected: ' + ('HTTP 200 (privacy bug).' if choice == '2' else 'HTTP 403 (denied).'))
                    print('Create a separate purchase on each app; they use different databases.')
                    if not webbrowser.open(url):
                        print('Open the URL above manually if the browser did not launch.')
                elif choice == '8':
                    services = list(opened.values())
                    servers.close()
                    opened.clear()
                    for service in services:
                        if Path(service.tmp.name).exists():
                            service.__exit__(None, None, None)
                        if Path(service.tmp.name).exists():
                            print('Still locked; retained temporary folder: ' + service.tmp.name)
                    print('Demo servers stopped and temporary app data cleaned where unlocked.')
                    print('Saved reports and source repositories are preserved.')
                    print('Choose 2 or 3 to open a fresh app. Old app tabs must be reopened.')
                elif choice == '4':
                    raw = input('Repository path [Enter = demo]: ').strip().strip('"')
                    repo = Path(raw).expanduser().resolve() if raw else FAULTY
                    if not repo.is_dir():
                        print('Folder not found.'); continue
                    result = inspect_repository(repo)
                    print('Repository: ' + str(repo))
                    print('Frameworks: ' + ', '.join(result['frameworks']))
                    for route in result['route_candidates']:
                        print(f"  {route['method']} {route['path']}  ({route['file']}:{route['line']})")
                    print('Suggested launch: ' + ' '.join(result['suggested_config'].get('start', [])))
                    print('Inspection provides hints; credentials and ownership rules need configuration.')
                elif choice == '5':
                    raw = input('Local API repository path: ').strip().strip('"')
                    if not raw:
                        print('Enter a repository folder.'); continue
                    repo = Path(raw).expanduser().resolve()
                    if not repo.is_dir():
                        print('Folder not found.'); continue
                    config = input('External config path [Enter = project api-agent.json / inferred setup]: ').strip().strip('"')
                    fixed = input('Corrected revision path [Enter = skip fix verification]: ').strip().strip('"')
                    output = ROOT / 'reports' / ('repository_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
                    print('Running configured commands from this trusted local project.')
                    report = scan_api(repo, output, fixed=fixed or None, config_file=config or None, progress=lambda message: print(message, flush=True))
                    latest = (report, output, False)
                    show_summary(report, output)
                    html_report(report, output)
                elif choice == '6':
                    if latest is None:
                        print('Run option 1 or 5 first.'); continue
                    report, output, _ = latest
                    path = html_report(report, output)
                    print('Report: ' + str(path))
                    webbrowser.open(path.as_uri())
                elif choice == '7':
                    if latest is None or not latest[2]:
                        print('Run the complete demo (option 1) first.'); continue
                    _, previous_output, _ = latest
                    output = previous_output / 'fixed_replay'
                    plan = previous_output / 'test_plan.json'
                    if not plan.exists():
                        print('No test plan was generated; resolve the earlier setup gap first.'); continue
                    report = scan_api(FIXED, output, frozen=plan, progress=lambda message: print(message, flush=True))
                    show_summary(report, output)
                    html_report(report, output)
                    # Keep the original faulty/fixed report as the main presentation report.
                    print('Fixed replay report: ' + str(output / 'results.html'))
                else:
                    print('Choose one of the numbers shown above.')
            except EOFError:
                return 0
            except KeyboardInterrupt:
                print('\nStopped. Cleaning up demo servers.')
                return 130
            except Exception as exc:
                print(f'Could not finish this action: {type(exc).__name__}: {exc}')
                print('Resolve the setup issue and choose an action again.')
