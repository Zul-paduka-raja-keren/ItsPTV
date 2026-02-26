"""
ItsPTV Test Pattern Generator
Generates a professional broadcast test pattern with channel name, clock, and color bars
Usage: python testbar.py --channel news --port 1935 --resolution 1920x1080 --fps 30
"""

import subprocess
import argparse
import sys
import os
from datetime import datetime


def build_test_pattern_command(
    channel: str,
    rtmp_port: int,
    resolution: str,
    fps: int,
    bitrate: str,
    output_type: str,  # rtmp or srt
    srt_port: int,
) -> list:
    """Build FFmpeg command for ItsPTV branded test pattern"""

    width, height = resolution.split('x')
    w, h = int(width), int(height)

    # Font size based on resolution
    font_large = max(48, h // 15)
    font_medium = max(32, h // 22)
    font_small = max(24, h // 30)

    # Color bar heights
    bar_height = int(h * 0.70)
    sub_bar_height = int(h * 0.085)
    bottom_height = h - bar_height - sub_bar_height

    # ============================================================
    # FILTER COMPLEX: Build the full test pattern
    # ============================================================
    # 7 SMPTE color bars: white, yellow, cyan, green, magenta, red, blue
    bar_colors = [
        "color=c=0xBEBEBE",   # 75% White
        "color=c=0xBEBE00",   # 75% Yellow
        "color=c=0x00BEBE",   # 75% Cyan
        "color=c=0x00BE00",   # 75% Green
        "color=c=0xBE00BE",   # 75% Magenta
        "color=c=0xBE0000",   # 75% Red
        "color=c=0x0000BE",   # 75% Blue
    ]

    bar_w = w // 7
    last_bar_w = w - bar_w * 6  # last bar gets remaining pixels

    fc = []  # filter_complex parts
    inputs = []

    # --- Generate 7 color bars ---
    for i, color in enumerate(bar_colors):
        bw = last_bar_w if i == 6 else bar_w
        fc.append(f"[0:v]{color}:size={bw}x{bar_height}:rate={fps}[bar{i}]")
        inputs.append(f"[bar{i}]")

    # Stack bars horizontally
    fc.append(f"{''.join(inputs)}hstack=inputs=7[bars]")

    # --- Sub bars (reverse SMPTE sub bars) ---
    sub_colors = [
        ("0x0000BE", bar_w),        # Blue
        ("0x131313", bar_w),        # Near-black
        ("0xBE00BE", bar_w),        # Magenta
        ("0x131313", bar_w),        # Near-black
        ("0x00BEBE", bar_w),        # Cyan
        ("0x131313", bar_w),        # Near-black
        ("0xBEBEBE", last_bar_w),   # White
    ]
    sub_inputs = []
    for i, (c, bw) in enumerate(sub_colors):
        fc.append(f"[0:v]color=c={c}:size={bw}x{sub_bar_height}:rate={fps}[sub{i}]")
        sub_inputs.append(f"[sub{i}]")
    fc.append(f"{''.join(sub_inputs)}hstack=inputs=7[subbars]")

    # --- Bottom bar: black with ItsPTV branding ---
    fc.append(f"[0:v]color=c=0x0a0a0a:size={w}x{bottom_height}:rate={fps}[bottom_bg]")

    # --- Stack all three sections vertically ---
    fc.append("[bars][subbars][bottom_bg]vstack=inputs=3[base]")

    # --- Overlay: Clock (live timestamp) ---
    clock_y = bar_height + sub_bar_height + (bottom_height // 2) - font_large
    fc.append(
        f"[base]drawtext="
        f"fontsize={font_large}:"
        f"fontcolor=white:"
        f"fontfile=/Windows/Fonts/consola.ttf:"
        f"text='%{{localtime\\:%H\\:%M\\:%S}}':"
        f"x=(w-text_w)/2:"
        f"y={clock_y}:"
        f"shadowcolor=black:shadowx=2:shadowy=2"
        f"[with_clock]"
    )

    # --- Overlay: Channel name (large, top-left on bars) ---
    fc.append(
        f"[with_clock]drawtext="
        f"fontsize={font_medium}:"
        f"fontcolor=white:"
        f"fontfile=/Windows/Fonts/arialbd.ttf:"
        f"text='▶  {channel.upper()}':"
        f"x=30:"
        f"y=30:"
        f"shadowcolor=black:shadowx=3:shadowy=3:"
        f"box=1:boxcolor=black@0.5:boxborderw=10"
        f"[with_channel]"
    )

    # --- Overlay: ItsPTV branding (bottom center) ---
    brand_y = bar_height + sub_bar_height + (bottom_height // 2) - font_small // 2
    fc.append(
        f"[with_channel]drawtext="
        f"fontsize={font_small}:"
        f"fontcolor=0x888888:"
        f"fontfile=/Windows/Fonts/arial.ttf:"
        f"text='ItsPTV  •  SIGNAL TEST  •  {resolution}@{fps}fps':"
        f"x=(w-text_w)/2:"
        f"y={brand_y + font_large + 10}:"
        f"[with_brand]"
    )

    # --- Overlay: Resolution / bitrate info (top right) ---
    fc.append(
        f"[with_brand]drawtext="
        f"fontsize={font_small}:"
        f"fontcolor=white@0.8:"
        f"fontfile=/Windows/Fonts/consola.ttf:"
        f"text='{resolution} | {bitrate}':"
        f"x=w-text_w-30:"
        f"y=30:"
        f"shadowcolor=black:shadowx=2:shadowy=2:"
        f"box=1:boxcolor=black@0.4:boxborderw=8"
        f"[with_info]"
    )

    # --- Overlay: Date ---
    date_str = datetime.now().strftime("%A, %d %B %Y")
    fc.append(
        f"[with_info]drawtext="
        f"fontsize={font_small}:"
        f"fontcolor=white@0.9:"
        f"fontfile=/Windows/Fonts/arial.ttf:"
        f"text='%{{localtime\\:%A\\, %d %B %Y}}':"
        f"x=(w-text_w)/2:"
        f"y={clock_y - font_small - 10}:"
        f"shadowcolor=black:shadowx=2:shadowy=2"
        f"[final]"
    )

    filter_complex = ";".join(fc)

    # ============================================================
    # BUILD FULL FFMPEG COMMAND
    # ============================================================
    if output_type == 'rtmp':
        output_url = f"rtmp://127.0.0.1:{rtmp_port}/live/{channel}"
        output_format = ['-f', 'flv', output_url]
    else:  # srt
        output_url = f"srt://127.0.0.1:{srt_port}?mode=caller"
        output_format = ['-f', 'mpegts', output_url]

    cmd = [
        'ffmpeg',
        # Null video source (just a clock base)
        '-f', 'lavfi', '-i', f'color=c=black:size={w}x{h}:rate={fps}',
        # Audio: 1kHz test tone
        '-f', 'lavfi', '-i', 'sine=frequency=1000:sample_rate=48000',
        # Apply filter complex
        '-filter_complex', filter_complex,
        '-map', '[final]',
        '-map', '1:a',
        # Encode
        '-c:v', 'libx264',
        '-preset', 'veryfast',
        '-tune', 'zerolatency',
        '-b:v', bitrate,
        '-g', str(fps * 2),
        '-sc_threshold', '0',
        '-c:a', 'aac',
        '-b:a', '128k',
        '-ar', '48000',
        '-ac', '2',
        # Stream loop
        '-re',
        *output_format,
    ]

    return cmd


def main():
    parser = argparse.ArgumentParser(
        description='ItsPTV Test Pattern Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Stream test pattern ke channel 'news' via RTMP
  python testbar.py --channel news --port 1935

  # Stream ke SRT port
  python testbar.py --channel sports --output srt --srt-port 9000

  # HD 1080p60
  python testbar.py --channel events --resolution 1920x1080 --fps 60

  # SD quality
  python testbar.py --channel lobby --resolution 1280x720 --bitrate 1500k
        """
    )

    parser.add_argument('--channel', '-c', default='test',
                        help='Channel name (default: test)')
    parser.add_argument('--port', '-p', type=int, default=1935,
                        help='RTMP port (default: 1935)')
    parser.add_argument('--resolution', '-r', default='1920x1080',
                        help='Resolution WxH (default: 1920x1080)')
    parser.add_argument('--fps', '-f', type=int, default=30,
                        help='Frames per second (default: 30)')
    parser.add_argument('--bitrate', '-b', default='2500k',
                        help='Video bitrate (default: 2500k)')
    parser.add_argument('--output', '-o', choices=['rtmp', 'srt'], default='rtmp',
                        help='Output type: rtmp or srt (default: rtmp)')
    parser.add_argument('--srt-port', type=int, default=9000,
                        help='SRT port when using --output srt (default: 9000)')
    parser.add_argument('--dry-run', action='store_true',
                        help='Print FFmpeg command without running')

    args = parser.parse_args()

    # Header
    print("=" * 60)
    print("  ItsPTV Test Pattern Generator")
    print("=" * 60)
    print(f"  Channel    : {args.channel.upper()}")
    print(f"  Resolution : {args.resolution} @ {args.fps}fps")
    print(f"  Bitrate    : {args.bitrate}")
    print(f"  Output     : {args.output.upper()}")
    if args.output == 'rtmp':
        print(f"  Target     : rtmp://127.0.0.1:{args.port}/live/{args.channel}")
    else:
        print(f"  Target     : srt://127.0.0.1:{args.srt_port}")
    print("=" * 60)
    print()

    cmd = build_test_pattern_command(
        channel=args.channel,
        rtmp_port=args.port,
        resolution=args.resolution,
        fps=args.fps,
        bitrate=args.bitrate,
        output_type=args.output,
        srt_port=args.srt_port,
    )

    if args.dry_run:
        print("FFmpeg command:")
        print(" \\\n  ".join(cmd))
        return

    print(f"  Streaming test pattern to channel '{args.channel}'...")
    print(f"  Press Ctrl+C to stop\n")

    try:
        process = subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n\n  Test pattern stopped.")
    except FileNotFoundError:
        print("\n  ERROR: FFmpeg not found! Install FFmpeg first.")
        print("  Download: https://www.gyan.dev/ffmpeg/builds/")
        sys.exit(1)


if __name__ == '__main__':
    main()
