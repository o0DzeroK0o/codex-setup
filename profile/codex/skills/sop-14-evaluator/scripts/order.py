"""Prepare two views of fixed answer pairs and tally independent preferences offline."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


def need(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    data = dict(pairs)
    need(len(data)==len(pairs),"duplicate_key")
    return data


def read(path):
    with path.open("rb") as source:
        raw = source.read(1048577)
    need(len(raw)<=1048576,"size")
    return json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique), sha256(raw).hexdigest()


def valid(value,limit):
    return type(value) is str and value.strip() and len(value)<=limit


def schema(data,names):
    need(type(data) is dict and set(data)==set(names.split()),"shape")


def index(plan,pin):
    schema(plan,"salt criteria pairs")
    need(valid(plan["salt"],128) and len(plan["salt"].strip())>=16,"salt")
    need(valid(plan["criteria"],8000),"criteria")
    pairs = plan["pairs"]
    need(type(pairs) is list and 1<=len(pairs)<=256,"pair_count")
    by_id, tickets = {}, {}
    for pair in pairs:
        schema(pair,"id question baseline candidate")
        key = pair["id"]
        need(valid(key,64) and re.fullmatch(r"[\w.-]+",key) and key not in by_id,"identifier")
        need(all(valid(pair[k],32768) for k in ("question","baseline","candidate")),"text")
        by_id[key] = pair
        seed = (pin+"|"+key+"|").encode()
        sides = ("baseline","candidate")
        if sha256(seed+b"order").digest()[0] & 1:
            sides = sides[::-1]
        for turn in (1,2):
            ticket = sha256(seed+str(turn).encode()).hexdigest()[:24]
            need(ticket not in tickets,"ticket_conflict")
            tickets[ticket] = (turn,key,sides)
            sides = sides[::-1]
    return by_id,tickets


def present(plan,pairs,tickets,turn):
    items = []
    for ticket in sorted(tickets):
        round_id,key,(left,right) = tickets[ticket]
        if turn==round_id:
            p = pairs[key]
            items.append(dict(ticket=ticket,question=p["question"],A=p[left],B=p[right]))
    return dict(criteria=plan["criteria"],items=items)


def tally(pairs,tickets,votes):
    need(type(votes) is list and len(votes)<=len(tickets),"votes")
    seen = set()
    picks = {key:{} for key in pairs}
    for row in votes:
        schema(row,"ticket pick reason")
        ticket = row["ticket"]
        need(valid(ticket,24) and ticket in tickets and ticket not in seen,"ticket")
        need(valid(row["reason"],2048),"reason")
        seen.add(ticket)
        turn,key,sides = tickets[ticket]
        pick = row["pick"]
        need(pick in ("A","B","tie"),"pick")
        picks[key][turn] = {"A":sides[0],"B":sides[1],"tie":"tie"}[pick]
    if len(seen)!=len(tickets):
        return 1,dict(error="missing_votes",missing=len(tickets)-len(seen),assigned=len(pairs))
    counts = Counter(baseline=0,candidate=0,tie=0)
    flags = Counter()
    detail = []
    longer,comparable = 0,0
    for key,pair in pairs.items():
        x,y = picks[key][1],picks[key][2]
        left,right = pair["baseline"],pair["candidate"]
        winner = "tie"
        if left==right:
            label = "identical" if x==y=="tie" else "identical_preference"
        elif x==y:
            winner = x
            label = "stable" if winner!="tie" else "joint_tie"
        else:
            label = "mixed_tie" if "tie" in (x,y) else "position_flip"
        if winner!="tie" and len(left)!=len(right):
            comparable += 1
            longer += int(len(pair[winner])==max(len(left),len(right)))
        flags[label]+=1
        counts[winner]+=1
        detail.append(dict(id=key,result=winner,reason=label))
    return 0,dict(assigned=len(pairs),votes=len(seen),counts=counts,details=detail,
                  position_flips=flags["position_flip"],mixed_ties=flags["mixed_tie"],
                  identical_preference=flags["identical_preference"],longer_wins=longer,
                  different_length_wins=comparable,longer_win_rate=longer/comparable if comparable else None,
                  adoption_decided=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True,dest="mode")
    for mode in ("freeze","present","tally"):
        cmd = sub.add_parser(mode)
        cmd.add_argument("plan",type=Path)
        if mode!="freeze":
            cmd.add_argument("--pin",required=True)
        if mode=="present":
            cmd.add_argument("--round",type=int,choices=[1,2],required=True)
        if mode=="tally":
            cmd.add_argument("--votes",type=Path,required=True)
    args = parser.parse_args()
    try:
        plan,pin = read(args.plan)
        if args.mode!="freeze" and args.pin!=pin:
            return 1,dict(error="plan_changed")
        pairs,tickets = index(plan,pin)
        if args.mode=="freeze":
            return 0,dict(pin=pin,assigned=len(pairs))
        if args.mode=="present":
            return 0,present(plan,pairs,tickets,args.round)
        votes,digest = read(args.votes)
        code,report = tally(pairs,tickets,votes)
        return code,dict(report,votes_sha256=digest)
    except (ValueError,OSError,RecursionError) as e:
        return 2,dict(error=str(e) if type(e) is ValueError and str(e).isidentifier() else type(e).__name__)


if __name__=="__main__":
    code,result = main()
    print(json.dumps(result,ensure_ascii=True))
    sys.exit(code)
