"""字コンテの読み順で見える状態と参照候補を表示する。制作メモは別に読む。"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PureWindowsPath


def text(value, field):
    if not isinstance(value, str) or not value.strip() or len(value.splitlines()) != 1:
        raise ValueError(f"{field} は空でない１行の文字列にしてください")
    return value.strip()


def local_path(root: Path, value: str) -> Path:
    name = text(value, "パス")
    if Path(name).anchor or PureWindowsPath(name).anchor or ":" in name:
        raise ValueError("作品フォルダからの相対パスを指定してください")
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"作品フォルダ内にファイルがありません　{name}")
    return path


def point(value) -> tuple[int, int]:
    if (not isinstance(value, list) or len(value) != 2
            or any(type(n) is not int or n < 1 for n in value)):
        raise ValueError("ページとコマは１以上の整数で指定してください。at の例は [2, 1] です")
    return tuple(value)


def unique_fields(fields):
    result = {}
    for key, value in fields:
        key = text(key, "項目名")
        if key in result:
            raise ValueError(f"同じ項目が重複しています　{key}")
        result[key] = value
    return result


def parse(root: Path, spec: dict, notes_only: bool = False):
    if not isinstance(spec, dict) or set(spec) - {"appearance", "states", "props", "notes"}:
        raise ValueError("記録には states、props、appearance、notes を使えます")
    if any(not isinstance(group, dict) for group in spec.values()) or not any(spec.values()):
        raise ValueError("名前をキーにして少なくとも１件の記録を入れてください")
    # 見える状態と制作側だけの事情は、出力に使う前に分ける。
    if notes_only:
        people, subjects = {}, spec.get("notes", {})
    else:
        people = spec.get("appearance", {})
        subjects = dict(spec.get("states", {}))
        props = spec.get("props", {})
        if subjects.keys() & props.keys():
            raise ValueError("同じ項目を states と props の両方に登録できません")
        subjects.update(props)

    roles = {}

    def image(value, role):
        path = local_path(root, value)
        if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            raise ValueError(f"参照画像は PNG・JPEG・WebP を指定してください　{value}")
        # 別名で保存した同じ画像を、外見や違う状態の資料に兼用させない。
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(65536), b""):
                digest.update(chunk)
        if roles.setdefault(digest.digest(), role) != role:
            raise ValueError(f"同じ参照画像を複数の役割に使っています。対象別に切り抜いてください　{value}")
        return path.relative_to(root).as_posix()

    appearance = {who: image(path, ("外見", who)) for who, path in people.items()}
    tracks = {}
    allowed = {"at", "state"} if notes_only else {"at", "state", "avoid", "adopted"}
    for name, events in subjects.items():
        if not isinstance(events, list) or not events:
            raise ValueError(f"{name} の初期状態と変化を１つの配列にまとめてください")
        timeline = tracks[name] = []
        state = None
        for event in events:
            if not isinstance(event, dict) or set(event) - allowed:
                raise ValueError(f"{name} の各記録に使える項目は {'、'.join(sorted(allowed))} です")
            if notes_only and "state" not in event:
                raise ValueError(f"{name} の制作メモには at と state が必要です")
            at = point(event.get("at"))
            if timeline and at <= timeline[-1][0]:
                raise ValueError(f"{name} は読み順に並べ、同じコマの記録を１件にまとめてください")
            if "state" in event:
                state = (text(event["state"], "state"), text(event["avoid"], "avoid") if "avoid" in event else "")
            elif not state or "avoid" in event or "adopted" not in event:
                raise ValueError(f"{name} の初回・変化時は state、参照だけの追加時は adopted が必要です")
            sample = image(event["adopted"], ("状態", name, state)) if "adopted" in event else None
            timeline.append((at, state, sample))
    return appearance, tracks


def spans_for(history, page, order):
    # ページ冒頭に引き継ぐ状態と途中の変化点だけを残す。参照画像を足すだけのコマでは区切らない。
    spans = []
    for (p, n), state, _ in history:
        if p > page or (p == page and order is not None and n > order):
            break
        start = order or (1 if p < page else n)
        if spans and spans[-1][0] == start:
            spans[-1] = (start, state)
        elif not spans or spans[-1][1] != state:
            spans.append((start, state))
    for i, (start, state) in enumerate(spans):
        end = spans[i + 1][0] - 1 if i + 1 < len(spans) else order
        if end is None:
            label = f"{start}コマ目以降"
        else:
            label = f"{start}コマ目" if start == end else f"{start}〜{end}コマ目"
        yield label, state


def instructions(root: Path, spec: dict, page: int, order: int | None, selected: list[str],
                 notes_only: bool = False) -> str:
    # ページ一括作画では、同じページの途中から参照を取らない。
    cutoff = point([page, 1 if order is None else order])
    appearance, tracks = parse(root, spec, notes_only)
    names = dict.fromkeys(selected or tracks)
    lines = [f"{page}ページ" + (f"　{order}コマ目" if order else "　ページ全体")]
    if appearance:
        lines.append("【人物の固定特徴】その場面で変わる要素は引き継がない")
        lines.extend(f"{who}　{path}" for who, path in appearance.items())
    lines.append("【制作メモ】生成先や初見の読み手に渡さない" if notes_only
                 else "【画面に見える状態】画面に入る対象だけに適用する")
    header_length = len(lines)
    for name in names:
        if name not in tracks:
            raise ValueError(f"表示対象に指定した項目がありません　{name}")
        history = tracks[name]
        for label, state in spans_for(history, page, order):
            current, avoid = state
            lines.append(f"{label}　{name}　{current}")
            if notes_only:
                continue
            if avoid:
                lines.append(f"　元の位置（{avoid}）に同じ対象を残さない")
            for at, previous, sample in reversed(history):
                if sample and at < cutoff and previous == state:
                    lines.append(f"　この状態専用の参照候補　{sample}（{at[0]}ページ{at[1]}コマ目）")
                    break
            else:
                lines.append("　同じ状態の採用画像なし。上の指定だけで描く")
    if header_length == len(lines):
        lines.append("この時点に該当する記録はありません")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", default="docs/production/prop-states.json", help="状態を記録したJSON")
    parser.add_argument("--page", required=True, type=int, help="ページ番号")
    parser.add_argument("--order", type=int, help="コマの読み順。省略するとページ全体")
    parser.add_argument("--subject", "--prop", action="append", default=[], help="表示する項目名。複数指定可")
    parser.add_argument("--notes-only", action="store_true", help="制作側だけの事情を単独で表示")
    args = parser.parse_args()
    root = Path.cwd().resolve()
    try:
        spec = json.loads(local_path(root, args.spec).read_text(encoding="utf-8-sig"),
                          object_pairs_hook=unique_fields)
        print(instructions(root, spec, args.page, args.order, args.subject, args.notes_only))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
