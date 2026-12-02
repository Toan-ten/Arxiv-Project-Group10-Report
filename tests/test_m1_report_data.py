"""Kiểm tra tập nền và tính nhất quán giữa các artifact hiển thị M1."""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'report_book' / 'data'


def read_json(name):
    return json.loads((DATA / name).read_text())


def read_csv(name):
    with (DATA / name).open() as stream:
        return list(csv.DictReader(stream))


def test_provisional_scope_keeps_exclusions_separate_from_assignment():
    summary = read_json('m1_summary.json')
    member = summary['members']['24120010']
    assert member['status'] == 'PROVISIONAL' and not member['is_official']
    assert member['provenance']['runtime'].startswith('54e13ad')
    assert set(member['excluded_ids']) == {'2508.08121', '2508.11805', '2508.12308'}
    assert member['evaluated_positions'] + len(member['excluded_ids']) == member['assigned_positions']
    for metric, denominator in [('crawl_success_assigned', 4997),
                                ('crawl_success_observed_assignment', 4997)]:
        ratio = member['metrics'][metric]
        assert ratio['denominator'] == denominator
        assert ratio['value'] == 100 * ratio['numerator'] / denominator
    for scope, members in [('group', [v for v in summary['members'].values() if v['is_official']]),
                           ('group_provisional', list(summary['members'].values()))]:
        for key in ['papers', 'reference_rows', 'versions', 'crawl_success']:
            assert summary[scope]['counts'][key] == sum(v['counts'][key] for v in members)


def test_distributions_cover_papers_and_versions_in_each_scope():
    summary = read_json('m1_summary.json')
    rows = read_csv('m1_distributions.csv')
    scopes = {**summary['members'], 'GROUP': summary['group'],
              'GROUP_PROVISIONAL': summary['group_provisional']}
    for scope, member in scopes.items():
        for metric, key in [('versions_per_paper', 'papers'), ('version_status', 'versions')]:
            actual = sum(int(r['count']) for r in rows if r['mssv'] == scope and r['metric'] == metric)
            assert actual == member['counts'][key]


def test_benchmark_audit_and_timeline_use_same_sessions_and_max_ram():
    bench = read_json('m1_benchmark.json')
    sessions = bench['sessions']
    audit = read_csv('m1_benchmark_session_audit.csv')
    assert {(s['mssv'], s['session_id']) for s in sessions} == {
        (s['mssv'], s['session_id']) for s in audit}
    for row in read_csv('m1_crawl_timeline.csv'):
        if row['phase'] != 'discovery':
            assert int(row['sessions']) == sum(
                s['mssv'] == row['mssv'] and s['phase'] == row['phase'] for s in sessions)
    for key in ['sampled_peak_rss_bytes', 'sampled_peak_system_ram_bytes']:
        assert bench['group'][key] == max(s[key] for s in sessions if s[key] is not None)
    assert bench['members']['24120010']['status'] == 'INCOMPLETE'
    assert bench['group']['end_to_end_wall_seconds'] is None


def test_published_outputs_hide_local_paths_and_student_numbers():
    for path in DATA.glob('m1_*'):
        assert '/home/' not in path.read_text()
    for name in ['06-statistics', '07-benchmark']:
        notebook = json.loads((ROOT / 'report_book' / 'm1' / f'{name}.ipynb').read_text())
        for cell in notebook['cells']:
            if cell['cell_type'] == 'markdown':
                visible = ''.join(cell['source'])
            else:
                assert cell['execution_count'] is not None
                assert 'remove-input' in cell['metadata'].get('tags', [])
                visible = json.dumps(cell.get('outputs', []), ensure_ascii=False)
                assert all(o['output_type'] != 'error' for o in cell.get('outputs', []))
            assert not re.search(r'24120(?:010|035|232|260)', visible)
            assert '/home/' not in visible
            assert 'S2 thiếu 200 bài' not in visible
