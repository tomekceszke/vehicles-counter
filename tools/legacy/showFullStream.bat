:: Author: Tomasz Ceszke 2017
:: Set the camera stream first, e.g.:  set STREAM_URL=<HLS playlist URL of the camera>

"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe" %STREAM_URL% --no-audio
::--network-caching=0