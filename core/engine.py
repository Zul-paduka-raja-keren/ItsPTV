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
        os.makedirs(self.hls_dir, exist_ok=True)
        
    def _build_ffmpeg_command(self) -> List[str]:
        """Build FFmpeg command based on channel configuration"""
        
        # RTMP input
        rtmp_input = f"rtmp://0.0.0.0:{self.config.rtmp_port}/{self.config.rtmp_app}/{self.config.rtmp_key}"
        
        cmd = [
            'ffmpeg',
            '-i', rtmp_input,
            '-c:v', self.config.video_codec,
            '-b:v', self.config.video_bitrate,
            '-s', self.config.resolution,
            '-r', str(self.config.framerate),
            '-c:a', self.config.audio_codec,
            '-b:a', self.config.audio_bitrate,
            '-ar', '48000',
            '-ac', '2',
        ]
        
        # Add outputs based on mode and configuration
        for output in self.config.outputs:
            if output.type == 'udp' and self.config.mode in ['lan', 'lan+wan']:
                # UDP multicast for LAN
                cmd.extend([
                    '-f', 'mpegts',
                    '-muxrate', self.config.video_bitrate,
                    '-mpegts_original_network_id', '1',
                    '-mpegts_transport_stream_id', str(self.config.rtmp_port),
                    '-mpegts_service_id', str(self.config.rtmp_port),
                    output.url
                ])
                
            elif output.type == 'hls' and self.config.mode in ['wan', 'lan+wan']:
                # HLS for WAN
                hls_path = os.path.join(self.hls_dir, 'playlist.m3u8')
                cmd.extend([
                    '-f', 'hls',
                    '-hls_time', output.options.get('hls_time', '2'),
                    '-hls_list_size', output.options.get('hls_list_size', '5'),
                    '-hls_flags', 'delete_segments+append_list',
                    '-hls_segment_filename', os.path.join(self.hls_dir, 'segment_%03d.ts'),
                    hls_path
                ])
                
            elif output.type == 'rtmp' and self.config.mode in ['wan', 'lan+wan']:
                # RTMP output
                cmd.extend([
                    '-f', 'flv',
                    output.url
                ])
                
            elif output.type == 'srt':
                # SRT output (can be LAN or WAN)
                cmd.extend([
                    '-f', 'mpegts',
                    output.url
                ])
        
        # Global FFmpeg options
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
            
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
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
        """Monitor FFmpeg process health and restart if needed"""
        while self.should_run:
            if self.process and self.process.poll() is not None:
                # Process has died
                logger.error(f"Channel {self.config.name} process died unexpectedly")
                self.state = ChannelState.FAILED
                
                if self.config.auto_restart and self.restart_count < self.config.max_restart_attempts:
                    current_time = time.time()
                    
                    # Reset restart count if it's been more than 5 minutes
                    if current_time - self.last_restart_time > 300:
                        self.restart_count = 0
                    
                    self.restart_count += 1
                    self.last_restart_time = current_time
                    
                    logger.info(f"Auto-restarting channel {self.config.name} (attempt {self.restart_count}/{self.config.max_restart_attempts})")
                    time.sleep(5)
                    self.start()
                else:
                    logger.error(f"Channel {self.config.name} exceeded max restart attempts or auto-restart disabled")
                    break
                    
            time.sleep(5)
    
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