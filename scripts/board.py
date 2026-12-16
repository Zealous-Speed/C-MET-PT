"""Render a marked issue from this repository's GitHub Issues."""

import json
import os
import re
from itertools import count, zip_longest
from urllib.request import Request, urlopen

MARKER = "<!-- c-met-pt:pull-board -->"
PHASES = {"flow:backlog": "待整理", "flow:ready": "可领取", "flow:doing": "进行中", "flow:review": "待复核"}
COLUMNS = ["待依赖", *PHASES.values(), "已完成"]


def prerequisites(issue):
    # GitHub forms put the value below a heading. The seed cards use one line.
    body = (issue.get("body") or "").replace("\r", "")
    rows = re.findall(r"(?m)^(?:\*\*前置任务\*\*|前置任务|### 前置任务\n+)(.*)$", body)
    return set(issue.get("native_deps", [])) | {
        int(n) for row in rows for n in re.findall(r"#(\d+)", row)
    }


def waiting(issue, completed):
    summary = issue.get("issue_dependencies_summary") or {}
    return bool(summary.get("blocked_by") or issue.get("pending_dependencies")
                or prerequisites(issue) - completed)


def done(issue):
    return issue["state"] == "closed" and issue.get("state_reason") in (None, "completed")


def accepted(tasks):
    # Iterate from roots so a premature closure or a cycle never unlocks descendants.
    result = set()
    while True:
        newly_done = {n for n, i in tasks.items() if n not in result and done(i)
                      and not waiting(i, result)}
        if not newly_done:
            return result
        result.update(newly_done)


def plain(text):
    # Avoid mentions, embedded markup, links and extra table cells.
    return re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff，。、《》（）？！ -]", " ", text).strip()


def render(issues, board, repo):
    tasks = {i["number"]: i for i in issues if "pull_request" not in i and i["number"] != board}
    closed = accepted(tasks)
    columns = {key: [] for key in COLUMNS}
    warnings = []
    blocked = active = 0
    for n, issue in sorted(tasks.items()):
        if issue["state"] == "closed" and not done(issue):
            continue
        labels = {label["name"] for label in issue["labels"]}
        phases = [phase for key, phase in PHASES.items() if key in labels]
        title = plain(re.sub(r"^\[\d+\]\s*", "", issue["title"]))[:60]
        card = f"[#{n}](https://github.com/{repo}/issues/{n}) {title}"
        phase = "已完成"
        if n not in closed:
            phase = phases[0] if phases else "待整理"
            if len(phases) > 1:
                warnings.append(f"#{n} 请只保留一个流程标签")
                phase = "待整理"
            if waiting(issue, closed):
                if done(issue) or any(p != "待整理" for p in phases):
                    warnings.append(f"#{n} 前置任务未完成，请先验收上游并核对本卡状态")
                phase = "待依赖"
                missing = sorted(prerequisites(issue) - closed)
                if missing:
                    card += "<br>等待 " + "、".join(f"#{d}" for d in missing)
            elif phases == ["待整理"] and prerequisites(issue):
                phase = "可领取"
            if "blocked" in labels:
                blocked += 1
                card += " **受阻**"
                if phase == "可领取":
                    phase = "待整理"
            active += phase in ("进行中", "待复核")
            owners = "、".join(plain(a["login"]) for a in issue.get("assignees", []))
            if owners:
                card += f"<br>负责人 {owners}"
        columns[phase].append(card)

    lines = [
        MARKER, "",
        f"**可领取 {len(columns['可领取'])}** · 在制 {active} · 受阻 {blocked} · 已完成 {len(closed)}/{sum(map(len, columns.values()))}",
        "",
        "先复核和解阻，再按团队余力领取任务。所有前置验收后，候选卡自动进入可领取列。"
        "领取时指派自己，切换为 `flow:doing`。",
        "",
    ]
    lines += [f"> ⚠️ {w}" for w in warnings]
    lines += [
        "",
    ]
    for group in (("可领取", "进行中", "待复核", "已完成"), ("待依赖", "待整理")):
        lines += [
            "| " + " | ".join(f"{k} ({len(columns[k])})" for k in group) + " |",
            "| " + " | ".join("---" for _ in group) + " |",
        ]
        for row in zip_longest(*(columns[k] for k in group), fillvalue=""):
            lines.append("| " + " | ".join(row) + " |")
        lines.append("")
    lines += [
        "",
        f"[协作规则](https://github.com/{repo}/blob/main/CONTRIBUTING.md) · "
        f"[里程碑](https://github.com/{repo}/milestones)",
        "",
        "看板由 GitHub Actions 生成。请在任务卡中更新状态。仅调整依赖关系时，可手动运行「更新研究看板」。",
    ]
    return "\n".join(lines)


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    board = int(os.environ["BOARD_ISSUE"])

    def api(path, body=None):
        request = Request(
            f"https://api.github.com/repos/{repo}/issues{path}",
            headers={
                "Authorization": "Bearer " + os.environ["GH_TOKEN"],
                "Content-Type": "application/json",
                "Accept": "application/vnd.github+json",
            },
            method="GET" if body is None else "PATCH",
            data=None if body is None else json.dumps({"body": body}).encode(),
        )
        with urlopen(request, timeout=30) as response:
            return json.load(response)

    target = api(f"/{board}")
    if "pull_request" in target or (target.get("body") or "").splitlines()[:1] != [MARKER]:
        raise ValueError("目标不是带有看板标记的 Issue，已停止更新")
    issues = []
    for page in count(1):
        batch = api(f"?state=all&per_page=100&sort=created&direction=asc&page={page}")
        issues.extend(batch)
        if len(batch) < 100:
            break
    for issue in issues:
        # Merge the native dependency graph with the issue's prerequisite line.
        summary = issue.get("issue_dependencies_summary") or {}
        total = summary.get("total_blocked_by", summary.get("blocked_by", 0))
        if "pull_request" not in issue and issue["number"] != board and total:
            deps = api(f"/{issue['number']}/dependencies/blocked_by?per_page=100")
            issue["native_deps"] = [d["number"] for d in deps if d["repository_url"] == issue["repository_url"]]
            issue["pending_dependencies"] = len(deps) < total or not all(map(done, deps))
    body = render(issues, board, repo)
    if target["body"] != body:
        api(f"/{board}", body)


if __name__ == "__main__":
    main()
