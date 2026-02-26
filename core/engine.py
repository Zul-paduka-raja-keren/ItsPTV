"""
ItsPTV Core Engine
Manages FFmpeg processes for multi-channel IPTV broadcasting
"""

import subprocess
import threading
import time
import logging
import os
import signal
from typing import Dict, Optional, List
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ChannelState(Enum):
    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    FAILED = "failed"
    STOPPING = "stopping"


@dataclass
class StreamOutput:
    type: str  # udp, hls, rtmp, srt
    url: str
    options: Dict[str, str]


@dataclass
class ChannelConfig:
    name: str
    rtmp_port: int
    rtmp_app: str
    rtmp_key: str
    video_codec: str
    audio_codec: str
    video_bitrate: str
    audio_bitrate: str
    resolution: str
    framerate: int
    outputs: List[StreamOutput]
    mode: str  # lan, wan, lan+wan
    auto_restart: bool = True
    max_restart_attempts: int = 5


class Channel:
    """Represents a single broadcast channel with independent FFmpeg process"""

    def __init__(self, config: ChannelConfig, work_dir: str):
        self.config = config
        self.work_dir = work_dir
        self.state = ChannelState.STOPPED
        self.process: Optional[subprocess.Popen] = None
        self.monitor_thread: Optional[threading.Thread] = None
        self.should_run = False
        self.restart_count = 0
        self.last_restart_time = 0

        # Create channel-specific directories
        self.channel_dir = os.path.join(work_dir, config.name)
        self.hls_dir = os.path.join(self.channel_dir, 'hls')
        self.srt_dir = os.path.join(self.channel_dir, 'srt')
        os.makedirs(self.hls_dir, exist_ok=True)
        os.makedirs(self.srt_dir, exist_ok=True)

    def _build_ffmpeg_command(self) -> List[str]:
        """Build FFmpeg command based on channel configuration"""

        # RTMP input in LISTEN mode - waits for OBS/vMix to connect
        rtmp_input = f"rtmp://0.0.0.0:{self.config.rtmp_port}/{self.config.rtmp_app}/{self.config.rtmp_key}"

        cmd = [
            'ffmpeg',
            '-listen', '1',           # FFmpeg acts as RTMP server
            '-i', rtmp_input,
            '-c:v', self.config.video_codec,
            '-b:v', self.config.video_bitrate,
            '-s', self.config.resolution,
            '-r', str(self.config.framerate),
            '-g', str(self.config.framerate * 2),  # Keyframe every 2 seconds
            '-sc_threshold', '0',      # Disable scene change detection
            '-c:a', self.config.audio_codec,
            '-b:a', self.config.audio_bitrate,
            '-ar', '48000',
            '-ac', '2',
        ]

        # Add outputs based on mode and configuration
        has_output = False
        for output in self.config.outputs:
            if output.type == 'udp' and self.config.mode in ['lan', 'lan+wan']:
                # UDP multicast for LAN - very low latency
                cmd.extend([
                    '-f', 'mpegts',
                    '-muxrate', self.config.video_bitrate,
                    '-mpegts_original_network_id', '1',
                    '-mpegts_transport_stream_id', str(self.config.rtmp_port),
                    '-mpegts_service_id', str(self.config.rtmp_port),
                    output.url
                ])
                has_output = True

            elif output.type == 'hls' and self.config.mode in ['wan', 'lan+wan']:
                # HLS for WAN - higher latency but widely compatible
                hls_path = os.path.join(self.hls_dir, 'playlist.m3u8')
                hls_time = output.options.get('hls_time', '1')
                hls_list_size = output.options.get('hls_list_size', '3')
                cmd.extend([
                    '-f', 'hls',
                    '-hls_time', hls_time,
                    '-hls_list_size', hls_list_size,
                    '-hls_flags', 'delete_segments+append_list+split_by_time',
                    '-hls_segment_type', 'mpegts',
                    '-hls_segment_filename', os.path.join(self.hls_dir, 'segment_%03d.ts'),
                    hls_path
                ])
                has_output = True

            elif output.type == 'srt':
                # SRT output - low latency (~0.2-2 detik), cocok untuk WAN
                latency = output.options.get('latency', '200')      # ms
                port = output.options.get('port', '9000')
                mode = output.options.get('mode', 'listener')       # listener or caller

                if mode == 'listener':
                    # SRT server mode - clients connect to us
                    full_srt_url = f"srt://0.0.0.0:{port}?mode=listener&latency={latency}000&pkt_size=1316"
                else:
                    # SRT caller mode - we push to a server
                    srt_url = output.url
                    full_srt_url = srt_url if srt_url.startswith('srt://') else f"srt://{srt_url}?latency={latency}000"

                cmd.extend([
                    '-f', 'mpegts',
                    full_srt_url
                ])
                has_output = True

            elif output.type == 'rtmp' and self.config.mode in ['wan', 'lan+wan']:
                # RTMP push output (e.g., to YouTube, Twitch, or another server)
                cmd.extend([
                    '-f', 'flv',
                    output.url
                ])
                has_output = True

        # Fallback: if no output matched, add a default HLS output
        if not has_output:
            hls_path = os.path.join(self.hls_dir, 'playlist.m3u8')
            cmd.extend([
                '-f', 'hls',
                '-hls_time', '1',
                '-hls_list_size', '3',
                '-hls_flags', 'delete_segments+append_list',
                '-hls_segment_filename', os.path.join(self.hls_dir, 'segment_%03d.ts'),
                hls_path
            ])

        # Global FFmpeg options for low latency
        cmd.extend([
            '-loglevel', 'info',
            '-threads', '0',
            '-preset', 'veryfast',
            '-tune', 'zerolatency',
            '-probesize', '32',
            '-analyzeduration', '0',
        ])

        return cmd

    def start(self) -> bool:
        """Start the channel's FFmpeg process"""
        if self.state == ChannelState.RUNNING:
            logger.warning(f"Channel {self.config.name} is already running")
            return False

        self.state = ChannelState.STARTING
        self.should_run = True

        try:
            cmd = self._build_ffmpeg_command()
            logger.info(f"Starting channel {self.config.name}: {' '.join(cmd)}")

            # Log file for this channel
            log_file_path = os.path.join(self.channel_dir, f"{self.config.name}.log")
            log_file = open(log_file_path, 'a')

            self.process = subprocess.Popen(
                cmd,
                stdout=log_file,
                stderr=log_file,
            )

            self.state = ChannelState.RUNNING

            # Start monitoring thread
            self.monitor_thread = threading.Thread(
                target=self._monitor_process,
                daemon=True
            )
            self.monitor_thread.start()

            logger.info(f"Channel {self.config.name} started successfully (PID: {self.process.pid})")
            return True

        except Exception as e:
            logger.error(f"Failed to start channel {self.config.name}: {e}")
            self.state = ChannelState.FAILED
            return False

    def stop(self, force: bool = False) -> bool:
        """Stop the channel's FFmpeg process"""
        if self.state == ChannelState.STOPPED:
            return True

        self.state = ChannelState.STOPPING
        self.should_run = False

        if self.process:
            try:
                if force:
                    self.process.kill()
                else:
                    self.process.terminate()

                self.process.wait(timeout=10)
                logger.info(f"Channel {self.config.name} stopped")

            except subprocess.TimeoutExpired:
                logger.warning(f"Channel {self.config.name} did not stop gracefully, killing")
                self.process.kill()

            except Exception as e:
                logger.error(f"Error stopping channel {self.config.name}: {e}")

        self.state = ChannelState.STOPPED
        self.process = None
        return True

    def restart(self) -> bool:
        """Restart the channel"""
        logger.info(f"Restarting channel {self.config.name}")
        self.stop()
        time.sleep(2)
        return self.start()

    def _monitor_process(self):
        """Monitor FFmpeg process and auto-restart when input disconnects"""
        while self.should_run:
            if self.process and self.process.poll() is not None:
                # Process has died - OBS disconnected or error
                exit_code = self.process.returncode
                logger.info(f"Channel {self.config.name} process exited (code: {exit_code})")
                self.state = ChannelState.FAILED

                if self.config.auto_restart and self.should_run:
                    current_time = time.time()

                    # Reset restart count if it's been more than 5 minutes
                    if current_time - self.last_restart_time > 300:
                        self.restart_count = 0

                    if self.restart_count < self.config.max_restart_attempts:
                        self.restart_count += 1
                        self.last_restart_time = current_time

                        logger.info(
                            f"Auto-restarting channel {self.config.name} "
                            f"(attempt {self.restart_count}/{self.config.max_restart_attempts}) "
                            f"- waiting for new connection..."
                        )
                        time.sleep(3)  # Brief pause before restart

                        # Restart FFmpeg - it will listen again for new OBS connection
                        if self.should_run:
                            try:
                                cmd = self._build_ffmpeg_command()
                                log_file_path = os.path.join(self.channel_dir, f"{self.config.name}.log")
                                log_file = open(log_file_path, 'a')
                                self.process = subprocess.Popen(cmd, stdout=log_file, stderr=log_file)
                                self.state = ChannelState.RUNNING
                                logger.info(
                                    f"Channel {self.config.name} restarted (PID: {self.process.pid}), "
                                    f"waiting for new stream input..."
                                )
                            except Exception as e:
                                logger.error(f"Failed to restart channel {self.config.name}: {e}")
                                self.state = ChannelState.FAILED
                    else:
                        logger.error(
                            f"Channel {self.config.name} exceeded max restart attempts "
                            f"({self.config.max_restart_attempts}). Stopping."
                        )
                        self.should_run = False
                        break

            time.sleep(3)  # Check every 3 seconds

    def get_status(self) -> Dict:
        """Get channel status information"""
        return {
            'name': self.config.name,
            'state': self.state.value,
            'pid': self.process.pid if self.process else None,
            'restart_count': self.restart_count,
            'rtmp_port': self.config.rtmp_port,
            'mode': self.config.mode,
            'outputs': len(self.config.outputs)
        }


class ItsPTVEngine:
    """Main engine managing all channels"""

    def __init__(self, work_dir: str = '/var/itsptv'):
        self.work_dir = work_dir
        self.channels: Dict[str, Channel] = {}
        self.running = False

        os.makedirs(work_dir, exist_ok=True)

    def add_channel(self, config: ChannelConfig) -> bool:
        """Add a new channel to the engine"""
        if config.name in self.channels:
            logger.warning(f"Channel {config.name} already exists")
            return False

        channel = Channel(config, self.work_dir)
        self.channels[config.name] = channel
        logger.info(f"Added channel {config.name}")
        return True

    def start_channel(self, name: str) -> bool:
        """Start a specific channel"""
        if name not in self.channels:
            logger.error(f"Channel {name} not found")
            return False

        return self.channels[name].start()

    def stop_channel(self, name: str, force: bool = False) -> bool:
        """Stop a specific channel"""
        if name not in self.channels:
            logger.error(f"Channel {name} not found")
            return False

        return self.channels[name].stop(force)

    def restart_channel(self, name: str) -> bool:
        """Restart a specific channel"""
        if name not in self.channels:
            logger.error(f"Channel {name} not found")
            return False

        return self.channels[name].restart()

    def start_all(self) -> bool:
        """Start all channels"""
        self.running = True
        success = True

        for name, channel in self.channels.items():
            if not channel.start():
                success = False

        return success

    def stop_all(self, force: bool = False) -> bool:
        """Stop all channels"""
        self.running = False
        success = True

        for name, channel in self.channels.items():
            if not channel.stop(force):
                success = False

        return success

    def restart_all(self) -> bool:
        """Restart all channels"""
        logger.info("Restarting all channels")
        self.stop_all()
        time.sleep(3)
        return self.start_all()

    def get_channel_status(self, name: str) -> Optional[Dict]:
        """Get status of a specific channel"""
        if name not in self.channels:
            return None

        return self.channels[name].get_status()

    def get_all_status(self) -> Dict:
        """Get status of all channels"""
        return {
            name: channel.get_status()
            for name, channel in self.channels.items()
        }

    def remove_channel(self, name: str) -> bool:
        """Remove a channel from the engine"""
        if name not in self.channels:
            return False

        channel = self.channels[name]
        if channel.state == ChannelState.RUNNING:
            channel.stop()

        del self.channels[name]
        logger.info(f"Removed channel {name}")
        return True
