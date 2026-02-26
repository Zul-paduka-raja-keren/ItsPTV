"""
ItsPTV Web UI
FastAPI-based web dashboard for managing channels
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional, Dict, List
import logging
import os
from pathlib import Path

from core.engine import ItsPTVEngine
from core.config import ConfigManager

logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="ItsPTV Dashboard",
    description="Multi-Channel IPTV Broadcasting Platform",
    version="1.0.0"
)

# Global engine instance
engine: Optional[ItsPTVEngine] = None
config_path: str = ""
work_dir: str = ""


# Pydantic models
class ChannelAction(BaseModel):
    action: str  # start, stop, restart


class ChannelCreate(BaseModel):
    name: str
    rtmp_port: int
    mode: str
    video_bitrate: str
    audio_bitrate: str
    resolution: str


# Initialize engine
def init_engine(config: str, workdir: str):
    global engine, config_path, work_dir
    
    config_path = config
    work_dir = workdir
    
    config_mgr = ConfigManager(config_path)
    if not config_mgr.load():
        raise Exception("Failed to load configuration")
    
    engine = ItsPTVEngine(work_dir)
    
    for channel_config in config_mgr.get_channels():
        engine.add_channel(channel_config)
    
    logger.info("Web UI engine initialized")


# API Routes
@app.get("/")
async def read_root(request: Request):
    """Serve main dashboard"""
    return HTMLResponse(content=get_dashboard_html())


@app.get("/api/status")
async def get_status():
    """Get status of all channels"""
    if not engine:
        raise HTTPException(status_code=500, detail="Engine not initialized")
    
    return engine.get_all_status()


@app.get("/api/channels/{channel_name}")
async def get_channel(channel_name: str):
    """Get specific channel status"""
    if not engine:
        raise HTTPException(status_code=500, detail="Engine not initialized")
    
    status = engine.get_channel_status(channel_name)
    if not status:
        raise HTTPException(status_code=404, detail="Channel not found")
    
    return status


@app.post("/api/channels/{channel_name}/action")
async def channel_action(channel_name: str, action: ChannelAction):
    """Perform action on channel"""
    if not engine:
        raise HTTPException(status_code=500, detail="Engine not initialized")
    
    if action.action == "start":
        success = engine.start_channel(channel_name)
    elif action.action == "stop":
        success = engine.stop_channel(channel_name)
    elif action.action == "restart":
        success = engine.restart_channel(channel_name)
    else:
        raise HTTPException(status_code=400, detail="Invalid action")
    
    if not success:
        raise HTTPException(status_code=500, detail=f"Failed to {action.action} channel")
    
    return {"status": "success", "action": action.action, "channel": channel_name}


@app.post("/api/channels/start-all")
async def start_all_channels():
    """Start all channels"""
    if not engine:
        raise HTTPException(status_code=500, detail="Engine not initialized")
    
    success = engine.start_all()
    return {"status": "success" if success else "partial", "message": "All channels started"}


@app.post("/api/channels/stop-all")
async def stop_all_channels():
    """Stop all channels"""
    if not engine:
        raise HTTPException(status_code=500, detail="Engine not initialized")
    
    success = engine.stop_all()
    return {"status": "success" if success else "partial", "message": "All channels stopped"}


@app.get("/api/logs/{channel_name}")
async def get_channel_logs(channel_name: str, lines: int = 100):
    """Get channel logs"""
    log_file = Path(work_dir) / channel_name / f"{channel_name}.log"
    
    if not log_file.exists():
        raise HTTPException(status_code=404, detail="Log file not found")
    
    try:
        with open(log_file, 'r') as f:
            log_lines = f.readlines()
            return {"channel": channel_name, "logs": log_lines[-lines:]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/master.m3u")
async def get_master_playlist():
    """Serve master M3U playlist"""
    playlist_path = Path(work_dir) / "master.m3u"
    
    if not playlist_path.exists():
        raise HTTPException(status_code=404, detail="Master playlist not found")
    
    return FileResponse(
        playlist_path,
        media_type="application/vnd.apple.mpegurl",
        filename="master.m3u"
    )


@app.get("/epg.xml")
async def get_epg():
    """Serve EPG XML"""
    epg_path = Path(work_dir) / "epg.xml"
    
    if not epg_path.exists():
        raise HTTPException(status_code=404, detail="EPG not found")
    
    return FileResponse(epg_path, media_type="text/xml")


@app.get("/hls/{channel_name}/playlist.m3u8")
async def get_hls_playlist(channel_name: str):
    """Serve HLS playlist for channel"""
    playlist_path = Path(work_dir) / channel_name / "hls" / "playlist.m3u8"
    
    if not playlist_path.exists():
        raise HTTPException(status_code=404, detail="Playlist not found")
    
    return FileResponse(
        playlist_path,
        media_type="application/vnd.apple.mpegurl"
    )


@app.get("/hls/{channel_name}/{segment}")
async def get_hls_segment(channel_name: str, segment: str):
    """Serve HLS segment"""
    segment_path = Path(work_dir) / channel_name / "hls" / segment
    
    if not segment_path.exists():
        raise HTTPException(status_code=404, detail="Segment not found")
    
    return FileResponse(segment_path, media_type="video/mp2t")


def get_dashboard_html() -> str:
    """Generate dashboard HTML"""
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ItsPTV Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            padding: 20px;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        h1 { font-size: 2.5em; margin-bottom: 10px; }
        .subtitle { opacity: 0.9; font-size: 1.1em; }
        .controls {
            display: flex;
            gap: 15px;
            margin-bottom: 30px;
        }
        button {
            background: #3b82f6;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 600;
            transition: all 0.3s;
        }
        button:hover { background: #2563eb; transform: translateY(-2px); }
        button.danger { background: #ef4444; }
        button.danger:hover { background: #dc2626; }
        .channels {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 20px;
        }
        .channel {
            background: #1e293b;
            padding: 24px;
            border-radius: 12px;
            border: 1px solid #334155;
            transition: all 0.3s;
        }
        .channel:hover {
            border-color: #667eea;
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.2);
        }
        .channel-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
        }
        .channel-name {
            font-size: 1.5em;
            font-weight: 700;
        }
        .status-badge {
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
        }
        .status-running { background: #10b981; color: white; }
        .status-stopped { background: #6b7280; color: white; }
        .status-failed { background: #ef4444; color: white; }
        .channel-info {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 12px;
            margin-bottom: 16px;
        }
        .info-item {
            background: #0f172a;
            padding: 10px;
            border-radius: 6px;
        }
        .info-label {
            font-size: 11px;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 4px;
        }
        .info-value {
            font-size: 14px;
            font-weight: 600;
        }
        .channel-actions {
            display: flex;
            gap: 8px;
        }
        .channel-actions button {
            flex: 1;
            padding: 10px;
            font-size: 13px;
        }
        .refresh {
            position: fixed;
            bottom: 30px;
            right: 30px;
            width: 60px;
            height: 60px;
            border-radius: 50%;
            background: #667eea;
            border: none;
            color: white;
            font-size: 24px;
            cursor: pointer;
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
            transition: all 0.3s;
        }
        .refresh:hover {
            transform: rotate(180deg) scale(1.1);
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🎥 ItsPTV Dashboard</h1>
            <div class="subtitle">Multi-Channel IPTV Broadcasting Platform</div>
        </header>

        <div class="controls">
            <button onclick="startAll()">▶️ Start All</button>
            <button onclick="stopAll()" class="danger">⏹️ Stop All</button>
            <button onclick="window.location.href='/master.m3u'">📋 Master Playlist</button>
        </div>

        <div class="channels" id="channels"></div>

        <button class="refresh" onclick="loadStatus()">↻</button>
    </div>

    <script>
        async function loadStatus() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                displayChannels(data);
            } catch (error) {
                console.error('Error loading status:', error);
            }
        }

        function displayChannels(channels) {
            const container = document.getElementById('channels');
            container.innerHTML = '';

            for (const [name, channel] of Object.entries(channels)) {
                const statusClass = `status-${channel.state}`;
                const stateIcon = {
                    running: '🟢',
                    stopped: '⚪',
                    failed: '🔴'
                }[channel.state] || '❓';

                container.innerHTML += `
                    <div class="channel">
                        <div class="channel-header">
                            <div class="channel-name">${name}</div>
                            <div class="status-badge ${statusClass}">${stateIcon} ${channel.state}</div>
                        </div>
                        <div class="channel-info">
                            <div class="info-item">
                                <div class="info-label">RTMP Port</div>
                                <div class="info-value">${channel.rtmp_port}</div>
                            </div>
                            <div class="info-item">
                                <div class="info-label">PID</div>
                                <div class="info-value">${channel.pid || 'N/A'}</div>
                            </div>
                            <div class="info-item">
                                <div class="info-label">Mode</div>
                                <div class="info-value">${channel.mode.toUpperCase()}</div>
                            </div>
                            <div class="info-item">
                                <div class="info-label">Restarts</div>
                                <div class="info-value">${channel.restart_count}</div>
                            </div>
                        </div>
                        <div class="channel-actions">
                            <button onclick="channelAction('${name}', 'start')">▶️ Start</button>
                            <button onclick="channelAction('${name}', 'restart')">🔄 Restart</button>
                            <button onclick="channelAction('${name}', 'stop')" class="danger">⏹️ Stop</button>
                        </div>
                    </div>
                `;
            }
        }

        async function channelAction(channel, action) {
            try {
                const response = await fetch(`/api/channels/${channel}/action`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ action })
                });
                if (response.ok) {
                    setTimeout(loadStatus, 1000);
                }
            } catch (error) {
                console.error('Error:', error);
            }
        }

        async function startAll() {
            await fetch('/api/channels/start-all', { method: 'POST' });
            setTimeout(loadStatus, 1000);
        }

        async function stopAll() {
            await fetch('/api/channels/stop-all', { method: 'POST' });
            setTimeout(loadStatus, 1000);
        }

        // Auto-refresh every 5 seconds
        loadStatus();
        setInterval(loadStatus, 5000);
    </script>
</body>
</html>
    """

@app.on_event("startup")
async def startup_event():
    import os
    try:
        actual_config = "C:\\itsptv\\config.yaml" if os.name == 'nt' else "/etc/itsptv/config.yaml"
        actual_workdir = "C:\\itsptv" if os.name == 'nt' else "/var/itsptv"
        
        init_engine(actual_config, actual_workdir)
        logger.info("✓ Engine initialized successfully")
    except Exception as e:
        logger.warning(f"Could not initialize engine: {e}")

# Run with: uvicorn web.app:app --host 0.0.0.0 --port 8080
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)