"""Coalesce scheduled probes without cancelling or duplicating the cask writer."""

import argparse
from datetime import datetime
import os
import subprocess
import sys
from urllib.request import Request, build_opener

from update_channel import NoRedirect, data

API = 'https://pawprint.vigilis.online/api/v1/repos/LibreKAT/homebrew-ocideck'
WORKFLOW = 'update-cask.yml'


def busy_writers():
    # Forgejo counts waiting runs even while the concurrency group is occupied.
    result = data(API + '/actions/runs?workflow_id=' + WORKFLOW
                  + '&event=workflow_dispatch&ref=refs/heads/main'
                  + '&status=waiting&status=blocked&status=running&status=unknown&limit=1')
    count, runs = result['total_count'], result['workflow_runs']
    if type(count) is not int or count < 0 or not isinstance(runs, list) or len(runs) != min(count, 1):
        raise ValueError('inconsistent writer queue')
    return count, runs[0]['id'] if runs else None


def current_revision():
    sha = os.environ['GITHUB_SHA']
    if subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip() != sha:
        raise ValueError('checked out a different revision')
    remote = subprocess.check_output(
        ['git', 'ls-remote', '--exit-code', 'origin', 'refs/heads/main'], text=True, timeout=30)
    return remote.strip() == sha + '\trefs/heads/main'


def admitted(timer):
    explicit = not timer and bool(os.getenv('RELEASE_TAG') or os.getenv('OPERATION_ID')
                                  or os.getenv('PIN', '') not in ('', 'false'))
    if not current_revision():
        if explicit:
            raise ValueError('tap main moved before explicit publication')
        print('Skipping stale scheduled check', file=sys.stderr)
        return False
    if explicit:
        return True
    count, run_id = busy_writers()
    # The timer needs an empty queue. A fallback writer may see only itself.
    if timer and count == 0:
        return True
    if not timer and count == 1 and str(run_id) == os.environ['GITHUB_RUN_ID']:
        return True
    print('Deferring scheduled check to the next tick', file=sys.stderr)
    return False


def schedule():
    # No target, nonce or pin. The regular writer will respect the checked-in
    # policy. Never retry a POST with an unknown outcome within this tick.
    request = Request(API + '/actions/workflows/' + WORKFLOW + '/dispatches',
                      data=b'{"ref":"main","inputs":{}}',
                      headers={'Authorization': 'token ' + os.environ['TAP_TOKEN'],
                               'Content-Type': 'application/json'})
    with build_opener(NoRedirect).open(request, timeout=30) as response:
        if response.status not in (201, 204):
            raise ValueError('unexpected fallback dispatch response')


def report_wait():
    # Telemetry is independent of permission to write or the release receipt.
    try:
        run = data(API + '/actions/runs/' + str(int(os.environ['GITHUB_RUN_ID'])))
        created, started = [datetime.fromisoformat(run[k].replace('Z', '+00:00'))
                            for k in ('created', 'started')]
        print('Writer queue wait (seconds)', int((started - created).total_seconds()))
    except (AttributeError, KeyError, TypeError, ValueError, OSError):
        print('Writer queue time unavailable')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=('schedule', 'admit', 'confirm'))
    phase = parser.parse_args().phase
    allowed = admitted(phase == 'schedule')
    if phase == 'schedule':
        if allowed:
            schedule()
    elif phase == 'admit':
        report_wait()
        with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
            print('proceed=' + str(allowed).lower(), file=output)
    else:
        print('proceed' if allowed else 'defer')


if __name__ == '__main__':
    main()
