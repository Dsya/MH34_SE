# -*- coding: utf-8 -*-
"""Peluncur server lokal untuk app Android (dipanggil dari MainActivity lewat Chaquopy)."""
import threading

_port = 0


def start(icon_dir):
    global _port
    if _port:
        return _port
    import mh_common
    mh_common.ICON_DIR = icon_dir  # harus sebelum import mhu_server (from mh_common import *)
    import mh4u, mh3u
    import mhu_server as S
    S.ICON_DIR = icon_dir
    mh4u.init(None)
    mh3u.init(None)
    mh_common.scan_icons()
    mh4u.build_meta()
    mh3u.build_meta3()
    srv = S.ThreadingHTTPServer(("127.0.0.1", 0), S.H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    _port = srv.server_address[1]
    return _port
