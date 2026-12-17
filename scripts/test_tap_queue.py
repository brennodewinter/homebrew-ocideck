import io
import json
import os
from pathlib import Path
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import tap_queue as queue


def workflow(name):
    source = Path(__file__).resolve().parents[1] / '.forgejo/workflows' / (name + '.yml')
    # Ruby is part of the tap checks. Quote "on" for YAML 1.1.
    raw = source.read_text().replace('\non:\n', '\n"on":\n')
    return json.loads(subprocess.check_output(
        ['ruby', '-rjson', '-ryaml', '-e', 'puts JSON.generate(YAML.safe_load(STDIN.read))'],
        input=raw, text=True))


class TapQueueTests(unittest.TestCase):
    def test_only_the_timer_can_cancel_and_never_a_writer(self):
        timer = workflow('schedule-cask')
        writer = workflow('update-cask')
        checks = workflow('check-cask')
        self.assertEqual(set(timer['on']), {'schedule'})
        self.assertEqual(set(checks['on']), {'pull_request', 'push'})
        self.assertEqual(set(writer['on']), {'workflow_dispatch'})
        self.assertEqual(set(writer['on']['workflow_dispatch']['inputs']), {'tag', 'operation_id', 'pin'})
        self.assertEqual(writer['concurrency'], {'group': 'homebrew-channel-main', 'cancel-in-progress': False})
        self.assertEqual(timer['concurrency'], {'group': 'homebrew-channel-timer', 'cancel-in-progress': True})
        self.assertNotIn('git push', json.dumps([timer, checks]))
        self.assertEqual(timer['jobs']['timer']['runs-on'], 'docker')
        self.assertEqual(set(writer['jobs']), {'cask'})
        job = writer['jobs']['cask']
        self.assertEqual(job['runs-on'], 'ocideck-publication')
        self.assertIn("github.ref == 'refs/heads/main'", job['if'])
        commands = [s for s in job['steps'] if 'run' in s]
        self.assertIn('tap_queue.py admit', commands[0]['run'])
        for step in commands[1:]:
            self.assertIn("steps.admission.outputs.proceed == 'true'", step['if'])
        publish = commands[-1]['run']
        self.assertLess(publish.index('tap_queue.py confirm'), publish.index('git push'))
        self.assertLess(publish.index('git rev-parse origin/main'), publish.index('git push'))
        self.assertEqual(job['steps'][-1]['with']['name'], 'homebrew-channel-${{ inputs.operation_id }}')
        self.assertEqual(job['steps'][-1]['with']['if-no-files-found'], 'error')

    @patch.object(queue, 'current_revision', return_value=True)
    @patch.object(queue, 'busy_writers', side_effect=AssertionError('explicit update must not yield'))
    def test_neither_explicit_release_nor_rollback_yields(self, _busy, _revision):
        for pin in ('false', 'true'):
            with self.subTest(pin=pin), patch.dict(os.environ, RELEASE_TAG='v0.7.33',
                                                  OPERATION_ID='owned', PIN=pin):
                self.assertTrue(queue.admitted(timer=False))

    def test_compare_checkout_and_main_with_the_dispatch_revision(self):
        sha = 'a' * 40
        newer = 'b' * 40
        with patch.dict(os.environ, GITHUB_SHA=sha), patch.object(queue.subprocess, 'check_output') as git:
            git.side_effect = [sha, sha + '\trefs/heads/main\n', sha, newer + '\trefs/heads/main\n', newer]
            self.assertTrue(queue.current_revision())
            self.assertFalse(queue.current_revision())
            with self.assertRaisesRegex(ValueError, 'different revision'):
                queue.current_revision()

    def test_moved_main_defers_scheduled_work_and_fails_explicit_work(self):
        with patch.object(queue, 'current_revision', return_value=False), redirect_stderr(io.StringIO()):
            with patch.dict(os.environ, RELEASE_TAG='', OPERATION_ID='', PIN='false'):
                self.assertFalse(queue.admitted(timer=True))
                self.assertFalse(queue.admitted(timer=False))
            with patch.dict(os.environ, RELEASE_TAG='v0.7.33', OPERATION_ID='owned'):
                with self.assertRaisesRegex(ValueError, 'main moved'):
                    queue.admitted(timer=False)

    def test_duplicate_timer_and_late_explicit_work_are_coalesced(self):
        with patch.dict(os.environ, RELEASE_TAG='', OPERATION_ID='', PIN='false', GITHUB_RUN_ID='12'), \
                patch.object(queue, 'current_revision', return_value=True), redirect_stderr(io.StringIO()), \
                patch.object(queue, 'busy_writers', side_effect=[(0, None), (1, 12), (1, 12), (2, 13), (1, 14)]):
            self.assertTrue(queue.admitted(timer=True))
            self.assertFalse(queue.admitted(timer=True))
            self.assertTrue(queue.admitted(timer=False))
            self.assertFalse(queue.admitted(timer=False))
            self.assertFalse(queue.admitted(timer=False))

    def test_inspects_every_pending_state_and_does_not_guess_on_inconsistent_results(self):
        with patch.object(queue, 'data', return_value={'total_count': 11, 'workflow_runs': [{'id': 42}]}) as get:
            self.assertEqual(queue.busy_writers(), (11, 42))
            url = get.call_args.args[0]
            for state in ('blocked', 'waiting', 'running', 'unknown'):
                self.assertIn('status=' + state, url)
            self.assertIn('event=workflow_dispatch', url)
            self.assertIn('workflow_id=update-cask.yml', url)
            get.return_value['total_count'] = 0
            with self.assertRaises(ValueError):
                queue.busy_writers()

    def test_timer_leaves_pin_policy_to_the_selector_and_never_retries_uncertain_dispatch(self):
        with patch.dict(os.environ, TAP_TOKEN='test-only'), patch.object(queue, 'build_opener') as opener:
            send = opener.return_value.open
            send.side_effect = TimeoutError()
            with self.assertRaises(TimeoutError):
                queue.schedule()
            send.assert_called_once()
            request = send.call_args.args[0]
            self.assertEqual(request.get_method(), 'POST')
            self.assertEqual(request.full_url, queue.API + '/actions/workflows/update-cask.yml/dispatches')
            self.assertEqual(json.loads(request.data), {'ref': 'main', 'inputs': {}})

    def test_wait_excludes_execution_time(self):
        run = {'created': '2026-12-17T19:10:30Z', 'started': '2026-12-17T20:46:05Z'}
        with patch.dict(os.environ, GITHUB_RUN_ID='18997'), patch.object(queue, 'data', return_value=run), \
                redirect_stdout(io.StringIO()) as output:
            queue.report_wait()
            self.assertIn('5735', output.getvalue())


if __name__ == '__main__':
    unittest.main()
