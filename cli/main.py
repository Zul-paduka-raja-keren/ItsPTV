"""
ItsPTV CLI Interface
Command-line interface for managing IPTV channels
"""

import click
import logging
import sys
import os
from pathlib import Path
from tabulate import tabulate
from core.engine import ItsPTVEngine, ChannelState
from core.config import ConfigManager
from utils.playlist import PlaylistGenerator
from utils.logger import setup_logging

# Default paths
DEFAULT_CONFIG = '/etc/itsptv/config.yaml'
DEFAULT_WORK_DIR = '/var/itsptv'
DEFAULT_PID_FILE = '/var/run/itsptv.pid'

# Global engine instance
engine: ItsPTVEngine = None


def load_engine(config_path: str, work_dir: str) -> ItsPTVEngine:
    """Load engine with configuration"""
    global engine
    
    if engine is None:
        # Load configuration
        config_mgr = ConfigManager(config_path)
        if not config_mgr.load():
            click.echo("Failed to load configuration", err=True)
            sys.exit(1)
        
        # Create engine
        engine = ItsPTVEngine(work_dir)
        
        # Add channels from config
        for channel_config in config_mgr.get_channels():
            engine.add_channel(channel_config)
    
    return engine


@click.group()
@click.option('--log-level', type=click.Choice(['debug', 'info', 'warning', 'error']), 
              default='info', help='Logging level')
def cli(log_level):
    """ItsPTV - Multi-Channel IPTV Broadcasting Platform"""
    setup_logging(log_level.upper())


@cli.command()
@click.option('--config', default=DEFAULT_CONFIG, help='Configuration file path')
@click.option('--channel', help='Start specific channel only')
@click.option('--mode', type=click.Choice(['lan', 'wan', 'lan+wan']), help='Override output mode')
@click.option('--work-dir', default=DEFAULT_WORK_DIR, help='Working directory')
def start(config, channel, mode, work_dir):
    """Start ItsPTV channels"""
    
    if not os.path.exists(config):
        click.echo(f"Configuration file not found: {config}", err=True)
        click.echo(f"Create one using: itsptv init --config {config}")
        sys.exit(1)
    
    eng = load_engine(config, work_dir)
    
    if channel:
        # Start specific channel
        if mode:
            # Override mode if specified
            ch = eng.channels.get(channel)
            if ch:
                ch.config.mode = mode
        
        if eng.start_channel(channel):
            click.echo(f"✓ Channel '{channel}' started successfully")
        else:
            click.echo(f"✗ Failed to start channel '{channel}'", err=True)
            sys.exit(1)
    else:
        # Start all channels
        if eng.start_all():
            click.echo(f"✓ Started {len(eng.channels)} channels")
            
            # Generate master playlist
            playlist_gen = PlaylistGenerator(work_dir)
            playlist_gen.generate_master_playlist(eng.channels)
            
            click.echo(f"✓ Master playlist generated at {work_dir}/master.m3u")
        else:
            click.echo("✗ Some channels failed to start", err=True)
            sys.exit(1)


@cli.command()
@click.option('--channel', help='Stop specific channel')
@click.option('--all', 'stop_all', is_flag=True, help='Stop all channels')
@click.option('--force', is_flag=True, help='Force stop (kill process)')
@click.option('--config', default=DEFAULT_CONFIG, help='Configuration file path')
@click.option('--work-dir', default=DEFAULT_WORK_DIR, help='Working directory')
def stop(channel, stop_all, force, config, work_dir):
    """Stop ItsPTV channels"""
    
    eng = load_engine(config, work_dir)
    
    if channel:
        if eng.stop_channel(channel, force):
            click.echo(f"✓ Channel '{channel}' stopped")
        else:
            click.echo(f"✗ Failed to stop channel '{channel}'", err=True)
            sys.exit(1)
    elif stop_all:
        if eng.stop_all(force):
            click.echo("✓ All channels stopped")
        else:
            click.echo("✗ Failed to stop some channels", err=True)
            sys.exit(1)
    else:
        click.echo("Specify --channel <name> or --all", err=True)
        sys.exit(1)


@cli.command()
@click.option('--channel', help='Restart specific channel')
@click.option('--all', 'restart_all', is_flag=True, help='Restart all channels')
@click.option('--config', default=DEFAULT_CONFIG, help='Configuration file path')
@click.option('--work-dir', default=DEFAULT_WORK_DIR, help='Working directory')
def restart(channel, restart_all, config, work_dir):
    """Restart ItsPTV channels"""
    
    eng = load_engine(config, work_dir)
    
    if channel:
        if eng.restart_channel(channel):
            click.echo(f"✓ Channel '{channel}' restarted")
        else:
            click.echo(f"✗ Failed to restart channel '{channel}'", err=True)
            sys.exit(1)
    elif restart_all:
        if eng.restart_all():
            click.echo("✓ All channels restarted")
        else:
            click.echo("✗ Failed to restart some channels", err=True)
            sys.exit(1)
    else:
        click.echo("Specify --channel <name> or --all", err=True)
        sys.exit(1)


@cli.command()
@click.option('--config', default=DEFAULT_CONFIG, help='Configuration file path')
@click.option('--work-dir', default=DEFAULT_WORK_DIR, help='Working directory')
@click.option('--format', type=click.Choice(['table', 'json']), default='table', help='Output format')
def status(config, work_dir, format):
    """Show status of all channels"""
    
    eng = load_engine(config, work_dir)
    all_status = eng.get_all_status()
    
    if format == 'json':
        import json
        click.echo(json.dumps(all_status, indent=2))
    else:
        # Table format
        headers = ['Channel', 'State', 'PID', 'Port', 'Mode', 'Outputs', 'Restarts']
        rows = []
        
        for name, status in all_status.items():
            state = status['state']
            state_icon = {
                'running': '🟢',
                'stopped': '⚪',
                'failed': '🔴',
                'starting': '🟡',
                'stopping': '🟠'
            }.get(state, '❓')
            
            rows.append([
                name,
                f"{state_icon} {state}",
                status['pid'] or '-',
                status['rtmp_port'],
                status['mode'],
                status['outputs'],
                status['restart_count']
            ])
        
        click.echo(tabulate(rows, headers=headers, tablefmt='grid'))
        
        # Summary
        running = sum(1 for s in all_status.values() if s['state'] == 'running')
        total = len(all_status)
        click.echo(f"\nSummary: {running}/{total} channels running")


@cli.command()
@click.option('--channel', required=True, help='Channel name')
@click.option('--lines', default=50, help='Number of log lines to show')
@click.option('--follow', '-f', is_flag=True, help='Follow log output')
@click.option('--work-dir', default=DEFAULT_WORK_DIR, help='Working directory')
def logs(channel, lines, follow, work_dir):
    """View channel logs"""
    
    log_file = Path(work_dir) / channel / f'{channel}.log'
    
    if not log_file.exists():
        click.echo(f"Log file not found: {log_file}", err=True)
        sys.exit(1)
    
    if follow:
        # Follow mode (like tail -f)
        import subprocess
        try:
            subprocess.run(['tail', '-f', '-n', str(lines), str(log_file)])
        except KeyboardInterrupt:
            pass
    else:
        # Show last N lines
        try:
            with open(log_file, 'r') as f:
                log_lines = f.readlines()
                for line in log_lines[-lines:]:
                    click.echo(line.rstrip())
        except Exception as e:
            click.echo(f"Error reading log file: {e}", err=True)
            sys.exit(1)


@cli.command()
@click.option('--config', default=DEFAULT_CONFIG, help='Configuration file path to create')
def init(config):
    """Initialize ItsPTV with sample configuration"""
    
    config_path = Path(config)
    
    if config_path.exists():
        click.echo(f"Configuration file already exists: {config}", err=True)
        if not click.confirm("Overwrite?"):
            sys.exit(1)
    
    # Create directory if needed
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    if ConfigManager.create_sample_config(str(config_path)):
        click.echo(f"✓ Sample configuration created at {config}")
        click.echo(f"\nEdit the configuration file and then start ItsPTV:")
        click.echo(f"  itsptv start --config {config}")
    else:
        click.echo("✗ Failed to create configuration", err=True)
        sys.exit(1)


@cli.command()
@click.option('--config', default=DEFAULT_CONFIG, help='Configuration file path')
@click.option('--work-dir', default=DEFAULT_WORK_DIR, help='Working directory')
def playlist(config, work_dir):
    """Generate master M3U playlist"""
    
    eng = load_engine(config, work_dir)
    
    playlist_gen = PlaylistGenerator(work_dir)
    output_path = playlist_gen.generate_master_playlist(eng.channels)
    
    click.echo(f"✓ Master playlist generated: {output_path}")
    click.echo(f"\nUse this URL in your IPTV player:")
    click.echo(f"  http://<server-ip>:8080/master.m3u")


if __name__ == '__main__':
    cli()