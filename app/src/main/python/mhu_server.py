#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mhu_server.py - MH34U Saved Editor: editor save MH4U + MH3U (item box, zenny; MH3U juga talisman) dengan antarmuka web (jalan di Termux)

Susunan file (taruh dalam satu folder bersama folder icon/):
  mhu_server.py  server web + tampilan; memilih modul game dari ukuran file save
  mh4u.py        modul MH4U (enkripsi, tata letak, daftar nama, ikon)
  mh3u.py        modul MH3U (tata letak, daftar nama, ikon, pergeseran ID)
  mh_common.py   bagian bersama (parser nama, ikon, grup)

Pakai:
  python mhu_server.py                    # lalu upload user1 lewat browser
  python mhu_server.py user1              # buka file langsung (Simpan menimpa + backup)
  python mhu_server.py user1 --names itemlist.txt --port 8080   (MH3U: --names3 itemlist3.txt)
Buka http://127.0.0.1:8080 di browser HP. Tutup game dulu.
Nama item MH4U (ID 0-1936) dan MH3U sudah tertanam; itemlist.txt / --names / --names3 akan menggantikannya bila ada.
Ikon item dibaca dari folder icon/ (sebelah file ini): MH4U-<Kategori>_Icon_<Warna>.png.
Opsi --lan membuka server ke WiFi (siapa pun di jaringan bisa mengedit; hati-hati).
"""
import argparse, json, os, struct, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from mh_common import *
import mh4u, mh3u

MODS = {"mh4u": mh4u, "mh3u": mh3u}  # dipilih otomatis dari ukuran file


LOCK = threading.Lock()
ST = {"raw": None, "plain": None, "path": None, "fname": "", "game": "mh4u"}


def MOD():
    return MODS[ST["game"]]


def load_save(raw, path, fname):
    game = next((k for k, v in MODS.items() if v.SIZE == len(raw)), None)
    if game is None:
        raise ValueError("Ukuran file %d tidak dikenali (MH4U %d, MH3U %d). Bukan file userX?" %
                         (len(raw), mh4u.SIZE, mh3u.SIZE))
    mod = MODS[game]
    plain = mod.decode(raw)
    mod.check(plain)
    ST.update(raw=raw, plain=plain, path=path, fname=fname, game=game)


# ------------------------------------------------------------ HTTP ---------
class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json", cache="no-store"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype + ("; charset=utf-8" if "text" in ctype or "json" in ctype else ""))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 5_000_000:
            raise ValueError("Terlalu besar.")
        return self.rfile.read(n)

    def state(self):
        ok = ST["plain"] is not None
        mod = MOD() if ok else mh4u
        meta = mod.meta_ui()
        ch = {}
        if ok and ST["game"] == "mh3u":
            ch = {"charms": mod.read_charms(ST["plain"]), "skills": {str(k): v for k, v in mod.SKILLS3.items()}, "skinfo": {str(k): v for k, v in mod.SKILL_INFO3.items()}, "chmax": mod.charm_cap(ST["plain"])}
        return {**ch, "loaded": ok, "fname": ST["fname"], "canSave": bool(ST["path"]),
                "game": ST["game"], "gname": mod.NAME, "maxs": mod.SLOTS, "maxid": mod.MAXID,
                "slots": mod.read_box(ST["plain"]) if ok else [], "names": mod.names_ui(),
                "zenny": mod.read_zenny(ST["plain"]) if ok else 0, "zmax": ZENNY_MAX,
                "ic": meta["ic"], "gr": meta["gr"], "groups": GROUPS}

    def do_GET(self):
        u = urlparse(self.path).path
        if u == "/":
            self.send(200, PAGE, "text/html")
        elif u == "/api/state":
            with LOCK:
                self.send(200, self.state())
        elif u.startswith("/icon/"):
            f = u[6:]
            fp = os.path.join(ICON_DIR, f)
            if ICON_RE.match(f) and os.path.isfile(fp):
                with open(fp, "rb") as fh:
                    self.send(200, fh.read(), "image/png", "public, max-age=86400")
            else:
                self.send(404, {"error": "ikon tidak ada"})
        else:
            self.send(404, {"error": "tidak ada"})

    def do_POST(self):
        u = urlparse(self.path)
        try:
            with LOCK:
                if u.path == "/api/load":
                    name = parse_qs(u.query).get("name", ["user1"])[0][:60]
                    load_save(self.body(), None, name)
                    self.send(200, self.state())
                elif u.path == "/api/names":
                    txt = self.body().decode("utf-8", "replace")
                    mod = MOD()
                    mod.set_names(txt)
                    meta = mod.meta_ui()
                    self.send(200, {"count": len(mod.names_ui()), "names": mod.names_ui(), "ic": meta["ic"], "gr": meta["gr"]})
                elif u.path in ("/api/save", "/api/export"):
                    if ST["plain"] is None:
                        raise ValueError("Belum ada file dimuat.")
                    req = json.loads(self.body())
                    kw = {}
                    if ST["game"] == "mh3u" and req.get("charms") is not None:
                        kw["charms"] = req["charms"]
                    out = MOD().build(ST["plain"], req["slots"], req.get("zenny"), **kw)
                    if u.path == "/api/export":
                        self.send(200, out, "application/octet-stream")
                    else:
                        if not ST["path"]:
                            raise ValueError("File dimuat lewat upload; pakai Unduh.")
                        bak = "%s.bak_%s" % (ST["path"], time.strftime("%Y%m%d_%H%M%S"))
                        open(bak, "wb").write(ST["raw"])
                        open(ST["path"], "wb").write(out)
                        ST["raw"] = out
                        ST["plain"] = MOD().decode(out)
                        self.send(200, {"ok": True, "backup": os.path.basename(bak)})
                else:
                    self.send(404, {"error": "tidak ada"})
        except Exception as e:
            self.send(400, {"error": str(e)})


PAGE = r"""<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>MH34U Saved Editor</title>
<style>
:root{--bg:#14120f;--card:#1e1b17;--cell:#2a2620;--cell2:#37322a;--bd:#3f392f;--tx:#f1ece2;--mu:#a39b8c;--ac:#e0a53a;--acx:#1a1408;--bad:#e0735a;--ok:#6cc47f}
@media(prefers-color-scheme:light){:root{--bg:#f1ece0;--card:#fffdf8;--cell:#e6dec9;--cell2:#d9cfb6;--bd:#cbbfa4;--tx:#2a2620;--mu:#7b7466;--ac:#a5701a;--acx:#fff;--bad:#b4472a;--ok:#2d7a3e}}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;font:15px/1.35 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--tx);padding:10px 10px 90px;max-width:780px;margin:auto}
button,input,select{font:inherit;color:inherit}
button{background:var(--ac);color:var(--acx);border:0;border-radius:9px;padding:8px 13px;font-weight:600;cursor:pointer}
button:disabled{opacity:.4}button.g{background:var(--cell);color:var(--tx);border:1px solid var(--bd);font-weight:500}
button.d{background:none;color:var(--bad);border:1px solid var(--bad)}
input,select{background:var(--cell);border:1px solid var(--bd);border-radius:9px;padding:8px 10px;min-width:0}
input[type=file]{width:100%}.mu{color:var(--mu)}small{color:var(--mu)}
.top{display:flex;align-items:center;gap:10px;margin:4px 0 10px}
.logo{width:44px;height:44px;flex:none;display:grid;place-items:center;background:linear-gradient(180deg,var(--cell2),var(--cell));border:1px solid var(--bd);border-radius:11px}
.logo img{width:32px;height:32px}.top h1{font-size:18px;margin:0;line-height:1.1}.top .f{flex:1;min-width:0}
#fn{font-size:12px;color:var(--mu);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
.card{background:var(--card);border:1px solid var(--bd);border-radius:13px;padding:11px;margin:8px 0}
.r{display:flex;gap:6px;align-items:center;margin:6px 0;flex-wrap:wrap}.r>.f{flex:1;min-width:120px}
.tabs{display:flex;gap:6px;margin:6px 0}.tabs button{flex:1;background:var(--cell);color:var(--tx);border:1px solid var(--bd);font-weight:500}
.tabs button.on{background:var(--ac);color:var(--acx);border-color:var(--ac);font-weight:700}
.bar{height:5px;background:var(--cell);border-radius:9px;overflow:hidden;margin:6px 0 2px}.bar i{display:block;height:100%;background:var(--ac);width:0}
.pager{display:flex;gap:6px;align-items:center;margin:8px 0}.pager select{flex:1;text-align:center}.pager button{padding:8px 14px}
/* ---------- grid inventory ---------- */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(56px,1fr));gap:5px}
.cell{position:relative;aspect-ratio:1;display:grid;place-items:center;padding:0;border-radius:9px;
 background:linear-gradient(180deg,var(--cell2),var(--cell));border:1px solid var(--bd);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.07),inset 0 -2px 0 rgba(0,0,0,.18);color:var(--tx);font-weight:400}
button.cell.f:hover,button.cell.t:hover{border-color:var(--ac)}button.cell.f:active{transform:scale(.95)}
.cell.e{background:var(--cell);opacity:.35;box-shadow:none}
.cell.add{border:1px dashed var(--ac);background:none;color:var(--ac);font-size:26px;font-weight:300;box-shadow:none}
.ic{width:48px;height:48px;image-rendering:pixelated;image-rendering:crisp-edges;display:block;pointer-events:none;-webkit-user-drag:none;user-select:none}
.bd{display:grid;place-items:center;border-radius:8px;border:2px solid var(--c);color:var(--c);
 background:color-mix(in srgb,var(--c) 14%,transparent);font:700 11px/1 ui-monospace,monospace;letter-spacing:.5px;pointer-events:none}
.q{position:absolute;right:4px;bottom:2px;font:800 13px/1 system-ui,sans-serif;color:#fff;pointer-events:none;
 text-shadow:-1px -1px 0 #000,1px -1px 0 #000,-1px 1px 0 #000,1px 1px 0 #000,0 0 3px #000}
.cell.t .q{bottom:auto;top:3px}.q.mx{color:#ffd45a}.cell.own .q{color:#bfe9c9}
/* katalog */
.grid.cat{grid-template-columns:repeat(auto-fill,minmax(78px,1fr))}
.cell.t{aspect-ratio:auto;grid-template-rows:auto auto;align-content:start;justify-items:center;gap:3px;padding:7px 3px 5px;min-height:92px}
.cell.t small{font-size:10.5px;line-height:1.15;text-align:center;max-height:2.4em;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;word-break:break-word;color:var(--tx);opacity:.85}
.cell.t.sel{border-color:var(--ac);box-shadow:0 0 0 2px var(--ac),inset 0 1px 0 rgba(255,255,255,.07)}
.cell.t.sel::after{content:"✓";position:absolute;left:4px;top:2px;font-size:13px;font-weight:800;color:var(--ac)}
.chips{display:flex;gap:6px;overflow-x:auto;padding:2px 0 8px;scrollbar-width:thin}
.chips button{flex:none;background:var(--cell);color:var(--tx);border:1px solid var(--bd);font-weight:500;padding:6px 11px;border-radius:99px;font-size:13px}
.chips button.on{background:var(--ac);color:var(--acx);border-color:var(--ac);font-weight:700}
.chips button span{opacity:.6;margin-left:4px;font-size:11px}
/* bar bawah & sheet */
.dock{position:fixed;left:0;right:0;bottom:0;z-index:20;padding:10px calc(10px + env(safe-area-inset-right)) calc(10px + env(safe-area-inset-bottom)) calc(10px + env(safe-area-inset-left));
 background:var(--card);border-top:1px solid var(--bd);box-shadow:0 -6px 20px rgba(0,0,0,.35)}
.dock .in{max-width:780px;margin:auto;display:flex;gap:6px;align-items:center}.dock .in>b{flex:1;min-width:0}
.dock input{width:68px;text-align:center}
.sheet{position:fixed;inset:0;z-index:40;background:rgba(0,0,0,.55);display:flex;align-items:flex-end;justify-content:center}
.sheet[hidden]{display:none}
.sh{width:100%;max-width:440px;background:var(--card);border:1px solid var(--bd);border-radius:18px 18px 0 0;padding:16px 16px calc(16px + env(safe-area-inset-bottom))}
@media(min-width:600px){.sheet{align-items:center}.sh{border-radius:18px}}
.sh .hd{display:flex;gap:14px;align-items:center}.sh .big{width:96px;height:96px;flex:none;display:grid;place-items:center;border-radius:14px;
 background:linear-gradient(180deg,var(--cell2),var(--cell));border:1px solid var(--bd)}.sh .big .ic{width:96px;height:96px}
.sh .big .bd{font-size:22px}.sh h2{margin:0 0 3px;font-size:18px;line-height:1.2}
.step{display:flex;gap:6px;margin:16px 0 10px}.step input{flex:1;text-align:center;font-size:20px;font-weight:700;width:0}
.step button{padding:8px 10px;min-width:44px}
#msg{position:fixed;left:10px;right:10px;top:10px;z-index:60;max-width:760px;margin:auto;padding:10px 12px;border-radius:11px;background:var(--card);border:1px solid var(--bd);box-shadow:0 6px 24px rgba(0,0,0,.4);display:none}
details{margin:8px 0}summary{cursor:pointer;color:var(--mu)}
.chr{display:flex;align-items:center;gap:10px;width:100%;text-align:left;margin:5px 0;padding:9px 11px;background:linear-gradient(180deg,var(--cell2),var(--cell));color:var(--tx);border:1px solid var(--bd);font-weight:400;border-radius:11px}
.chr:hover{border-color:var(--ac)}.chn{flex:none;min-width:34px;color:var(--mu);font:700 12px ui-monospace,monospace}
.chs{flex:1;min-width:0;line-height:1.3}.chm{flex:none;font-size:12px;color:var(--mu);text-align:right}
.sd{font-size:12.5px;line-height:1.4;color:var(--mu);margin:-2px 0 12px;padding:0 2px}.sd b{color:var(--tx);font-weight:600}.sd i{opacity:.8}.sd .st{margin-top:4px;font-size:11.5px;opacity:.85}.sd .st .on{color:var(--tx);font-weight:600}
.fld{display:flex;flex-direction:column;gap:3px;flex:1;min-width:110px}.fld small{font-size:12px}
.sh.cs{max-width:480px;max-height:92vh;overflow:auto}#cw{color:var(--bad);min-height:1.2em}
</style></head><body>
<div id="msg"></div>
<div class="top"><div class="logo"><img src="/icon/MH4U-Box_Icon_Yellow.png" alt="" style="image-rendering:pixelated"></div>
<div class="f"><h1 id="ttl">MH34U Saved Editor</h1><span id="fn">belum ada file</span></div>
<button id="sv" hidden>Simpan</button><button id="dl" class="g" hidden>Unduh</button></div>

<div class="card" id="ld"><b>Muat save</b><div class="r"><input type="file" id="fl" class="f"></div>
<small>Pilih file <code>user1</code> (MH4U atau MH3U, salinan dari folder save Citra / app; dikenali otomatis dari ukuran file).</small></div>

<div id="app" hidden>
<div class="card" id="g3" hidden><small>Mode MH3U: item box dan zenny bisa diedit. Nama item MH3U sudah bawaan; ID di sini = ID yang tersimpan di file save (daftar nama sudah disesuaikan dengan screenshot game). Ikon memakai set MH4U (kategori + warna dipilih otomatis), jadi bisa sedikit berbeda dari ikon asli game; item tanpa ikon yang cocok tampil sebagai lencana teks. Entri bernama DUMMY adalah slot kosong di data game: jangan dipakai.</small></div>
<div class="card"><div class="r"><b class="f">Zenny</b><input id="zn" type="number" min="0" max="9999999" inputmode="numeric" style="width:150px;text-align:right"><button id="zmx" class="g">Maks</button></div>
<small>Batas game 9.999.999. Nilai lebih besar ditolak.</small></div>
<div class="tabs"><button id="t1" class="on">Isi Box</button><button id="t2">Tambah Item</button><button id="t3" hidden>Talisman</button></div>

<div id="p1">
 <div class="card">
  <div class="r"><input id="q" class="f" placeholder="Cari nama / ID di box"><button id="srt" class="g" title="Urutkan berdasarkan ID">Urut ID</button><button id="all" class="g">Semua 99</button></div>
  <div class="bar"><i id="bar"></i></div><small id="cnt"></small>
  <div class="pager"><button id="pv" class="g">‹</button><select id="pg"></select><button id="nx" class="g">›</button></div>
  <div id="grid" class="grid"></div>
 </div>
</div>

<div id="p2" hidden>
 <div class="card">
  <div class="r"><input id="cq" class="f" placeholder="Cari nama / ID (mis. potion, bomb, 225)"></div>
  <div class="chips" id="chips"></div>
  <div class="r"><button id="pall" class="g">Pilih semua hasil</button><button id="pclr" class="g">Kosongkan pilihan</button></div>
  <div class="r"><b id="selc2" class="f">0 item dipilih</b><input id="n3" type="number" min="1" max="99" value="99" style="width:70px"><button id="seladd2" disabled>Tambah</button></div>
  <div id="cat" class="grid cat"></div>
  <div class="r"><button id="more" class="g f" hidden>Tampilkan lagi</button></div>
 </div>
 <div class="card"><details><summary>Tambah lewat ID / ganti daftar nama</summary>
  <div class="r"><input id="ids" class="f" placeholder="mis. 8,9,20-30"><input id="n1" type="number" min="1" max="99" value="99" style="width:70px"><button id="ad">Tambah</button></div>
  <small>ID yang sudah ada: jumlahnya diubah. ID 1-<span id="mx">1935</span>.</small>
  <div class="r"><input type="file" id="nf" class="f"></div>
  <small>Daftar nama bawaan sudah terpasang; boleh diganti dengan <code>itemlist.txt</code> sendiri. Ikon baru cukup ditaruh di folder <code>icon/</code> lalu restart server.</small>
 </details></div>
</div>
</div>

<div id="p3" hidden>
 <div class="card">
  <div class="r"><input id="chq" class="f" placeholder="Cari skill atau nomor (mis. guard, 12)"><button id="chadd">+ Baru</button></div>
  <div class="bar"><i id="chbar"></i></div><small id="chcnt"></small>
  <div id="chlist"></div>
 </div>
 <div class="card"><small>Ketuk talisman untuk mengubah skill, poin (boleh negatif), slot, dan rarity. Perubahan baru berlaku di file setelah Simpan/Unduh. Menghapus talisman menggeser yang setelahnya; kalau talisman yang terpasang ikut bergeser, pasang ulang di game. Semua 126 skill (ID 01-7E) sudah ada namanya; ID juga bisa diketik langsung (hex).</small></div>
</div>
<div class="dock" id="selbar" hidden><div class="in"><b id="selc"></b><input id="n2" type="number" min="1" max="99" value="99"><button id="seladd">Tambah</button><button id="selx" class="g">Batal</button></div></div>
<div class="dock" id="replbar" hidden><div class="in"><b id="replt"></b><button id="replx" class="g">Batal</button></div></div>

<div class="sheet" id="sheet" hidden><div class="sh">
 <div class="hd"><div class="big" id="si"></div><div class="f" style="min-width:0"><h2 id="sn"></h2><small id="sd"></small></div></div>
 <div class="step"><button class="g" data-d="-10">−10</button><button class="g" data-d="-1">−1</button><input id="sc" type="number" min="1" max="99" inputmode="numeric"><button class="g" data-d="1">+1</button><button class="g" data-d="10">+10</button></div>
 <div class="r"><button id="s99" class="g f">Maks (99)</button><button id="srep" class="g f">Ganti item</button></div>
 <div class="r"><button id="sdel" class="d f">Hapus dari box</button><button id="sok" class="f">Selesai</button></div>
</div></div>

<div class="sheet" id="csheet" hidden><div class="sh cs">
 <h2 id="cht"></h2><small id="chd"></small>
 <div class="r"><div class="fld"><small>Skill 1</small><select id="cs1"></select></div><div class="fld" style="flex:none;min-width:0;width:72px"><small>ID (hex)</small><input id="ci1" maxlength="2" style="text-align:center"></div></div>
 <div class="step" style="margin:8px 0"><button class="g" data-c="1" data-d="-5">−5</button><button class="g" data-c="1" data-d="-1">−1</button><input id="cp1" type="number" min="-127" max="127" inputmode="numeric"><button class="g" data-c="1" data-d="1">+1</button><button class="g" data-c="1" data-d="5">+5</button></div>
 <div class="sd" id="sd1"></div>
 <div class="r"><div class="fld"><small>Skill 2</small><select id="cs2"></select></div><div class="fld" style="flex:none;min-width:0;width:72px"><small>ID (hex)</small><input id="ci2" maxlength="2" style="text-align:center"></div></div>
 <div class="step" style="margin:8px 0"><button class="g" data-c="2" data-d="-5">−5</button><button class="g" data-c="2" data-d="-1">−1</button><input id="cp2" type="number" min="-127" max="127" inputmode="numeric"><button class="g" data-c="2" data-d="1">+1</button><button class="g" data-c="2" data-d="5">+5</button></div>
 <div class="sd" id="sd2"></div>
 <div class="r"><div class="fld"><small>Slot dekorasi</small><select id="csl"><option>0</option><option>1</option><option>2</option><option>3</option></select></div>
  <div class="fld"><small>Rarity</small><select id="cra"><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option><option>6</option><option>7</option><option>8</option><option>9</option><option>10</option></select></div></div>
 <div class="r"><select id="cpre" class="f"></select><button id="capp" class="g">Pakai preset</button></div>
 <small id="cw"></small>
 <div class="r"><button id="cdup" class="g f">Duplikat</button><button id="cdel" class="d f">Hapus</button><button id="cok" class="f">Selesai</button></div>
</div></div>

<script>
const $=id=>document.getElementById(id);
let slots=[],names=[],ic=[],gr=[],GL=[],GM={},dirty=false,can=false,fname='user1',zenny=0;const ZMAX=9999999;
let page=0,flt='',cq='',cg='all',clim=120,sel=new Set(),repl=-1,cur=-1;
const PS=100;let MAXS=1400,MAXID=1935;
const nm=i=>names[i]||('Item #'+i);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const gm=id=>GM[gr[id]]||GM.misc||{l:'',s:'?',c:'#999'};
function badge(id,px){const g=gm(id);return '<span class="bd" style="--c:'+g.c+';width:'+px+'px;height:'+px+'px">'+g.s+'</span>'}
function icon(id,px){const k=ic[id];if(!k)return badge(id,Math.round(px*.85));const p=k.split('|');
 return '<img class="ic" draggable="false" width="'+px+'" height="'+px+'" data-id="'+id+'" src="/icon/'+(/^MH[34]U-/.test(p[0])?p[0]:'MH4U-'+p[0])+'_Icon_'+p[1]+'.png" alt="">'}
addEventListener('error',e=>{const t=e.target;if(t&&t.tagName==='IMG'&&t.dataset&&t.dataset.id){const s=document.createElement('span');s.innerHTML=badge(+t.dataset.id,Math.round(t.width*.85));t.replaceWith(s.firstChild)}},true);
function msg(t,bad){const m=$('msg');m.textContent=t;m.style.display='block';m.style.color=bad?'var(--bad)':'var(--ok)';clearTimeout(msg.t);msg.t=setTimeout(()=>m.style.display='none',4200)}
async function api(p,opt){const r=await fetch(p,opt);if(!r.ok){let e='Gagal';try{e=(await r.json()).error}catch(_){}throw new Error(e)}return r}
function setDirty(){dirty=true;$('fn').textContent=fname+' •'}
function setMeta(s){names=s.names||names;ic=s.ic||ic;gr=s.gr||gr;if(s.groups){GM={};s.groups.forEach(g=>GM[g[0]]={l:g[1],s:g[2],c:g[3]});GL=s.groups}}
function apply(s){setMeta(s);if(!s.loaded)return;slots=s.slots;zenny=s.zenny||0;$('zn').value=zenny;MAXS=s.maxs||1400;MAXID=s.maxid||1935;$('mx').textContent=MAXID;$('ttl').textContent='MH34U Saved Editor';$('g3').hidden=s.game!=='mh3u';document.querySelector('#p2 details').open=false;can=s.canSave;fname=s.fname||'user1';dirty=false;
 $('ld').hidden=true;$('app').hidden=false;$('dl').hidden=false;$('t3').hidden=s.game!=='mh3u';charms=s.charms||[];SK=s.skills||{};SI=s.skinfo||{};CHMAX=s.chmax||406;if(s.game!=='mh3u')tab(1);render();renderCat();renderCh()}

/* ---------- tab Isi Box ---------- */
function boxIdx(){const q=flt.trim().toLowerCase();if(!q)return null;const o=[];
 for(let i=0;i<slots.length;i++){const id=slots[i][0];if(nm(id).toLowerCase().includes(q)||String(id)===q)o.push(i)}return o}
function cell(i){
 if(i<slots.length){const s=slots[i],id=s[0],c=s[1];
  return '<button class="cell f" data-i="'+i+'" title="'+esc(nm(id))+' (ID '+id+') ×'+c+'">'+icon(id,48)+'<b class="q'+(c>=99?' mx':'')+'">'+c+'</b></button>'}
 if(i===slots.length)return '<button class="cell add" data-add="1" title="Tambah item">+</button>';
 return '<div class="cell e"></div>'}
function render(){
 $('fn').textContent=fname+(dirty?' •':'');$('sv').hidden=!can;
 $('cnt').textContent=slots.length+' / '+MAXS+' slot terpakai';$('bar').style.width=(slots.length/MAXS*100)+'%';
 const idx=boxIdx(),total=idx?idx.length:MAXS,pages=Math.max(1,Math.ceil(total/PS));if(page>=pages)page=pages-1;if(page<0)page=0;
 let h='';
 if(idx){for(const i of idx.slice(page*PS,page*PS+PS))h+=cell(i);if(!idx.length)h='<p class="mu">Tidak ada item yang cocok.</p>'}
 else for(let i=page*PS;i<Math.min(MAXS,page*PS+PS);i++)h+=cell(i);
 $('grid').innerHTML=h;
 let o='';for(let p=0;p<pages;p++){const a=idx?Math.min(PS,idx.length-p*PS):Math.max(0,Math.min(PS,slots.length-p*PS));
  o+='<option value="'+p+'"'+(p===page?' selected':'')+'>Box '+(p+1)+' / '+pages+'  ·  '+a+' item</option>'}
 $('pg').innerHTML=o;$('pv').disabled=page<=0;$('nx').disabled=page>=pages-1}
function goPage(p){page=p;render();$('grid').scrollIntoView({block:'nearest'})}
$('pv').onclick=()=>goPage(page-1);$('nx').onclick=()=>goPage(page+1);$('pg').onchange=e=>goPage(+e.target.value);
$('q').oninput=e=>{flt=e.target.value;page=0;render()};
$('grid').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
 if(b.dataset.add){tab(2);return}if(b.dataset.i!==undefined)openSheet(+b.dataset.i)});
$('all').onclick=()=>{if(confirm('Ubah jumlah semua item di box jadi 99?')){slots.forEach(s=>s[1]=99);setDirty();render()}};
$('srt').onclick=()=>{if(confirm('Urutkan semua item di box berdasarkan ID?')){slots.sort((a,b)=>a[0]-b[0]);setDirty();render()}};

/* ---------- sheet edit ---------- */
function openSheet(i){cur=i;updSheet();$('sheet').hidden=false}
function closeSheet(){$('sheet').hidden=true;cur=-1}
function updSheet(){const s=slots[cur],id=s[0];$('si').innerHTML=icon(id,96);$('sn').textContent=nm(id);
 $('sd').textContent='ID '+id+' · Slot '+(cur+1)+' · '+gm(id).l;$('sc').value=s[1]}
function setCount(v){if(cur<0)return;v=Math.min(99,Math.max(1,parseInt(v)||1));slots[cur][1]=v;$('sc').value=v;setDirty();render()}
$('sheet').addEventListener('click',e=>{if(e.target===$('sheet'))closeSheet()});
document.querySelectorAll('.step [data-d]').forEach(b=>b.onclick=()=>setCount(slots[cur][1]+ +b.dataset.d));
$('sc').onchange=e=>setCount(e.target.value);$('s99').onclick=()=>setCount(99);$('sok').onclick=closeSheet;
$('sdel').onclick=()=>{slots.splice(cur,1);closeSheet();setDirty();render();renderCat()};
$('srep').onclick=()=>{repl=cur;closeSheet();sel.clear();tab(2)};
addEventListener('keydown',e=>{if(e.key==='Escape')closeSheet()});

/* ---------- tab Tambah Item ---------- */
const real=i=>{const n=names[i];return n&&!/^d(ummy|mmy)\b/i.test(n)&&n!=='Invalid Message'&&n!=='(None)'&&n!=='--------'&&!['(No Mask)','BBQ with Mask','Sharpen w/ Mask','Return via Mask'].includes(n)};
function match(i,withG){if(!real(i))return false;if(withG&&cg!=='all'&&(gr[i]||'misc')!==cg)return false;
 const q=cq.trim().toLowerCase();return !q||names[i].toLowerCase().includes(q)||String(i)===q}
function renderCat(){
 const have=new Map();slots.forEach(s=>have.set(s[0],s[1]));
 const cnt={},L=[];let tot=0;
 for(let i=1;i<=MAXID;i++){if(!match(i,false))continue;tot++;const g=gr[i]||'misc';cnt[g]=(cnt[g]||0)+1;if(cg==='all'||g===cg)L.push(i)}
 let c='<button data-g="all" class="'+(cg==='all'?'on':'')+'">Semua<span>'+tot+'</span></button>';
 GL.forEach(g=>{if(cnt[g[0]])c+='<button data-g="'+g[0]+'" class="'+(cg===g[0]?'on':'')+'">'+esc(g[1])+'<span>'+cnt[g[0]]+'</span></button>'});
 $('chips').innerHTML=c;
 let h='';for(const i of L.slice(0,clim)){const own=have.has(i);
  h+='<button class="cell t'+(sel.has(i)?' sel':'')+(own?' own':'')+'" data-id="'+i+'" title="'+esc(nm(i))+' (ID '+i+')">'+icon(i,48)+
   (own?'<b class="q">'+have.get(i)+'</b>':'')+'<small>'+esc(nm(i))+'</small></button>'}
 $('cat').innerHTML=h||'<p class="mu">Tidak ada item yang cocok.</p>';$('more').hidden=L.length<=clim;
 $('more').textContent='Tampilkan lagi ('+(L.length-clim)+')';renderBars();renderCat.L=L}
function renderBars(){
 $('selbar').hidden=!(sel.size&&repl<0);$('selc').textContent=sel.size+' item dipilih';$('selc2').textContent=sel.size+' item dipilih';$('seladd2').disabled=!(sel.size&&repl<0);
 $('replbar').hidden=repl<0;if(repl>=0&&slots[repl])$('replt').textContent='Ganti slot '+(repl+1)+' ('+nm(slots[repl][0])+') – pilih item baru'}
function add(ids,c){let a=0,u=0,f=0;for(const id of ids){const k=slots.findIndex(x=>x[0]===id);
 if(k>=0){slots[k][1]=c;u++}else if(slots.length<MAXS){slots.push([id,c]);a++}else f++}
 setDirty();render();renderCat();msg('Ditambah '+a+', diubah '+u+(f?', '+f+' dilewati (box penuh)':'')+'. Jangan lupa Simpan/Unduh.')}
$('cq').oninput=e=>{cq=e.target.value;clim=120;renderCat()};
$('chips').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;cg=b.dataset.g;clim=120;renderCat()});
$('more').onclick=()=>{clim+=240;renderCat()};
$('cat').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const id=+b.dataset.id;
 if(repl>=0){const k=slots.findIndex(x=>x[0]===id);if(k>=0&&k!==repl){msg('Item itu sudah ada di slot '+(k+1)+'.',1);return}
  slots[repl][0]=id;const at=repl;repl=-1;setDirty();render();renderCat();tab(1);openSheet(at);return}
 sel.has(id)?sel.delete(id):sel.add(id);b.classList.toggle('sel');renderBars()});
$('pall').onclick=()=>{(renderCat.L||[]).slice(0,500).forEach(i=>sel.add(i));renderCat()};
$('pclr').onclick=()=>{sel.clear();renderCat()};
$('selx').onclick=()=>{sel.clear();renderCat()};$('replx').onclick=()=>{repl=-1;renderBars()};
const cnt1=el=>Math.min(99,Math.max(1,parseInt(el.value)||99));
$('seladd').onclick=()=>{add([...sel],cnt1($('n2')));sel.clear();renderCat()};
$('seladd2').onclick=()=>{if(!sel.size)return;add([...sel],cnt1($('n3')));sel.clear();renderCat()};
function parseIds(t){const o=[];for(const p of t.split(',')){const s=p.trim();if(!s)continue;const m=s.match(/^(\d+)(?:-(\d+))?$/);if(!m)throw new Error('Format ID salah: '+s);
 const a=+m[1],b=m[2]?+m[2]:a;if(a<1||b>MAXID||a>b)throw new Error('ID harus 1-'+MAXID);for(let i=a;i<=b;i++)o.push(i);if(o.length>MAXS)throw new Error('Terlalu banyak')}return o}
$('ad').onclick=()=>{try{add(parseIds($('ids').value),cnt1($('n1')))}catch(x){msg(x.message,1)}};


/* ---------- tab Talisman (MH3U) ---------- */
let charms=[],SK={},SI={},CHMAX=406,ccur=-1,chq='';
const PRE=[['Auto-Guard +10 / Guard +15',[0x25,10,0x23,15]],['Evade Dist +15 / Evasion +15',[0x20,15,0x1F,15]],['Wide-Range +20 / FastCharge +10',[0x52,20,0x11,10]],['Attack +20 / Defense +20',[0x0B,20,0x0C,20]],['Gluttony +15 / Carving +15',[0x55,15,0x60,15]],['Sharpness +15 / Handicraft +15',[0x32,15,0x33,15]],['Expert +15 / Attack +15',[0x12,15,0x0B,15]],['Normal S+ +15 / Pierce S+ +15',[0x40,15,0x41,15]],['Gathering +15 / Carving +15',[0x5A,15,0x60,15]],['Guts +15 / Spirit +15',[0x76,15,0x70,15]]];
const CH3=()=>$('t3').hidden?undefined:charms;
const hx=n=>n.toString(16).toUpperCase().padStart(2,'0');
const skn=id=>id===0?'(kosong)':(SK[id]||('Skill 0x'+hx(id)+' (?)'));
const skd=(id,p)=>{if(!id)return'';const s=SI[id];if(!s)return'Keterangan belum tersedia.';const T=s.t||[];
 if(!T.length)return esc(s.g||'Keterangan belum tersedia.')+(s.u?' <i>(perkiraan)</i>':'');
 let act=null;T.forEach(t=>{if(p>0?(t[0]>0&&t[0]<=p):(p<0&&t[0]<0&&t[0]>=p)){if(!act||Math.abs(t[0])>Math.abs(act[0]))act=t}});
 const pos=T.filter(t=>t[0]>0),neg=T.filter(t=>t[0]<0);let h;
 if(act)h='<b>'+esc(act[1])+'</b> · '+esc(act[2]);
 else if(p===0)h='Poin 0: tidak ada efek.';
 else if(p>0)h=pos.length?'Belum aktif, butuh minimal +'+Math.min(...pos.map(t=>t[0]))+'.':'Tidak ada efek positif.';
 else h=neg.length?'Belum aktif, butuh −'+Math.min(...neg.map(t=>-t[0]))+' atau lebih rendah.':'Poin minus tidak berefek (skill ini tidak punya versi negatif).';
 const L=[...T].sort((a,b)=>(b[0]>0)-(a[0]>0)||Math.abs(a[0])-Math.abs(b[0]));
 return h+'<div class="st">'+L.map(t=>'<span'+(t===act?' class="on"':'')+'>'+(t[0]>0?'+':'−')+Math.abs(t[0])+' '+esc(t[1])+'</span>').join(' · ')+'</div>'};
const sgn=p=>(p>0?'+':'')+p;
function renderCh(){
 $('chcnt').textContent=charms.length+' / '+CHMAX+' talisman';$('chbar').style.width=(charms.length/CHMAX*100)+'%';
 const q=chq.trim().toLowerCase();let h='';
 charms.forEach((c,i)=>{const t=skn(c[2])+' '+skn(c[4]);if(q&&!t.toLowerCase().includes(q)&&String(i+1)!==q)return;
  h+='<button class="chr" data-i="'+i+'"><span class="chn">#'+(i+1)+'</span><span class="chs"><b>'+esc(skn(c[2]))+' '+sgn(c[3])+'</b>'+(c[4]?'<br>'+esc(skn(c[4]))+' '+sgn(c[5]):'')+'</span><span class="chm">R'+c[1]+' · '+c[0]+' slot</span></button>'});
 $('chlist').innerHTML=h||'<p class="mu">Tidak ada talisman yang cocok.</p>'}
function skOpts(){let o='<option value="0">(kosong)</option>';Object.entries(SK).sort((a,b)=>a[0]-b[0]).forEach(([k,v])=>o+='<option value="'+k+'">'+hx(+k)+' · '+esc(v)+'</option>');return o}
function updCs(){const c=charms[ccur];if(!c)return;
 [1,2].forEach(k=>{const id=c[k*2];$('cs'+k).innerHTML=skOpts()+((id&&!SK[id])?'<option value="'+id+'">'+esc(skn(id))+'</option>':'');$('cs'+k).value=id;$('ci'+k).value=hx(id);$('cp'+k).value=c[k*2+1];$('sd'+k).innerHTML=skd(id,c[k*2+1])});
 $('csl').value=c[0];$('cra').value=c[1];$('cht').textContent='Talisman #'+(ccur+1);$('chd').textContent=(c[6]>=0?'Sudah ada di save':'Baru, belum tersimpan');
 $('cw').textContent=(Math.abs(c[3])>20||Math.abs(c[5])>20)?'Poin di atas 20 belum diuji di game; kalau talisman aneh, kembalikan ke nilai wajar.':'';renderCh()}
function openCs(i){ccur=i;$('cpre').innerHTML=PRE.map((p,k)=>'<option value="'+k+'">'+esc(p[0])+'</option>').join('');updCs();$('csheet').hidden=false}
function closeCs(){$('csheet').hidden=true;ccur=-1}
function setSk(k,id){const c=charms[ccur];c[k*2]=id;if(id===0)c[k*2+1]=0;else if(c[k*2+1]===0)c[k*2+1]=10;setDirty();updCs()}
function setPt(k,v){const c=charms[ccur];v=Math.min(127,Math.max(-127,parseInt(v)||0));c[k*2+1]=v;setDirty();updCs()}
[1,2].forEach(k=>{
 $('cs'+k).onchange=e=>setSk(k,+e.target.value);
 $('ci'+k).onchange=e=>{const t=e.target.value.trim();if(!/^[0-9a-fA-F]{1,2}$/.test(t)){msg('ID skill: hex 00-FF.',1);updCs();return}setSk(k,parseInt(t,16))};
 $('cp'+k).onchange=e=>setPt(k,e.target.value)});
document.querySelectorAll('#csheet .step [data-c]').forEach(b=>b.onclick=()=>{const k=+b.dataset.c;setPt(k,charms[ccur][k*2+1]+ +b.dataset.d)});
$('csl').onchange=e=>{charms[ccur][0]=+e.target.value;setDirty();updCs()};
$('cra').onchange=e=>{charms[ccur][1]=+e.target.value;setDirty();updCs()};
$('capp').onclick=()=>{const p=PRE[+$('cpre').value][1],c=charms[ccur];c[2]=p[0];c[3]=p[1];c[4]=p[2];c[5]=p[3];setDirty();updCs()};
$('cok').onclick=closeCs;$('csheet').addEventListener('click',e=>{if(e.target===$('csheet'))closeCs()});
$('cdup').onclick=()=>{if(charms.length>=CHMAX){msg('Talisman penuh.',1);return}const c=charms[ccur].slice();c[6]=-1;charms.push(c);setDirty();openCs(charms.length-1);msg('Diduplikat jadi #'+charms.length)};
$('cdel').onclick=()=>{if(!confirm('Hapus talisman #'+(ccur+1)+'? Talisman setelahnya bergeser satu nomor; kalau yang terpasang ikut bergeser, pasang ulang di game.'))return;charms.splice(ccur,1);closeCs();setDirty();renderCh()};
$('chadd').onclick=()=>{if(charms.length>=CHMAX){msg('Talisman penuh ('+CHMAX+').',1);return}charms.push([0,10,0x25,10,0x23,15,-1]);setDirty();openCs(charms.length-1)};
$('chq').oninput=e=>{chq=e.target.value;renderCh()};
$('chlist').addEventListener('click',e=>{const b=e.target.closest('button');if(b)openCs(+b.dataset.i)});
addEventListener('keydown',e=>{if(e.key==='Escape')closeCs()});

/* ---------- zenny ---------- */
function setZ(v){v=Math.min(ZMAX,Math.max(0,parseInt(v)||0));zenny=v;$('zn').value=v;setDirty()}
$('zn').onchange=e=>setZ(e.target.value);$('zmx').onclick=()=>setZ(ZMAX);

/* ---------- umum ---------- */
function tab(n){$('p1').hidden=n!==1;$('p2').hidden=n!==2;$('p3').hidden=n!==3;$('t1').className=n===1?'on':'';$('t2').className=n===2?'on':'';$('t3').className=n===3?'on':'';
 if(n===1&&repl>=0){repl=-1}renderBars();scrollTo(0,0)}
$('t1').onclick=()=>tab(1);$('t2').onclick=()=>tab(2);$('t3').onclick=()=>tab(3);
$('fl').onchange=async e=>{const f=e.target.files[0];if(!f)return;try{const r=await api('/api/load?name='+encodeURIComponent(f.name),{method:'POST',body:await f.arrayBuffer()});apply(await r.json());msg('File dimuat.')}catch(x){msg(x.message,1)}};
$('nf').onchange=async e=>{const f=e.target.files[0];if(!f)return;try{const r=await api('/api/names',{method:'POST',body:await f.text()});setMeta(await r.json());render();renderCat();msg('Nama dimuat: '+names.length)}catch(x){msg(x.message,1)}};
$('sv').onclick=async()=>{try{const r=await api('/api/save',{method:'POST',body:JSON.stringify({slots,zenny,charms:CH3()})});const j=await r.json();charms.forEach((c,i)=>c[6]=i);dirty=false;render();msg('Tersimpan. Backup: '+j.backup)}catch(x){msg(x.message,1)}};
$('dl').onclick=async()=>{try{const r=await api('/api/export',{method:'POST',body:JSON.stringify({slots,zenny,charms:CH3()})});const b=await r.blob();const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=fname;a.click();dirty=false;render();msg('File diunduh.')}catch(x){msg(x.message,1)}};
window.onbeforeunload=()=>dirty?'x':undefined;
api('/api/state').then(r=>r.json()).then(apply);
</script></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("save", nargs="?")
    ap.add_argument("--names")
    ap.add_argument("--names3")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--lan", action="store_true")
    a = ap.parse_args()
    mh4u.init(a.names or ("itemlist.txt" if os.path.exists("itemlist.txt") else None))
    mh3u.init(a.names3 or ("itemlist3.txt" if os.path.exists("itemlist3.txt") else None))
    scan_icons()
    mh4u.build_meta()
    mh3u.build_meta3()
    print("Ikon:", sum(len(v) for v in AVAIL.values()), "file MH4U,", sum(len(v) for v in AVAIL3.values()), "file MH3U (folder: %s)" % ICON_DIR)
    if a.save:
        load_save(open(a.save, "rb").read(), a.save, os.path.basename(a.save))
        print("Save dimuat:", a.save)
    host = "0.0.0.0" if a.lan else "127.0.0.1"
    print("Buka di browser: http://127.0.0.1:%d   (Ctrl+C untuk berhenti)" % a.port)
    ThreadingHTTPServer((host, a.port), H).serve_forever()


if __name__ == "__main__":
    main()
