"""Measured evaluation; labels come from a reviewed manifest, never replay alone."""
import argparse
import json
from pathlib import Path
from local_agent.api_workflow import scan_api


def evaluate(manifest_path, output):
    manifest_path, output = Path(manifest_path).resolve(), Path(output).resolve()
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    output.mkdir(parents=True, exist_ok=True)
    rows=[]
    for target in manifest['targets']:
        repo=(manifest_path.parent / target['repository']).resolve()
        fixed=(manifest_path.parent / target['fixed']).resolve() if target.get('fixed') else None
        try:
            result=scan_api(repo,output/target['name'],fixed)
            actual={(c['check'],c['route']) for c in result['checks'] if c['status'].startswith('CONFIRMED_')}
            expected={tuple(v) for v in target.get('reviewed_expected_findings',[])}
            rows.append({'name':target['name'],'provenance':target['provenance'],'setup_gaps':result['setup_gaps'],'baseline_exit_code':result.get('baseline',{}).get('exit_code'),'checks_executed':len(result['checks']),'observed_findings':sorted(actual),'reviewed_expected_findings':sorted(expected),'unexpected_findings':sorted(actual-expected),'missed_known_findings':sorted(expected-actual),'fixes_confirmed':sum(c.get('fix_confirmed') is True for c in result['checks']),'source_unchanged':result['source_unchanged']})
        except Exception as exc:
            rows.append({'name':target['name'],'provenance':target['provenance'],'setup_gaps':[type(exc).__name__+': '+str(exc)]})
    report={'targets':rows,'external_evaluation':manifest.get('external_evaluation'),'limits':['Bundled targets are authored fixtures, not independent projects.','Expected findings are declared ground truth and need human review for new repositories.','No global precision or recall claim follows from these small fixtures.']}
    (output/'evaluation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    lines=['# API evaluation', '', '| Target | Provenance | Checks | Findings | Unexpected | Missed | Fixes |', '| --- | --- | ---: | ---: | ---: | ---: | ---: |']
    for row in rows:
        lines.append('| '+row['name']+' | '+row['provenance']+' | '+str(row.get('checks_executed','blocked'))+' | '+str(len(row.get('observed_findings',[])))+' | '+str(len(row.get('unexpected_findings',[])))+' | '+str(len(row.get('missed_known_findings',[])))+' | '+str(row.get('fixes_confirmed',0))+' |')
    lines += ['', '## Independent evaluation status', '', json.dumps(report['external_evaluation'],indent=2), '', *report['limits']]
    (output/'evaluation.md').write_text('\n'.join(lines),encoding='utf-8')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--manifest',default='evaluation/targets.json')
    parser.add_argument('--output',default='reports/api_evaluation')
    args=parser.parse_args()
    print(json.dumps(evaluate(args.manifest,args.output),indent=2))
