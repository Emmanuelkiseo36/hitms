import os
from typing import Any

import requests

from .collector import AGENT_VERSION, collect_metrics, collect_system_info, get_config, save_config


class AgentClient:
    def __init__(self, base_url: str | None = None):
        self.base_url = (base_url or os.environ.get('HITMS_SERVER_URL', 'http://localhost:8001/api/v1')).rstrip('/')
        self.config = get_config()
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json', 'User-Agent': f'HITMS-Agent/{AGENT_VERSION}'})

    def _agent_headers(self) -> dict:
        return {
            'X-Agent-UUID': self.config.get('agent_uuid', ''),
            'X-Agent-Key': self.config.get('agent_key', ''),
        }

    def register(self, enrollment_token: str) -> dict:
        payload = {'enrollment_token': enrollment_token, **collect_system_info()}
        resp = self.session.post(f'{self.base_url}/agents/register/', json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        self.config['agent_uuid'] = data['agent_uuid']
        self.config['agent_key'] = data['agent_key']
        self.config['status'] = data['status']
        save_config(self.config)
        return data

    def get_status(self) -> dict:
        resp = self.session.get(
            f'{self.base_url}/agents/status/',
            headers=self._agent_headers(),
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        self.config['status'] = data['status']
        save_config(self.config)
        return data

    def send_heartbeat(self) -> dict:
        resp = self.session.post(
            f'{self.base_url}/agents/heartbeat/',
            json={'agent_version': AGENT_VERSION},
            headers=self._agent_headers(),
            timeout=15,
        )
        resp.raise_for_status()
        return resp.json()

    def send_metrics(self) -> dict:
        resp = self.session.post(
            f'{self.base_url}/agents/metrics/',
            json=collect_metrics(),
            headers=self._agent_headers(),
            timeout=15,
        )
        resp.raise_for_status()
        return resp.json()

    def is_active(self) -> bool:
        return self.config.get('status') == 'ACTIVE'

    def has_credentials(self) -> bool:
        return bool(self.config.get('agent_uuid') and self.config.get('agent_key'))
