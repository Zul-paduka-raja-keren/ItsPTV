"""
ItsPTV Configuration Manager
Loads and validates YAML configuration
"""

import yaml
import logging
from typing import Dict, List, Optional
from pathlib import Path
from core.engine import ChannelConfig, StreamOutput

logger = logging.getLogger(__name__)


class ConfigManager:
    """Manages configuration loading and validation"""
    
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.config_data: Optional[Dict] = None
        
    def load(self) -> bool:
        """Load configuration from YAML file"""
        try:
            with open(self.config_path, 'r') as f:
                self.config_data = yaml.safe_load(f)
                
            logger.info(f"Loaded configuration from {self.config_path}")
            return self._validate()
            
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {self.config_path}")
            return False
            
        except yaml.YAMLError as e:
            logger.error(f"YAML parsing error: {e}")
            return False
            
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            return False
    
    def _validate(self) -> bool:
        """Validate configuration structure"""
        if not self.config_data:
            logger.error("No configuration data loaded")
            return False
            
        required_keys = ['channels']
        for key in required_keys:
            if key not in self.config_data:
                logger.error(f"Missing required configuration key: {key}")
                return False
        
        if not isinstance(self.config_data['channels'], list):
            logger.error("'channels' must be a list")
            return False
            
        if len(self.config_data['channels']) == 0:
            logger.error("No channels defined in configuration")
            return False
        
        # Validate each channel
        for idx, channel in enumerate(self.config_data['channels']):
            if not self._validate_channel(channel, idx):
                return False
                
        return True
    
    def _validate_channel(self, channel: Dict, idx: int) -> bool:
        """Validate individual channel configuration"""
        required = ['name', 'rtmp_port', 'outputs']
        
        for key in required:
            if key not in channel:
                logger.error(f"Channel {idx}: missing required key '{key}'")
                return False
        
        # Validate outputs
        if not isinstance(channel['outputs'], list) or len(channel['outputs']) == 0:
            logger.error(f"Channel {channel['name']}: must have at least one output")
            return False
            
        return True
    
    def get_channels(self) -> List[ChannelConfig]:
        """Convert configuration to ChannelConfig objects"""
        if not self.config_data:
            return []
            
        channels = []
        
        for channel_data in self.config_data['channels']:
            # Parse outputs
            outputs = []
            for output_data in channel_data.get('outputs', []):
                output = StreamOutput(
                    type=output_data.get('type', 'hls'),
                    url=output_data.get('url', ''),
                    options=output_data.get('options', {})
                )
                outputs.append(output)
            
            # Create ChannelConfig
            config = ChannelConfig(
                name=channel_data['name'],
                rtmp_port=channel_data['rtmp_port'],
                rtmp_app=channel_data.get('rtmp_app', 'live'),
                rtmp_key=channel_data.get('rtmp_key', 'stream'),
                video_codec=channel_data.get('video_codec', 'libx264'),
                audio_codec=channel_data.get('audio_codec', 'aac'),
                video_bitrate=channel_data.get('video_bitrate', '2500k'),
                audio_bitrate=channel_data.get('audio_bitrate', '128k'),
                resolution=channel_data.get('resolution', '1280x720'),
                framerate=channel_data.get('framerate', 30),
                outputs=outputs,
                mode=channel_data.get('mode', 'lan+wan'),
                auto_restart=channel_data.get('auto_restart', True),
                max_restart_attempts=channel_data.get('max_restart_attempts', 5)
            )
            
            channels.append(config)
            
        return channels
    
    def get_global_settings(self) -> Dict:
        """Get global settings from configuration"""
        if not self.config_data:
            return {}
            
        return self.config_data.get('settings', {})
    
    @staticmethod
    def create_sample_config(path: str) -> bool:
        """Create a sample configuration file"""
        sample_config = {
            'settings': {
                'work_dir': '/var/itsptv',
                'log_level': 'info',
                'web_ui_port': 8080,
                'master_playlist_enabled': True
            },
            'channels': [
                {
                    'name': 'news',
                    'rtmp_port': 1935,
                    'rtmp_app': 'live',
                    'rtmp_key': 'news',
                    'video_codec': 'libx264',
                    'audio_codec': 'aac',
                    'video_bitrate': '2500k',
                    'audio_bitrate': '128k',
                    'resolution': '1920x1080',
                    'framerate': 30,
                    'mode': 'lan+wan',
                    'auto_restart': True,
                    'max_restart_attempts': 5,
                    'outputs': [
                        {
                            'type': 'udp',
                            'url': 'udp://239.255.1.1:5000',
                            'options': {}
                        },
                        {
                            'type': 'hls',
                            'url': 'hls/news/playlist.m3u8',
                            'options': {
                                'hls_time': '2',
                                'hls_list_size': '5'
                            }
                        }
                    ]
                },
                {
                    'name': 'sports',
                    'rtmp_port': 1936,
                    'rtmp_app': 'live',
                    'rtmp_key': 'sports',
                    'video_codec': 'libx264',
                    'audio_codec': 'aac',
                    'video_bitrate': '3500k',
                    'audio_bitrate': '192k',
                    'resolution': '1920x1080',
                    'framerate': 60,
                    'mode': 'lan+wan',
                    'auto_restart': True,
                    'max_restart_attempts': 5,
                    'outputs': [
                        {
                            'type': 'udp',
                            'url': 'udp://239.255.1.2:5001',
                            'options': {}
                        },
                        {
                            'type': 'hls',
                            'url': 'hls/sports/playlist.m3u8',
                            'options': {
                                'hls_time': '1',
                                'hls_list_size': '3'
                            }
                        }
                    ]
                },
                {
                    'name': 'events',
                    'rtmp_port': 1937,
                    'rtmp_app': 'live',
                    'rtmp_key': 'events',
                    'video_codec': 'libx264',
                    'audio_codec': 'aac',
                    'video_bitrate': '1500k',
                    'audio_bitrate': '96k',
                    'resolution': '1280x720',
                    'framerate': 30,
                    'mode': 'wan',
                    'auto_restart': True,
                    'max_restart_attempts': 3,
                    'outputs': [
                        {
                            'type': 'hls',
                            'url': 'hls/events/playlist.m3u8',
                            'options': {
                                'hls_time': '4',
                                'hls_list_size': '10'
                            }
                        }
                    ]
                }
            ]
        }
        
        try:
            with open(path, 'w') as f:
                yaml.dump(sample_config, f, default_flow_style=False, sort_keys=False)
            
            logger.info(f"Created sample configuration at {path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create sample configuration: {e}")
            return False