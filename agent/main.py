#!/usr/bin/env python3
"""HITMS Agent CLI — enroll, run heartbeat/metrics loop."""

import argparse
import sys
import time

from hitms_agent.client import AgentClient
from hitms_agent.collector import get_config


def cmd_enroll(args):
    client = AgentClient(args.server)
    result = client.register(args.token)
    print(f"Registered agent {result['agent_uuid']}")
    print(f"Status: {result['status']}")
    print(result.get('message', 'Awaiting administrator approval.'))


def cmd_status(args):
    client = AgentClient(args.server)
    if not client.has_credentials():
        print('Agent not enrolled. Run: python main.py enroll --token <TOKEN>')
        sys.exit(1)
    result = client.get_status()
    print(f"Status: {result['status']}")
    print(f"Device ID: {result.get('device_id')}")
    print(f"Monitoring: {result.get('monitoring_enabled')}")


def cmd_run(args):
    client = AgentClient(args.server)
    if not client.has_credentials():
        print('Agent not enrolled.')
        sys.exit(1)

    interval = args.interval
    print(f'HITMS Agent running (interval={interval}s). Press Ctrl+C to stop.')

    while True:
        try:
            status = client.get_status()
            if status['status'] == 'ACTIVE':
                client.send_heartbeat()
                client.send_metrics()
                print(f'Heartbeat + metrics sent ({status.get("device_id")})')
            elif status['status'] == 'PENDING':
                print('Awaiting administrator approval...')
            else:
                print(f'Agent status: {status["status"]}')
        except Exception as e:
            print(f'Error: {e}')
        time.sleep(interval)


def main():
    parser = argparse.ArgumentParser(description='HITMS Monitoring Agent')
    parser.add_argument('--server', default=None, help='HITMS API base URL')
    sub = parser.add_subparsers(dest='command')

    enroll = sub.add_parser('enroll', help='Enroll with enrollment token')
    enroll.add_argument('--token', required=True, help='Enrollment token from HITMS admin')
    enroll.set_defaults(func=cmd_enroll)

    status = sub.add_parser('status', help='Check agent status')
    status.set_defaults(func=cmd_status)

    run = sub.add_parser('run', help='Run monitoring loop')
    run.add_argument('--interval', type=int, default=60, help='Seconds between heartbeats')
    run.set_defaults(func=cmd_run)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)
    args.func(args)


if __name__ == '__main__':
    main()
