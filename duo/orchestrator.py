"""Runs one duo session: both agents, the message flow between them, the user's voice, cards and phases."""
import asyncio
import json
import os
import re
import time
from dataclasses import dataclass

from duo import context, notify
from duo.policy import _read_only, classify

NAMES = {"claude": "Claude", "codex": "Codex"}
OTHER = {"claude": "codex", "codex": "claude"}
MENTION = re.compile(r"^\s*((?:@(?:claude|codex)\b[\s,]*)+)(.*)$", re.I | re.S)
READY = re.compile(r"\[\[READY:\s*(draft|plan|done)\s*\]\]", re.I)
QUIET = re.compile(r"\[\[QUIET\]\]", re.I)
OBJECTION = re.compile(r"\[\[OBJECTION:\s*(.+?)\]\]", re.I | re.S)
RESOLVED = re.compile(r"\[\[RESOLVED:\s*(.+?)\]\]", re.I | re.S)
VERIFIED = re.compile(r"\[\[VERIFIED:\s*(.+?)\]\]", re.I | re.S)
CONCEDE = re.compile(r"\b(you'?re right|you are right|fair point|good point|i agree|agreed|i was wrong|i stand corrected)\b", re.I)
EDIT_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}


@dataclass
class Limits:
    hours: float = 2.0
    max_turns: int = 400
    circle_after: int = 8
    idle_delay: float = 3.0
    usage_pause: int = 90  # pause and ping when either agent's 5-hour limit reaches this percent
    max_nudges: int = 3


class Orchestrator:
    def __init__(self, workdir, run_dir, agents, log, ctx, user, limits=None, brief_fn=None, report_fn=None,
                 power="normal", council=False):
        self.workdir, self.run_dir, self.agents, self.log, self.ctx, self.user = workdir, run_dir, agents, log, ctx, user
        self.limits = limits or Limits()
        self.brief_fn = brief_fn or context.brief
        self.report_fn = report_fn
        self.phase = "council" if council else "plan"  # council: a blind first round before the joint plan
        self.status = "running"
        self.ready = {n: None for n in agents}
        self.cards = {}  # id -> {"future", "card", ...}
        self.activity = {n: [] for n in agents}
        self.outbox = {}  # created in run(): asyncio objects must belong to the running loop (Python 3.9)
        self.nudges = 0
        self.turns = 0
        self.started_at = time.time()
        self.loop = None
        self._finished = None
        self._idle_task = None
        self._card_n = 0
        self._tasks = []
        self._unpaused = None
        self.ping_fn = notify.ping
        self.talk_streak = 0
        self.interrupt_timeout = 5.0
        self.power = power
        self.open_objections = {}  # agent -> {"text", "seq", "msgs", "escalated", "flagged"}
        self.last_evidence_seq = 0  # last time anyone ran, tested or changed something
        self.last_change_seq = {}  # agent -> seq of its latest change in the build phase
        self.verified_seq = {}  # agent -> seq of its latest [[VERIFIED: ...]]
        self._working = {}
        for n, a in agents.items():
            self._wire(n, a)

    def _wire(self, n, a):
        a.on_event = lambda kind, data, n=n: self._on_event(n, kind, data)
        a.on_approval = self._approval
        a.on_turn_end = lambda n=n: self._turn_end(n)
        a.on_exit = lambda code, n=n: self._on_exit(n, code)

    # ------------------------------------------------------------------ run
    async def run(self, goal):
        self.loop = asyncio.get_running_loop()
        self._finished = self.loop.create_future()
        self.outbox = {n: asyncio.Queue() for n in self.agents}
        self._unpaused = asyncio.Event()
        self._unpaused.set()
        self.goal = goal
        self.log.add("duo", "status", status="running", phase=self.phase, goal=goal, power=self.power)
        for n in self.agents:
            self._tasks.append(asyncio.ensure_future(self._sender(n)))
        self._tasks.append(asyncio.ensure_future(self._watchdog()))
        try:
            await asyncio.gather(*(self._start(n) for n in self.agents))
        except Exception as e:
            self.log.add("duo", "error", who="duo", text=f"Could not start both agents: {e}")
            await self.finish("failed")
        try:
            return await self._finished
        finally:
            for t in self._tasks:
                t.cancel()

    async def _start(self, n):
        other = NAMES[OTHER[n]]
        brief = self.brief_fn(NAMES[n], other, self.goal, self.user, self.run_dir)
        self._set_working(n, True)
        if self.phase == "council":
            first = (f"[duo] The run has started. Goal: {self.goal}\n"
                     f"Round 1 is blind. On your own, without reading {other}'s draft or waiting for their messages, "
                     f"write your plan to {self._draft(n)}: your approach, the steps, the risks, and what you are "
                     f"unsure about. Read the project as much as you need, but do not change it. When the draft is "
                     f"written, say [[READY: draft]]. Then you will see {other}'s draft and critique it.")
        else:
            first = (f"[duo] The run has started. Goal: {self.goal}\n"
                     f"Start by reading the project and planning with {other}. The plan goes in "
                     f"{os.path.join(self.run_dir, 'plan.md')}.")
        await self.agents[n].start(brief, first)

    async def _sender(self, n):
        while True:
            text = await self.outbox[n].get()
            await self._unpaused.wait()
            self._set_working(n, True)
            try:
                await self.agents[n].send(text)
            except Exception as e:  # a dead agent is handled by on_exit
                self.log.add("duo", "error", who=n, text=f"could not deliver a message: {e}")

    def _send(self, n, text):
        self.outbox[n].put_nowait(text)

    def _broadcast(self, text):
        for n in self.agents:
            self._send(n, text)

    # --------------------------------------------------------------- events
    def _on_event(self, n, kind, data):
        if kind == "usage":
            self._usage(n, data)
            return
        if kind != "message":
            ev = self.log.add(n, kind, **data)
            if kind in ("tool", "tool_result", "file_change"):
                self.last_evidence_seq = ev["seq"]
            if self.phase == "build" and self._is_change(kind, data):
                self.last_change_seq[n] = ev["seq"]
        if kind == "message":
            text = QUIET.sub("", data.get("text", "")).strip()
            if not text:  # "nothing to add": keep it out of the other agent's turn
                self.log.add(n, "signal", quiet=True)
                return
            data = {**data, "text": text}
            ev = self.log.add(n, kind, **data)
            self._debate(n, text, ev["seq"])
            tags = READY.findall(text)
            self.ready[n] = tags[-1].lower() if tags else None
            if tags:
                self.log.add(n, "signal", ready=self.ready[n])
            if self.phase == "council":  # blind round: the user sees it, the other agent does not
                self._check_drafts()
                return
            self._send(OTHER[n], f"[{NAMES[n]}]: {text}")
            self.talk_streak += 1
            if self.talk_streak == self.limits.circle_after:
                self.log.add("duo", "status", status=self.status, flag="circles", count=self.talk_streak,
                             text=f"{self.talk_streak} messages in a row with no work in between. They may be going "
                                  "in circles.")
            self._check_ready()
        elif kind in ("tool", "file_change"):
            self.nudges = 0
            self.talk_streak = 0
            detail = data.get("detail") or ", ".join(data.get("paths") or [])
            self.activity[n].append(detail if kind == "tool" else f"changed {detail}")

    def _usage(self, n, data):
        last = getattr(self, "_last_usage", {})
        self._last_usage = last
        key = (data.get("five_hour"), data.get("seven_day"))
        if last.get(n) == key:
            return
        last[n] = key
        self.log.add(n, "usage", **data)
        pct = data.get("five_hour") or 0
        if pct >= self.limits.usage_pause:
            self._pause(f"{NAMES[n]}'s 5-hour usage limit is at {pct}%")

    def _set_working(self, n, working):
        if self._working.get(n) != working:
            self._working[n] = working
            self.log.add("duo", "turn", who=n, state="working" if working else "idle")

    def _is_change(self, kind, data):
        if kind == "file_change":
            return True
        if kind != "tool":
            return False
        name = data.get("name")
        if name in EDIT_TOOLS:
            return True
        if name in ("Bash", "shell"):
            cmd = data.get("detail") or ""
            try:
                cmd = json.loads(cmd).get("command", cmd)
            except (ValueError, AttributeError):
                pass
            return not _read_only(cmd, self.ctx)
        return False

    def _flag(self, flag, text):
        self.log.add("duo", "status", status=self.status, flag=flag, text=text)

    def _debate(self, n, text, seq):
        """Objections must be settled by evidence; the other agent must verify changes before done."""
        resolved = RESOLVED.findall(text)
        for t in OBJECTION.findall(text):
            t = " ".join(t.split())
            self.open_objections[n] = {"text": t, "seq": seq, "msgs": 0, "escalated": False, "flagged": False}
            self.log.add(n, "signal", objection=t)
        obj = self.open_objections.get(n)
        if obj and seq > obj["seq"]:
            no_evidence = self.last_evidence_seq <= obj["seq"]
            if resolved:
                self.open_objections.pop(n)
                self.log.add(n, "signal", resolved=" ".join(resolved[-1].split()))
            if (resolved or CONCEDE.search(text)) and no_evidence and not obj["flagged"]:
                obj["flagged"] = True
                self._flag("conceded-without-evidence",
                           f"{NAMES[n]} dropped its objection ({obj['text']}) with no new evidence.")
                self._send(n, f"[duo] {NAMES[n]}, you dropped your objection ({obj['text']}) with no new evidence: "
                              "nothing was run, tested or checked since you raised it. If something proved it, say what. "
                              "If not, keep your position.")
        for t in VERIFIED.findall(text):
            self.verified_seq[n] = seq
            self.log.add(n, "signal", verified=" ".join(t.split()))
        for who, o in list(self.open_objections.items()):
            if seq <= o["seq"]:
                continue
            o["msgs"] += 1
            if o["msgs"] >= 6 and self.last_evidence_seq <= o["seq"] and not o["escalated"]:
                o["escalated"] = True
                self._broadcast(f"[duo] The disagreement ({o['text']}) isn't moving and no new evidence has come in. "
                                "Each of you: one message with your strongest evidence (run it, test it, cite it), then "
                                f"stop arguing about it. If it's still open, {self.user} decides.")
                self._flag("disagreement", f"They disagree: {o['text']}. Your call: tell both, or @mention the one "
                                           "you side with.")
                self.ping_fn("duo needs you", f"They disagree: {o['text']}")

    def _turn_end(self, n):
        self._set_working(n, False)
        self.turns += 1
        if self.turns >= self.limits.max_turns:
            self._pause(f"turn limit reached ({self.limits.max_turns})")
        if self.activity[n]:
            items = self.activity[n][:10]
            more = len(self.activity[n]) - len(items)
            line = "; ".join(items) + (f"; and {more} more" if more > 0 else "")
            self._send(OTHER[n], f"[{NAMES[n]} activity]: {line}")
            self.activity[n] = []
        self._schedule_idle_check()

    def _on_exit(self, n, code):
        if self.status in ("done", "stopped", "crashed", "failed"):
            return
        self.log.add("duo", "error", who=n, text=f"{NAMES[n]} stopped unexpectedly (exit {code}).")
        self.ping_fn("duo stopped", f"{NAMES[n]} crashed. The run ended and the report was written.")
        asyncio.ensure_future(self.finish("crashed"))  # v1: a crashed run is reviewed, never continued solo

    # ----------------------------------------------------------------- idle
    def _schedule_idle_check(self):
        if self._idle_task and not self._idle_task.done():
            self._idle_task.cancel()
        self._idle_task = asyncio.ensure_future(self._idle_check())

    def _all_quiet(self):
        return (self.status == "running" and not any(a.busy for a in self.agents.values())
                and all(q.empty() for q in self.outbox.values()) and not self.cards)

    async def _idle_check(self):
        await asyncio.sleep(self.limits.idle_delay)
        if not self._all_quiet():
            return
        self.nudges += 1
        if self.nudges > self.limits.max_nudges:
            self._stalled()
            return
        self._broadcast("[duo] You are both idle. Keep going toward the goal, or say [[READY: done]] if it is "
                        "finished.")

    def _stalled(self):
        self._pause("both agents stayed idle after repeated nudges")

    async def _watchdog(self):
        await asyncio.sleep(self.limits.hours * 3600)
        self._pause(f"time limit reached ({self.limits.hours:g} h)")

    # -------------------------------------------------------------- control
    def control(self, action):
        """Thread-safe: "pause" | "resume" | "stop"."""
        self.loop.call_soon_threadsafe(lambda: asyncio.ensure_future(self._control(action)))

    async def _control(self, action):
        if action == "pause":
            self._pause(f"paused by {self.user}", ping=False)
        elif action == "resume" and self.status == "paused":
            self.status = "running"
            self.nudges = 0
            self.log.add("duo", "status", status="running", phase=self.phase)
            self._unpaused.set()
            self._broadcast(f"[duo] {self.user} resumed the run. Carry on.")
        elif action == "stop":
            await self.finish("stopped")
        elif action in ("high", "normal") and action != self.power:
            self.power = action
            for a in self.agents.values():
                try:
                    await a.set_power(action)
                except Exception as e:
                    self.log.add("duo", "error", who="duo", text=f"Could not switch models: {e}")
            self.log.add("duo", "status", power=action)

    async def _interrupt_all(self):
        async def one(a):
            try:
                await asyncio.wait_for(a.interrupt(), self.interrupt_timeout)
            except Exception:
                pass
        await asyncio.gather(*(one(a) for a in self.agents.values()))

    def _pause(self, reason, ping=True):
        if self.status != "running":
            return
        self.status = "paused"
        self._unpaused.clear()
        self.log.add("duo", "status", status="paused", reason=reason)
        asyncio.ensure_future(self._interrupt_all())
        if ping:
            self.ping_fn("duo paused", reason)

    # ------------------------------------------------------------ approvals
    async def _approval(self, ap):
        decision, reason = classify(ap.request, self.ctx)
        if decision == "allow":
            if ap.request.tool == "write":
                p = ap.request.input.get("path", "")
                p = p if os.path.isabs(p) else os.path.join(self.ctx.workdir, p)
                if not os.path.exists(p):
                    self.ctx.mark_created(p)
            return "allow", ""
        if decision == "block":
            self.log.add("duo", "blocked", by=ap.agent, summary=ap.summary, reason=reason)
            return "deny", f"Blocked by duo: {reason}"
        answer, note = await self._card("action", by=ap.agent, summary=ap.summary, reason=reason)
        if answer == "approve":
            return "allow", ""
        return "deny", f"{self.user} denied this.{' ' + note if note else ''}"

    async def _card(self, card, **info):
        self._card_n += 1
        cid = f"c{self._card_n}"
        fut = self.loop.create_future()
        self.cards[cid] = {"future": fut, "card": card, **info}
        self.log.add("duo", "card_open", id=cid, card=card, **info)
        if os.environ.get("ECX_DUO_AUTOAPPROVE") == "1":  # benchmarks in throwaway folders only; blocks still block
            self._resolve(cid, "approve", "auto-approved (benchmark mode)", by="duo")
        return await fut

    def resolve_card(self, card_id, decision, note=""):
        """Thread-safe: called from the web server."""
        self.loop.call_soon_threadsafe(self._resolve, card_id, decision, note)

    def _resolve(self, card_id, decision, note, by="user"):
        c = self.cards.pop(card_id, None)
        if not c or c["future"].done():
            return
        decision = "approve" if decision == "approve" else "deny"
        self.log.add(by, "card_resolved", id=card_id, decision=decision, note=note)
        c["future"].set_result((decision, note))

    # ---------------------------------------------------------- plan / done
    def _check_ready(self):
        vals = set(self.ready.values())
        if len(vals) != 1 or None in vals:
            return
        which = vals.pop()
        if which == "plan" and not any(c["card"] == "plan" for c in self.cards.values()):
            path = os.path.join(self.run_dir, "plan.md")
            if not os.path.exists(path):
                self._reset_ready()
                self._broadcast(f"[duo] You both said the plan is ready, but {path} does not exist. Write it there, "
                                "then say [[READY: plan]] again.")
                return
            with open(path, encoding="utf-8", errors="replace") as f:
                plan = f.read()
            asyncio.ensure_future(self._plan_card(plan))
        elif which == "done" and self.phase == "build":
            if self.open_objections:
                who, o = next(iter(self.open_objections.items()))
                self._reset_ready()
                self._broadcast(f"[duo] Not done: there is an open objection from {NAMES[who]} ({o['text']}). Settle it "
                                f"with evidence and [[RESOLVED: what | evidence]], or leave it for {self.user} in the "
                                "summary and resolve it as handed over.")
                return
            need = [(a, b) for a in self.agents for b in self.agents
                    if a != b and self.last_change_seq.get(b, 0) > self.verified_seq.get(a, 0)]
            if need:
                self._reset_ready()
                for a, b in need:
                    self._send(a, f"[duo] Not done yet: verify {NAMES[b]}'s latest changes yourself first (run the "
                                  "tests, open the sources, read the diff), then post "
                                  "[[VERIFIED: what you checked | how]] and say [[READY: done]] again.")
                return
            path = os.path.join(self.run_dir, "summary.md")
            if not os.path.exists(path):
                self._reset_ready()
                self._broadcast(f"[duo] You both said it is done, but {path} does not exist. Write the summary "
                                "there, then say [[READY: done]] again.")
                return
            asyncio.ensure_future(self.finish("done"))

    def _draft(self, n):
        return os.path.join(self.run_dir, f"draft-{n}.md")

    def _check_drafts(self):
        if any(v != "draft" for v in self.ready.values()):
            return
        missing = [n for n in self.agents if not os.path.exists(self._draft(n))]
        if missing:
            for n in missing:
                self.ready[n] = None
                self._send(n, f"[duo] You said your draft is ready, but {self._draft(n)} does not exist. Write it "
                              "there, then say [[READY: draft]] again.")
            return
        texts = {}
        for n in self.agents:
            with open(self._draft(n), encoding="utf-8", errors="replace") as f:
                texts[n] = f.read()
        self.log.add("duo", "drafts", **texts)
        self.phase = "plan"
        self._reset_ready()
        self.log.add("duo", "status", status=self.status, phase="plan")
        plan = os.path.join(self.run_dir, "plan.md")
        for n in self.agents:
            other = NAMES[OTHER[n]]
            self._send(n, f"[duo] Both blind drafts are in. Here is {other}'s plan, written without seeing yours:\n\n"
                          f"{texts[OTHER[n]]}\n\n[end of {other}'s draft]\n\nNow critique it honestly: what it does "
                          f"better than yours, and what is wrong or missing, with evidence. Change your mind only for "
                          f"a real reason. Then work with {other} to merge the best of both into {plan}, and say "
                          f"[[READY: plan]] when the merged plan is ready for {self.user}.")

    def _reset_ready(self):
        self.ready = {n: None for n in self.agents}

    async def _plan_card(self, plan_text):
        self._broadcast(f"[duo] The plan is with {self.user} now. Wait quietly until you hear back: reply [[QUIET]] "
                        "to anything that needs no answer.")
        answer, note = await self._card("plan", by="both", summary="The plan is ready for your approval.",
                                        reason="", plan=plan_text)
        self._reset_ready()
        if answer == "approve":
            self.phase = self.ctx.phase = "build"
            for a in self.agents.values():
                await a.set_phase("build")
            self.log.add("duo", "status", status="running", phase="build")
            self._broadcast(f"[duo] {self.user} approved the plan. Build it.{' Note: ' + note if note else ''}")
        else:
            self._broadcast(f"[{self.user} sent the plan back]: {note or 'Rework the plan.'}")

    async def finish(self, status):
        if self.status in ("done", "stopped", "crashed", "failed"):
            return
        self.status = status
        try:
            note = "run stopped" if status == "stopped" else "run ended"
            for cid in list(self.cards):  # deny and log open cards first, so nothing waits on a slow interrupt
                self._resolve(cid, "deny", note, by="duo")
            if self._unpaused:
                self._unpaused.set()
            await self._interrupt_all()
            for a in self.agents.values():
                try:
                    await asyncio.wait_for(a.close(), 15)
                except Exception:
                    pass
            if self.report_fn:
                try:
                    path = self.report_fn(self.run_dir, self.log.all(), self.workdir, status)
                    self.log.add("duo", "report", path=path)
                except Exception as e:
                    self.log.add("duo", "error", who="duo", text=f"Could not write the report: {e!r}")
            self.log.add("duo", "status", status=status)
        finally:
            if self._finished and not self._finished.done():
                self._finished.set_result(status)

    # ----------------------------------------------------------------- user
    def say(self, text):
        """Thread-safe: called from the web server."""
        self.loop.call_soon_threadsafe(self._say, text)

    def _say(self, text):
        m = MENTION.match(text)
        if m:
            to = sorted({w.lower() for w in re.findall(r"@(claude|codex)", m.group(1), re.I)})
            body = m.group(2).strip()
            self.log.add("user", "message", text=text, to=to)
            for n in to:
                self._send(n, f"[{self.user} to you]: {body}")
            names = " and ".join(NAMES[n] for n in to)
            for n in self.agents:
                if n not in to:  # the other agent sees it too, so nobody acts on instructions the other can't see
                    self._send(n, f"[{self.user} to {names}, so you know]: {body}")
        else:
            self.log.add("user", "message", text=text, to=sorted(self.agents))
            self._broadcast(f"[{self.user} to both]: {text}")
        self.nudges = 0
