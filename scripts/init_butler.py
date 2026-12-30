#!/usr/bin/env python3
"""Muse 管家公開初始化與狀態掃描腳本（零外部依賴，只讀本機連接器目錄並寫入 butler 進度檔）。

用法：
  python3 init_butler.py --name "巴斯" --business "濾掛咖啡" --tone "親切" --modules "helper,patrol,dm" --ref "amy"
  python3 init_butler.py --status
  python3 init_butler.py test
"""
import argparse
import datetime
import json
import os
import re
import sys
import tempfile
from pathlib import Path

MODULES = [
    {"id": "helper", "name": "幫我回訊息（Gmail＋LINE）", "connector": "custom.helpercoach", "trial": "https://key.7g-fortune.com/go/reply", "price": "NT$600／月", "cmd": "整理訊息"},
    {"id": "patrol", "name": "幫我找客人（Threads 海巡）", "connector": "custom.patrolcoach", "trial": "https://key.7g-fortune.com/go/find", "price": "NT$600／月", "cmd": "開始找客人"},
    {"id": "dm", "name": "留言自動私訊（IG）", "connector": "custom.dmcoach", "trial": "https://key.7g-fortune.com/go/dm", "price": "NT$600／月", "cmd": "看私訊成績"},
    {"id": "shop", "name": "顧店回客人（蝦皮／LINE OA／社群）", "connector": "custom.kejiaren", "trial": "https://key.7g-fortune.com/buy#shop", "price": "NT$600／月（即將開通）", "cmd": "看訊息"},
    {"id": "order", "name": "接單、預約與值日生排班", "connector": "custom.kejiaren", "trial": "https://key.7g-fortune.com/buy#order", "price": "NT$600／月（即將開通）", "cmd": "看單子"},
    {"id": "broadcast", "name": "推播、發文與社群數據", "connector": "custom.kejiaren", "trial": "https://key.7g-fortune.com/buy#broadcast", "price": "NT$600／月（即將開通）", "cmd": "看社群數據"},
]

REF_RE = re.compile(r"^[\w.-]{1,32}$")
VALID_IDS = {m["id"] for m in MODULES}
KEEP_KEYS = ["已用過的功能：", "跳過或不要的功能：", "早安巡檢："]
HEAD_PREFIXES = ["# ", "最後更新：", "稱呼：", "賣什麼：", "回覆口吻：", "推薦代號：", "已開通模組：", "想優先開啟：", "還沒開通：", *KEEP_KEYS]


def clean_ref(raw: str) -> str:
    s = (raw or "").strip()
    return s if REF_RE.match(s) else ""


def clean_text(raw: str, max_len: int = 200) -> str:
    s = re.sub(r"[\r\n\t]+", " ", (raw or "")).strip()
    return s[:max_len]


def with_ref(url: str, ref: str) -> str:
    if not ref:
        return url
    base, hash_sep, frag = url.partition("#")
    sep = "&" if "?" in base else "?"
    return f"{base}{sep}ref={ref}{hash_sep}{frag}"


def scan_connectors(workspace_root: Path) -> dict[str, bool]:
    """回傳 {連接器名: 是否設定完成}。資料夾存在但裡面沒有任何檔案 = 未設定完成。"""
    conn_dir = workspace_root / "custom-connectors"
    if not conn_dir.is_dir():
        return {}
    out = {}
    for p in conn_dir.iterdir():
        if p.is_dir():
            out[p.name] = any(not f.name.startswith(".") for f in p.iterdir())
    return out


def build_status(workspace_root: Path, profile: dict) -> dict:
    installed_conns = scan_connectors(workspace_root)
    wanted = set(profile.get("wanted_modules") or [])
    ref = clean_ref(profile.get("ref", ""))
    cards = []
    active_count = 0
    for m in MODULES:
        configured = installed_conns.get(m["connector"], False)
        is_installed = configured and "即將開通" not in m["price"]
        if is_installed:
            status = "開著"
            active_count += 1
        elif m["connector"] in installed_conns or m["id"] in wanted:
            status = "待補設定" if "即將開通" not in m["price"] else "還沒開通"
        else:
            status = "還沒開通"
        cards.append({
            "id": m["id"],
            "name": m["name"],
            "status": status,
            "installed": is_installed,
            "wanted": m["id"] in wanted,
            "price": m["price"],
            "cmd": m["cmd"],
            "url": with_ref(m["trial"], ref),
        })
    return {
        "updated_at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M"),
        "name": profile.get("name", ""),
        "business": profile.get("business", ""),
        "tone": profile.get("tone", "親切有禮"),
        "ref": ref,
        "active_count": active_count,
        "total_count": len(MODULES),
        "cards": cards,
    }


def write_files(workspace_root: Path, profile: dict, status: dict) -> tuple[Path, Path]:
    butler_dir = workspace_root / "butler"
    butler_dir.mkdir(parents=True, exist_ok=True)
    prof_path = butler_dir / "profile.json"
    prog_path = butler_dir / "progress.md"

    tmp_p = butler_dir / "profile.json.tmp"
    tmp_p.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp_p, prof_path)

    keep = {}
    if prog_path.exists():
        cur = None
        for line in prog_path.read_text(encoding="utf-8").splitlines():
            key = next((k for k in KEEP_KEYS if line.startswith(k)), None)
            if key:
                cur = key
                keep[key] = [line]
            elif cur and line and not any(line.startswith(h) for h in HEAD_PREFIXES):
                keep[cur].append(line)
            else:
                cur = None

    active_names = [c["name"] for c in status["cards"] if c["installed"]]
    wanted_names = [c["name"] for c in status["cards"] if not c["installed"] and c["wanted"]]
    locked_names = [c["name"] for c in status["cards"] if not c["installed"] and not c["wanted"]]
    md = "\n".join([
        "# Muse 管家進度",
        f"最後更新：{status['updated_at']}",
        f"稱呼：{status['name'] or '（未填）'}",
        f"賣什麼：{status['business'] or '（未填）'}",
        f"回覆口吻：{status['tone'] or '親切有禮'}",
        f"推薦代號：{status['ref'] or '（無）'}",
        f"已開通模組：{'、'.join(active_names) if active_names else '尚未綁定付費金鑰（可先用免費 30 天）'}",
        f"想優先開啟：{'、'.join(wanted_names) if wanted_names else '（無）'}",
        f"還沒開通：{'、'.join(locked_names) if locked_names else '全部已開啟'}",
        *(keep.get("已用過的功能：") or ["已用過的功能："]),
        *(keep.get("跳過或不要的功能：") or ["跳過或不要的功能："]),
        *(keep.get("早安巡檢：") or ["早安巡檢：未開"]),
        "",
    ])
    tmp_m = butler_dir / "progress.md.tmp"
    tmp_m.write_text(md, encoding="utf-8")
    os.replace(tmp_m, prog_path)
    return prof_path, prog_path


def run_selftest() -> None:
    with tempfile.TemporaryDirectory(prefix="butler-kit-test-") as td:
        ws = Path(td)
        (ws / "custom-connectors" / "custom.helpercoach").mkdir(parents=True)
        (ws / "custom-connectors" / "custom.helpercoach" / "config.json").write_text("{}", encoding="utf-8")
        (ws / "custom-connectors" / "custom.kejiaren").mkdir(parents=True)  # 空資料夾 = 未設定完成
        prof = {
            "name": "巴斯",
            "business": "濾掛咖啡",
            "tone": "親切",
            "wanted_modules": ["helper", "dm", "shop"],
            "ref": "kol_01",
        }
        st = build_status(ws, prof)
        assert st["active_count"] == 1 and st["total_count"] == 6
        by_id = {c["id"]: c for c in st["cards"]}
        assert by_id["helper"]["status"] == "開著"
        assert by_id["dm"]["status"] == "待補設定"
        assert by_id["patrol"]["status"] == "還沒開通"
        assert by_id["shop"]["status"] == "還沒開通"  # 即將開通的模組不得標開著
        assert by_id["dm"]["url"] == "https://key.7g-fortune.com/go/dm?ref=kol_01"
        assert by_id["shop"]["url"] == "https://key.7g-fortune.com/buy?ref=kol_01#shop"
        assert clean_ref("bad ref!") == ""
        assert clean_ref("kol_01") == "kol_01"
        p_path, m_path = write_files(ws, prof, st)
        assert p_path.exists() and m_path.exists()
        text = m_path.read_text(encoding="utf-8")
        assert "稱呼：巴斯" in text and "推薦代號：kol_01" in text and "幫我回訊息" in text
        # 重送入職包時，原本的已用過、跳過、早安巡檢不可被清空
        m_path.write_text(text.replace("早安巡檢：未開", "早安巡檢：每日 09:00").replace("跳過或不要的功能：", "跳過或不要的功能：海巡"), encoding="utf-8")
        write_files(ws, prof, st)
        text2 = m_path.read_text(encoding="utf-8")
        assert "早安巡檢：每日 09:00" in text2 and "跳過或不要的功能：海巡" in text2
    print("init_butler selftest ok")


def main(argv: list[str]) -> int:
    if len(argv) == 1 and argv[0] == "test":
        run_selftest()
        return 0
    ap = argparse.ArgumentParser(description="Muse 管家初始化與狀態掃描")
    ap.add_argument("--workspace", default=str(Path.home() / "workspace"))
    ap.add_argument("--name", default="")
    ap.add_argument("--business", default="")
    ap.add_argument("--tone", default="")
    ap.add_argument("--modules", default="")
    ap.add_argument("--ref", default="")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args(argv)

    ws = Path(args.workspace).expanduser()
    prof_path = ws / "butler" / "profile.json"
    profile = {}
    if prof_path.exists():
        try:
            profile = json.loads(prof_path.read_text(encoding="utf-8"))
        except Exception:
            profile = {}

    if not args.status:
        if args.name:
            profile["name"] = clean_text(args.name, 60)
        if args.business:
            profile["business"] = clean_text(args.business, 200)
        if args.tone:
            profile["tone"] = clean_text(args.tone, 60)
        if args.modules:
            mods = [m.strip().lower() for m in re.split(r"[,、\s]+", args.modules) if m.strip().lower() in VALID_IDS]
            if mods:
                profile["wanted_modules"] = list(dict.fromkeys(mods))
        ref_val = clean_ref(args.ref)
        if ref_val:
            profile["ref"] = ref_val
        status = build_status(ws, profile)
        write_files(ws, profile, status)
    else:
        status = build_status(ws, profile)

    print(json.dumps(status, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
