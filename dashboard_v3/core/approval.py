"""Simulated engineer-approval workflow with an audit trail. Records decisions only; never sends commands to equipment.

PROPOSED --screen--> SCREENED_PASS | SCREENED_FAIL | SCREEN_MISSING
SCREENED_PASS --approve(reason)--> APPROVED (released as a simulated recommendation)
any screened state --reject(reason)--> REJECTED (prior accepted, screened plan stays active)
Approval is impossible unless SCREENED_PASS: the engineer cannot override hard limits, a solver timeout, an invalid
result or a missing screen.
"""
import csv
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from core import paths

PROPOSED, PASS, FAIL, MISSING, APPROVED, REJECTED = ('PROPOSED', 'SCREENED_PASS', 'SCREENED_FAIL', 'SCREEN_MISSING',
                                                    'APPROVED', 'REJECTED')
SCREENED = (PASS, FAIL, MISSING)
FIELDS = ['timestamp_utc', 'proposal_id', 'campaign', 'instance', 'method', 'mode', 'from_state', 'to_state',
          'screening', 'reason', 'actor', 'boundary']


class ApprovalError(ValueError):
    pass


def log_path():
    return Path(paths.RUNTIME) / 'audit_log.csv'


def _now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


@dataclass
class Proposal:
    campaign: str
    instance: str
    method: str
    mode: str                      # REPLAY (archived) | LIVE_SOLVE
    state: str = PROPOSED
    screening: str = ''            # short screening summary
    history: list = field(default_factory=list)
    log: bool = True

    @property
    def proposal_id(self):
        return f'{self.mode}:{self.campaign}:{self.instance}:{self.method}'

    @property
    def released(self):
        return self.state == APPROVED

    def _move(self, to, reason):
        rec = dict(timestamp_utc=_now(), proposal_id=self.proposal_id, campaign=self.campaign, instance=self.instance,
                   method=self.method, mode=self.mode, from_state=self.state, to_state=to, screening=self.screening,
                   reason=reason, actor='engineer (simulated)' if to in (APPROVED, REJECTED) else 'system',
                   boundary='OFFLINE SIMULATION - no command sent')
        self.history.append(rec); self.state = to
        if self.log:
            p = log_path(); p.parent.mkdir(parents=True, exist_ok=True)
            new = not p.exists()
            with p.open('a', newline='', encoding='utf-8') as f:
                w = csv.DictWriter(f, FIELDS)
                if new:
                    w.writeheader()
                w.writerow(rec)
        return rec

    def screen(self, result, solve_status='ok'):
        """result: core.screening.screen() dict or None. solve_status: ok | timeout | invalid."""
        if self.state != PROPOSED:
            raise ApprovalError(f'already screened ({self.state})')
        if solve_status != 'ok':
            self.screening = f'no screened candidate: solver {solve_status}'
            return self._move(MISSING, self.screening)
        if result is None:
            self.screening = 'screening unavailable (no schedule to screen)'
            return self._move(MISSING, self.screening)
        failed = [c['limit_name'] for c in result['checks'] if not c['passed'] and not c.get('advisory')]
        self.screening = 'all hard checks passed' if result['accepted'] else 'failed: ' + ', '.join(failed)
        return self._move(PASS if result['accepted'] else FAIL, self.screening)

    def approve(self, reason):
        if self.state != PASS:
            raise ApprovalError(f'approval not allowed in state {self.state}: only a screened-pass plan can be approved')
        return self._move(APPROVED, _reason(reason))

    def reject(self, reason):
        if self.state not in SCREENED:
            raise ApprovalError(f'reject not allowed in state {self.state}')
        return self._move(REJECTED, _reason(reason))


def _reason(reason):
    if not isinstance(reason, str) or not reason.strip():
        raise ApprovalError('a reason is required')
    return reason.strip()


def read_log():
    p = log_path()
    if not p.exists():
        return []
    with p.open(encoding='utf-8') as f:
        return list(csv.DictReader(f))
