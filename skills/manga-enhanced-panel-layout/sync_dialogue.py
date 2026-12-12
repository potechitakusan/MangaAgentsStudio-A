"""字コンテやネーム案に確定原文を反映し、直接作画・通読・別組版へ同じ版を渡す。"""
import argparse
import json
from pathlib import Path
import subprocess
import sys


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"{path.name} のキーが重複しています（{key}）")
            result[key] = value
        return result
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def local(path):
    if path.is_absolute() or not path.resolve().is_relative_to(Path.cwd().resolve()):
        raise ValueError("作品内の相対パスを指定してください")
    return path


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def dialogue(lines, key, seen, where):
    if not isinstance(key, str) or not key.strip() or key not in lines or key in seen:
        raise ValueError(f"{where} の文字番号が未指定・未登録または重複しています")
    seen.add(key)
    line = lines[key]
    who, text = line["who"], line["text"]
    if any(not isinstance(s, str) or not s.strip() for s in (who, text)):
        raise ValueError(f"{where} の話者または本文が空です")
    return who, text


def direct_page(data, lines, number):
    """字コンテから作画用の下書きだけを作る。制作メモや未開示の情報は転記しない。"""
    mode = data["direct"]
    panels = data.get("panels")
    if (mode not in ("page", "panels") or "proposals" in data or "adopted" in data
            or "balloons" in data or not isinstance(panels, list) or not panels):
        raise ValueError(f"ページ{number} は direct に page または panels、panels に読み順のコマを指定してください")
    selected, seen, art, page = {}, set(), [], []
    if mode == "page":
        direction = data.get("direction", "右から左、上から下へ。セリフは縦書き上詰め。")
        if not isinstance(direction, str) or not direction.strip():
            raise ValueError(f"ページ{number} の direction に読む向きと文字の指示が必要です")
        page = [f"全{len(panels)}コマの漫画１ページ。{direction}",
                "以下の順で描き、指定の原文だけを表示。コマ番号・話者名・制作指示は描かない。"]
    for order, panel in enumerate(panels, 1):
        where = f"ページ{number} コマ{order}"
        if (not isinstance(panel, dict) or not isinstance(panel.get("art"), str)
                or not panel["art"].strip() or not isinstance(panel.get("lines", []), list)
                or "balloons" in panel):
            raise ValueError(f"{where} に描く内容 art と、必要な場合は文字番号の配列 lines を指定してください")
        visual = panel["art"].strip()
        art.append(visual)
        if mode == "page":
            page.append(f"\n{order}コマ目　{visual}")
            if not panel.get("lines"):
                page.append("文字なし")
        for i, key in enumerate(panel.get("lines", []), 1):
            who, text = dialogue(lines, key, seen, where)
            selected[key] = dict(page=number, panel=order, order=i, who=who, text=text)
            if mode == "page":
                page.append(f"{who}「{text}」")
    draft = "\n".join(page) + "\n" if mode == "page" else art
    return selected, draft


def compile_page(data, lines, number):
    """入力順がページ順。異なる案で同じ発言を別のコマに置ける。"""
    layouts = data.get("proposals", [data])
    adopted = data.get("adopted", 1 if len(layouts) == 1 else None)
    if type(adopted) is not int or not 1 <= adopted <= len(layouts):
        raise ValueError(f"ページ{number} の採用案 adopted を確認してください")
    selected = {}
    for choice, layout in enumerate(layouts, 1):
        panels = {p["index"]: p for p in layout["panels"]}
        if (not panels or len(panels) != len(layout["panels"])
                or any(type(i) is not int for i in panels)
                or set(panels) != set(range(1, len(panels) + 1))):
            raise ValueError(f"ページ{number} 案{choice} のコマ番号を1から重複のない連番にしてください")
        seen = set()
        orders = {}
        for b in layout.get("balloons", []):
            key = b.get("id")
            where = f"ページ{number} 案{choice} コマ{b.get('panel')} 文字番号{key}"
            if type(b.get("panel")) is not int or b["panel"] not in panels:
                raise ValueError(f"{where} のコマが不明です")
            who, text = dialogue(lines, key, seen, where)
            panel = panels[b["panel"]]
            figures = panel.get("figures") or []
            fallback = panel.get("figure_names") or []
            names = [f.get("who") or (fallback[i] if i < len(fallback) else None)
                     for i, f in enumerate(figures)] or fallback
            if b.get("speaker") not in ("off-panel", "narration") and b.get("kind") != "caption_box":
                if who in names:
                    b["speaker"] = names.index(who) + 1
                elif any(names):
                    raise ValueError(f"{where} の話者「{who}」が人物にいません。画面外なら speaker を off-panel にしてください")
                elif b.get("who") and b["who"] != who:
                    raise ValueError(f"{where} の話者が変わりました。人物としっぽを確認してください")
            count = len("".join(text.split()))
            b.update(text=text, who=who, amount="short" if count <= 10 else "medium" if count <= 30 else "long")
            if choice == adopted:
                orders[b["panel"]] = orders.get(b["panel"], 0) + 1
                selected[key] = dict(page=number, panel=b["panel"], order=orders[b["panel"]], who=who, text=text)
    return selected


def cell(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "\\|").replace("\n", "<br>")


def location(entry):
    if not entry:
        return "なし"
    order = f"{entry['order']}番目 " if "order" in entry else ""
    return f"p{entry['page']} コマ{entry['panel']} {order}{cell(entry['who'])}「{cell(entry['text'])}」"


def run(args):
    out = local(args.out)
    if out.exists():
        raise ValueError("出力先は未作成の版フォルダにしてください")
    lines = read_json(local(args.source))["lines"]
    previous = read_json(local(args.previous / "selected.json")) if args.previous else {}
    pages, records, drafts = [], {}, {}
    for number, path in enumerate(args.pages, 1):
        data = read_json(local(path))
        if "direct" in data:
            selected, drafts[number] = direct_page(data, lines, number)
        else:
            selected = compile_page(data, lines, number)
        repeated = records.keys() & selected.keys()
        if repeated:
            raise ValueError(f"採用案の文字番号が別ページと重複しています {sorted(repeated)}")
        records.update(selected)
        pages.append(data)
    out.mkdir(parents=True)
    save(out / "selected.json", records)
    table = ["# 採用案の確定セリフ", "", "|ページ|コマ|文字番号|話者|原文|", "|---|---|---|---|---|"]
    for key, r in sorted(records.items(), key=lambda item: (item[1]["page"], item[1]["panel"])):
        table.append("|" + "|".join(map(cell, [r["page"], r["panel"], key, r["who"], r["text"]])) + "|")
    if args.previous:
        table += ["", "## 前版から変わった箇所（作画済みの画像は別途照合）", ""]
        for key in sorted(records.keys() | previous.keys()):
            before = previous.get(key)
            after = records.get(key)
            if before and after and "order" not in before:
                # 旧版で順序の記録がない場合、順番だけの変更を推測しない。
                after = {k: v for k, v in after.items() if k != "order"}
            if after == before:
                continue
            table.append(f"- {cell(key)}　{location(before)} → {location(records.get(key))}")
    unused = sorted(lines.keys() - records.keys())
    if unused:
        table += ["", "採用案で使わない文字番号　" + "、".join(unused)]
    (out / "dialogue.md").write_text("\n".join(table) + "\n", encoding="utf-8")
    paths, numbers = [], []
    for number, page in enumerate(pages, 1):
        if number in drafts:
            draft = drafts[number]
            if page["direct"] == "page":
                (out / f"page-{number:03}-prompt.txt").write_text(draft, encoding="utf-8")
            else:
                save(out / f"page-{number:03}-art.json", draft)
            continue
        path = out / f"page-{number:03}.json"
        save(path, page)
        paths.append(path)
        numbers.append(str(number))
    def call(script, *argv):
        subprocess.run([sys.executable, str(Path(__file__).with_name(script)), *map(str, argv)], check=True)
    if args.reader and paths:
        mapping = ["--page-numbers", ",".join(numbers)] if drafts else []
        call("render.py", "--reader", "--out", out / "reader", *mapping, *paths)
    for path in paths:
        if args.sheets:
            call("render.py", path, path.with_suffix(".png"), "--sheet")
        if args.canvas:
            call("export_kit_layout.py", path, "--canvas", *args.canvas, "--output", out / path.stem,
                 *(["--color"] if args.color else []))
    print(f"{out.as_posix()} に {len(pages)} ページ、採用した文字 {len(records)} 件を書き出しました")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", type=Path, default=Path("docs/production/dialogue.json"))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--previous", type=Path, help="変更箇所を比べる直前の版フォルダ")
    ap.add_argument("--reader", action="store_true", help="通読用ネームも出力")
    ap.add_argument("--sheets", action="store_true", help="ページ別の比較図も出力")
    ap.add_argument("--canvas", nargs=2, type=int, metavar=("幅", "高さ"), help="採用案の配置と参照画像も出力")
    ap.add_argument("--color", action="store_true", help="カラー作画の背景指示を使用")
    ap.add_argument("pages", nargs="+", type=Path, help="ページ別のネーム案または作画用字コンテを読む順に指定")
    args = ap.parse_args()
    if args.canvas and min(args.canvas) < 1:
        ap.error("幅と高さは正の整数で指定してください")
    try:
        run(args)
    except (ValueError, KeyError, TypeError, AttributeError, OSError, subprocess.CalledProcessError) as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    main()
