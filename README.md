# iptv-check

Check IPTV m3u playlists before you add them to your player.
A stream that responds is not a stream that plays: this tool fetches
the playlist AND the first segment, so dead or scrambled lines show up.

## Usage
    python3 iptv_check.py list.m3u --limit 50
    python3 iptv_check.py https://example.com/list.m3u

Stdlib only, Python 3.10+. MIT.
