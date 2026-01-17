"""
ItsPTV Playlist Generator
Generates M3U playlists and XMLTV EPG
"""

import os
import logging
from typing import Dict
from datetime import datetime, timedelta
from pathlib import Path

logger = logging.getLogger(__name__)


class PlaylistGenerator:
    """Generates IPTV playlists and EPG"""
    
    def __init__(self, work_dir: str):
        self.work_dir = work_dir
        
    def generate_master_playlist(self, channels: Dict, base_url: str = "http://localhost:8080") -> str:
        """Generate master M3U playlist with all channels"""
        
        playlist_path = os.path.join(self.work_dir, 'master.m3u')
        
        try:
            with open(playlist_path, 'w', encoding='utf-8') as f:
                # M3U header
                f.write('#EXTM3U\n')
                f.write('#PLAYLIST:ItsPTV - Multi-Channel IPTV\n\n')
                
                # Add each channel
                for name, channel in channels.items():
                    config = channel.config
                    
                    # Channel info
                    f.write(f'#EXTINF:-1 tvg-id="{name}" tvg-name="{name.title()}" ')
                    f.write(f'tvg-logo="{base_url}/logos/{name}.png" ')
                    f.write(f'group-title="ItsPTV",{name.title()}\n')
                    
                    # HLS URL (prefer HLS for compatibility)
                    hls_url = f'{base_url}/hls/{name}/playlist.m3u8'
                    f.write(f'{hls_url}\n\n')
            
            logger.info(f"Generated master playlist at {playlist_path}")
            return playlist_path
            
        except Exception as e:
            logger.error(f"Failed to generate master playlist: {e}")
            return ""
    
    def generate_channel_playlist(self, channel_name: str, hls_path: str, 
                                  udp_url: str = None) -> str:
        """Generate individual channel playlist with multiple sources"""
        
        playlist_path = os.path.join(self.work_dir, f'{channel_name}.m3u')
        
        try:
            with open(playlist_path, 'w', encoding='utf-8') as f:
                f.write('#EXTM3U\n')
                f.write(f'#PLAYLIST:{channel_name.title()}\n\n')
                
                # HLS stream (primary)
                f.write(f'#EXTINF:-1 tvg-id="{channel_name}" ')
                f.write(f'tvg-name="{channel_name.title()}" ')
                f.write(f'group-title="HLS",{channel_name.title()} (HLS)\n')
                f.write(f'{hls_path}\n\n')
                
                # UDP stream (if available)
                if udp_url:
                    f.write(f'#EXTINF:-1 tvg-id="{channel_name}" ')
                    f.write(f'tvg-name="{channel_name.title()}" ')
                    f.write(f'group-title="UDP",{channel_name.title()} (UDP)\n')
                    f.write(f'{udp_url}\n\n')
            
            logger.info(f"Generated playlist for {channel_name}")
            return playlist_path
            
        except Exception as e:
            logger.error(f"Failed to generate playlist for {channel_name}: {e}")
            return ""
    
    def generate_epg_stub(self, channels: Dict) -> str:
        """Generate stub XMLTV EPG file"""
        
        epg_path = os.path.join(self.work_dir, 'epg.xml')
        
        try:
            with open(epg_path, 'w', encoding='utf-8') as f:
                f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
                f.write('<!DOCTYPE tv SYSTEM "xmltv.dtd">\n\n')
                f.write('<tv generator-info-name="ItsPTV">\n\n')
                
                # Add channels
                for name, channel in channels.items():
                    f.write(f'  <channel id="{name}">\n')
                    f.write(f'    <display-name>{name.title()}</display-name>\n')
                    f.write(f'    <icon src="http://localhost:8080/logos/{name}.png"/>\n')
                    f.write(f'  </channel>\n\n')
                
                # Add stub programs
                now = datetime.now()
                
                for name in channels.keys():
                    start_time = now.strftime('%Y%m%d%H%M%S +0000')
                    end_time = (now + timedelta(hours=24)).strftime('%Y%m%d%H%M%S +0000')
                    
                    f.write(f'  <programme channel="{name}" start="{start_time}" stop="{end_time}">\n')
                    f.write(f'    <title lang="en">{name.title()} Live</title>\n')
                    f.write(f'    <desc lang="en">Live broadcast from {name.title()}</desc>\n')
                    f.write(f'    <category lang="en">Live</category>\n')
                    f.write(f'  </programme>\n\n')
                
                f.write('</tv>\n')
            
            logger.info(f"Generated EPG stub at {epg_path}")
            return epg_path
            
        except Exception as e:
            logger.error(f"Failed to generate EPG: {e}")
            return ""
    
    def generate_nginx_config(self, channels: Dict, port: int = 8080) -> str:
        """Generate nginx configuration for HLS delivery"""
        
        config_path = os.path.join(self.work_dir, 'nginx.conf')
        
        nginx_config = f'''
# ItsPTV Nginx Configuration
# Generated by ItsPTV

user www-data;
worker_processes auto;
pid /run/nginx.pid;

events {{
    worker_connections 4096;
    use epoll;
}}

http {{
    include /etc/nginx/mime.types;
    default_type application/octet-stream;
    
    # Logging
    access_log /var/log/nginx/itsptv_access.log;
    error_log /var/log/nginx/itsptv_error.log;
    
    # Performance
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    
    # Gzip
    gzip on;
    gzip_vary on;
    gzip_types text/plain text/css application/json application/javascript application/vnd.apple.mpegurl;
    
    # HLS specific
    aio threads;
    directio 512;
    
    server {{
        listen {port};
        server_name _;
        
        # CORS headers for HLS
        add_header 'Access-Control-Allow-Origin' '*' always;
        add_header 'Access-Control-Allow-Methods' 'GET, OPTIONS' always;
        add_header 'Access-Control-Allow-Headers' 'Range' always;
        
        # Disable caching for playlists
        location ~ \\.m3u8$ {{
            add_header Cache-Control 'no-cache';
            add_header 'Access-Control-Allow-Origin' '*' always;
            root {self.work_dir};
        }}
        
        # Cache segments
        location ~ \\.ts$ {{
            add_header Cache-Control 'max-age=10';
            add_header 'Access-Control-Allow-Origin' '*' always;
            root {self.work_dir};
        }}
        
        # Serve HLS streams
        location /hls/ {{
            alias {self.work_dir}/;
            add_header 'Access-Control-Allow-Origin' '*' always;
        }}
        
        # Master playlist
        location /master.m3u {{
            alias {self.work_dir}/master.m3u;
            add_header Content-Type 'application/vnd.apple.mpegurl';
            add_header 'Access-Control-Allow-Origin' '*' always;
        }}
        
        # EPG
        location /epg.xml {{
            alias {self.work_dir}/epg.xml;
            add_header Content-Type 'text/xml';
            add_header 'Access-Control-Allow-Origin' '*' always;
        }}
        
        # Channel logos
        location /logos/ {{
            alias {self.work_dir}/logos/;
            add_header 'Access-Control-Allow-Origin' '*' always;
        }}
        
        # Status page
        location /status {{
            stub_status on;
            access_log off;
        }}
    }}
}}
'''
        
        try:
            with open(config_path, 'w') as f:
                f.write(nginx_config)
            
            logger.info(f"Generated nginx config at {config_path}")
            return config_path
            
        except Exception as e:
            logger.error(f"Failed to generate nginx config: {e}")
            return ""