"""Interactive workflow checks, including real HTTP execution without opening windows."""
import json
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

import pytest
from local_agent import demo_menu


def test_menu_complete_demo_and_saved_replay(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(demo_menu, 'ROOT', tmp_path)
    selections = iter(['1', '7', '0'])
    monkeypatch.setattr('builtins.input', lambda prompt: next(selections))
    assert demo_menu.run_menu() == 0
    output = capsys.readouterr().out
    assert 'Supplied fix: VERIFIED' in output
    assert 'All attempted saved checks passed.' in output
    directories = list((tmp_path / 'reports').glob('presentation_*'))
    assert len(directories) == 1
    report = json.loads((directories[0] / 'api_report.json').read_text())
    assert sum(c['status'].startswith('CONFIRMED_') for c in report['checks']) == 2
    replay = json.loads((directories[0] / 'fixed_replay/api_report.json').read_text())
    assert not replay['setup_gaps']
    assert all(c['status'] == 'PASS' for c in replay['checks'])
    assert (directories[0] / 'results.html').exists()


def test_menu_browser_server_stops_on_exit(monkeypatch):
    selections = iter(['2', '0'])
    monkeypatch.setattr('builtins.input', lambda prompt: next(selections))
    urls = []
    def open_browser(url):
        urls.append(url)
        with urlopen(url + '/health', timeout=3) as response:
            assert response.status == 200
        return True
    monkeypatch.setattr(demo_menu.webbrowser, 'open', open_browser)
    assert demo_menu.run_menu() == 0
    assert len(urls) == 1
    with pytest.raises((URLError, OSError)):
        urlopen(urls[0] + '/health', timeout=1)


def test_html_report_escapes_target_data(tmp_path):
    report = {'repository':'<script>alert(1)</script>', 'baseline':{}, 'checks':[], 'setup_gaps':[], 'source_unchanged':True, 'limitations':['<unsafe>']}
    html = demo_menu.html_report(report, tmp_path).read_text()
    assert '<script>' not in html
    assert '&lt;script&gt;' in html
