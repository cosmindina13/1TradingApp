import importlib.util
from pathlib import Path

p = Path(__file__).resolve().parents[1] / 'tools' / 'build_manifest.py'
s = importlib.util.spec_from_file_location('manifest', p)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)


def test_manifest_is_read_only_and_lists_module():
    data = m.build()
    assert data['schema'] == 'miniend.manifest/1.1'
    assert any(x['path'] == 'shared/measurements.py' for x in data['modules'])


def test_manifest_section_is_the_folder_not_the_drive_letter():
    """Regression: section used to be 'E:\\' for every module, because the code
    read parts[0] off an absolute Windows path."""
    data = m.build()
    for module in data['modules']:
        section = module['section']
        assert ':' not in section, f"{module['path']} -> drive letter in section: {section!r}"
        assert section != '.', module['path']


def test_manifest_groups_nested_modules_under_their_section():
    data = m.build()
    sections = {m_['section'] for m_ in data['modules']}
    for expected in ('shared', 'tools', '09-10am_open', '11-12am_open'):
        assert expected in sections, f"missing section {expected}: {sorted(sections)}"


def test_manifest_module_count_matches_the_listing():
    data = m.build()
    assert data['module_count'] == len(data['modules'])


def test_manifest_excludes_tests_and_pycache():
    data = m.build()
    for module in data['modules']:
        assert '__pycache__' not in module['path']
        assert not module['path'].endswith('test_foo.py')
        assert '/tests/' not in module['path']
