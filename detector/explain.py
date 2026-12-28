"""Turns a group of applications into short, plain sentences for the ring view."""
from collections import Counter

from .links import DAY, IDS, alike

WORD = {"device_id": "phone", "sim_hash": "SIM", "payout_account_hash": "bank account"}


def listed(words, last="and"):
    return words[0] if len(words) == 1 else "%s %s %s" % (", ".join(words[:-1]), last, words[-1])


def length(seconds):
    if seconds < 5400:
        return "%d minutes" % max(1, round(seconds / 60))
    if seconds < 2 * DAY:
        return "%d hours" % round(seconds / 3600)
    return "%d days" % round(seconds / DAY)


def respelled(t, g):
    """Different spellings of what looks like one person: the names, or an empty list."""
    best = []
    for a in g:
        near = [b for b in g if abs(t.born[a] - t.born[b]) <= 400 and alike(t.name[a], t.name[b]) >= 0.8]
        names = list({t.name[b].lower(): t.name[b] for b in near}.values())
        if len(names) > len(best):
            best = names
    return best if len(best) >= 3 else []


def reasons(t, g):
    n, out = len(g), []
    shared = {k: {v: c for v, c in Counter(t.ids[k][i] for i in g).items() if c > 1} for k in IDS}
    for k in IDS:
        if shared[k]:
            top = max(shared[k].values())
            if top >= 3 or n <= 3:
                out.append("%s used the same %s." % ("All %d" % n if top == n else "%d of %d" % (top, n), WORD[k]))
    used = [WORD[k] for k in IDS if shared[k]]
    if used and not out:
        if all(any(shared[k].get(t.ids[k][i]) for k in IDS) for i in g):
            out.append("Each one shares a %s with another." % listed(used, "or"))
        else:
            out.append("Several share a %s with another." % listed(used, "or"))
    elif sum(len(v) for v in shared.values()) >= 3:
        out.append("They keep reusing the same few %s." % listed([w + "s" for w in used]))
    names = respelled(t, g)
    if names:
        out.append("The names look like one person re-spelled: %s." % ", ".join(names[:3]))
    branch, same = Counter(t.ifsc[i] for i in g).most_common(1)[0]
    if same >= 3 and not shared["payout_account_hash"]:
        out.append("%s use one bank branch. Only %d of all %s applicants use it." % (
            "All %d" % n if same == n else "%d of %d" % (same, n), t.ifsc_count[branch], format(t.n, ",")))
    births = sorted(t.born[i] for i in g)
    if not names and n >= 4 and births[-1] - births[0] <= 60:
        out.append("All birth dates fall within %d days of each other." % max(1, births[-1] - births[0]))
    span = t.t[g[-1]] - t.t[g[0]]
    out.append("All %d arrived within %s." % (n, length(span)))
    return out


def why_cleared(t, g):
    """The honest story that best fits a group the detector let through."""
    n = len(g)
    own = lambda k: len({t.ids[k][i] for i in g}) == n
    if len({t.person[i] for i in g}) == 1:
        return "One person applying again", "Same name, birth date and details each time."
    if len({t.ids["device_id"][i] for i in g}) == 1 and own("sim_hash") and own("payout_account_hash"):
        gap = length(t.t[g[-1]] - t.t[g[0]])
        family = len({t.surname[i] for i in g}) == 1 and n <= 4
        if n >= 5:
            return "Shop helping customers", "One phone, but %d different people with their own SIMs and accounts, over %s." % (n, gap)
        return ("Family sharing a phone" if family else "Shared or second-hand phone",
                "One phone, but %d different people, each with their own SIM and bank account, over %s." % (n, gap))
    if len({t.ids["payout_account_hash"][i] for i in g}) == 1 and n == 2:
        return "Couple with one account", "Two people, own phones and SIMs, one bank account."
    return "", ""
