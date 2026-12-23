# iptv-check

Check IPTV m3u playlists before you add them to your player.
A stream that responds is not a stream that plays: this tool fetches
the playlist AND the first segment, so dead or scrambled lines show up.

把 IPTV m3u 源加进播放器之前先验一遍。
能响应不等于能播：本工具会抓播放列表和第一段分片，
死线、加扰花屏线当场现形。

## Usage / 用法

```bash
# check first 20 channels / 默认查前 20 个台
python3 iptv_check.py list.m3u

# check a remote playlist, all channels, 16 parallel
# 查远程源，全部频道，16 并发
python3 iptv_check.py https://example.com/list.m3u --limit 0 --workers 16

# write a cleaned playlist with only playable channels
# 输出清洗版 m3u，只留真能播的台
python3 iptv_check.py list.m3u --limit 0 --out clean.m3u

# machine-readable output / JSON 输出
python3 iptv_check.py list.m3u --json
```

## Status / 状态

| Status | Meaning |
|---|---|
| `OK` | Playlist and first segment fetched / 列表和首分片都抓到 |
| `WARN` | Playlist responds but segment fails or is empty (often scrambled) / 列表通但分片失败或为空（多为加扰） |
| `FAIL` | Unreachable, timeout, DNS/TLS error / 连不上、超时或解析失败 |

Stdlib only, Python 3.10+. No pip install needed.
纯标准库，Python 3.10+，不用装任何包。

MIT.
