"""unitd must log an alert and exit when it cannot create the pid file.

Each test starts its own unitd.
"""

import os
import shutil
import signal
import stat
import subprocess
import tempfile
from pathlib import Path

import pytest

from unit.option import option

EXIT_TIMEOUT = 30


@pytest.fixture
def unitd(request):
    binary = f'{option.current_dir}/build/sbin/unitd'

    if not Path(binary).is_file():
        pytest.skip('could not find unitd')

    tmp = tempfile.mkdtemp(prefix='unit-pid-test-')
    Path(f'{tmp}/state').mkdir()

    started = []

    def start(pid_file):
        with open(f'{tmp}/stderr.log', 'w', encoding='utf-8') as stderr:
            proc = subprocess.Popen(
                [
                    binary,
                    '--no-daemon',
                    '--modulesdir',
                    f'{tmp}/modules',
                    '--statedir',
                    f'{tmp}/state',
                    '--pid',
                    pid_file,
                    '--log',
                    f'{tmp}/unit.log',
                    '--tmpdir',
                    tmp,
                    '--control',
                    f'unix:{tmp}/control.unit.sock',
                ],
                stdout=subprocess.DEVNULL,
                stderr=stderr,
                start_new_session=True,
            )

        started.append(proc)

        return proc

    yield tmp, start

    for proc in started:
        if proc.poll() is None:
            # Kill the process group: unitd can have child processes.
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

            proc.wait()

    # Print the logs if the test failed.
    rep = getattr(request.node, 'rep_call', None)

    if rep is not None and rep.failed:
        for name in ('stderr.log', 'unit.log'):
            try:
                text = Path(f'{tmp}/{name}').read_text(encoding='utf-8')
                print(f'--- {tmp}/{name} ---\n{text}')
            except OSError:
                pass

    shutil.rmtree(tmp, ignore_errors=True)


def _start_fails(unitd, pid_file, reason):
    """unitd must exit with status 1 and log one alert with the reason."""
    tmp, start = unitd

    try:
        status = start(pid_file).wait(timeout=EXIT_TIMEOUT)
    except subprocess.TimeoutExpired:
        pytest.fail('unitd did not exit')

    assert status == 1, 'exit status'

    log = Path(f'{tmp}/unit.log').read_text(encoding='utf-8')
    alerts = [line for line in log.splitlines() if '[alert]' in line]

    # A second alert would be the unlink() of a pid file at exit.
    assert len(alerts) == 1, 'one alert'
    assert (
        f'unable to create the pid file: open("{pid_file}") failed'
        in alerts[0]
    ), 'message'
    assert reason in alerts[0], 'errno'


def test_pid_file_cannot_be_created(unitd):
    tmp = unitd[0]

    # A regular file is in the place of the directory: ENOTDIR.
    Path(f'{tmp}/file').touch()

    _start_fails(unitd, f'{tmp}/file/unit.pid', 'Not a directory')

    # unitd removes the control socket at exit.
    assert not Path(f'{tmp}/control.unit.sock').exists(), 'control socket'


def test_pid_file_not_created_is_kept(unitd):
    # A FIFO with no reader: open() fails with ENXIO, for root too.
    # unitd did not create the file, so it must not remove it.
    pid_file = f'{unitd[0]}/unit.pid'
    os.mkfifo(pid_file)

    _start_fails(unitd, pid_file, 'No such device or address')

    assert stat.S_ISFIFO(os.lstat(pid_file).st_mode), 'still the FIFO'


def test_pid_file_of_another_process_is_kept(unitd, is_su):
    if is_su:
        pytest.skip('root can open a read-only file for writing')

    # The read-only pid file of another process.
    pid_file = f'{unitd[0]}/unit.pid'
    Path(pid_file).write_text('1\n', encoding='utf-8')
    os.chmod(pid_file, 0o444)

    _start_fails(unitd, pid_file, 'Permission denied')

    assert Path(pid_file).read_text(encoding='utf-8') == '1\n', 'content'
