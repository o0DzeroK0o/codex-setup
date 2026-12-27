"""Inspect complete Python sources without importing them. Static review hints only."""
import argparse
import ast
from collections import Counter
from copy import deepcopy
import difflib
import hashlib
import io
import json
from pathlib import Path
import sys
import tokenize

DEFS=(ast.FunctionDef,ast.AsyncFunctionDef)
FLOW=(ast.If,ast.IfExp,ast.While,ast.For,ast.AsyncFor,ast.Match,ast.Try,ast.With,ast.AsyncWith,
      ast.Return,ast.Raise,ast.Break,ast.Continue,ast.BoolOp,ast.comprehension,ast.ExceptHandler)
SELECTION={"skip","skipif","skipIf","skipUnless","xfail","importorskip","SkipTest","skipTest","expectedFailure"}
MARKERS={"pytestmark","__test__","__unittest_skip__","__unittest_expecting_failure__"}
LIFECYCLE={"setUp","setUpClass","setUpModule","asyncSetUp",
           "tearDown","tearDownClass","tearDownModule","asyncTearDown",
           "setup_method","setup_class","setup_module","setup_function",
           "teardown_method","teardown_class","teardown_module","teardown_function",
           "pytest_collection_modifyitems"}


def source(path):
    if not path.is_file():
        raise ValueError("missing_file")
    with path.open("rb") as handle:
        raw=handle.read(524289)
    if len(raw)>524288:
        raise ValueError("file_too_large")
    text=raw.decode("utf-8-sig").replace("\r\n","\n").replace("\r","\n")
    if len(text.splitlines())>10000:
        raise ValueError("line_limit")
    tree=ast.parse(text)
    compile(tree,"<review>","exec",dont_inherit=True)
    return text,tree,hashlib.sha256(raw).hexdigest()


def tokens(text):
    return tokenize.generate_tokens(io.StringIO(text).readline)


def depths(text,requested):
    size=len(text.splitlines())
    if any(i<1 or i>size for i in requested):
        raise ValueError("line_range")
    marks={}
    indent=0
    fresh=True
    for tok in tokens(text):
        line=tok.start[0]
        if tok.type==tokenize.INDENT:
            indent+=1
        elif tok.type==tokenize.DEDENT:
            indent-=1
        elif tok.type==tokenize.NEWLINE:
            fresh=True
        elif tok.type==tokenize.COMMENT:
            marks.setdefault(line,(indent,"comment"))
        elif tok.type not in (tokenize.NL,tokenize.ENDMARKER):
            marks.setdefault(line,(indent,"statement" if fresh else "continuation"))
            fresh=False
            if tok.type==tokenize.STRING:
                for i in range(line+1,tok.end[0]+1):
                    marks[i]=(indent,"string")
    rows=[]
    for i in sorted(set(requested) or range(1,size+1)):
        depth,kind=marks.get(i,(0,"blank"))
        rows.append(dict(line=i,depth=depth,kind=kind))
    return rows


def name(node):
    if isinstance(node,ast.Call):
        return name(node.func)
    if isinstance(node,ast.Name):
        return node.id
    if isinstance(node,ast.Attribute):
        return node.attr
    return ""


def tests(tree):
    found={}
    duplicates=set()
    for item in tree.body:
        group=isinstance(item,ast.ClassDef)
        for node in (item.body if group else [item]):
            if not isinstance(node,DEFS) or not node.name.startswith("test"):
                continue
            key=item.name+"."+node.name if group else node.name
            if key in found:
                duplicates.add(key)
            found[key]=node
    return found,duplicates


def signature(node):
    return ast.dump(node,include_attributes=False)


def scoped_nodes(node,scope=()):
    yield scope,node
    if isinstance(node,DEFS+(ast.ClassDef,)):
        scope=scope+((type(node).__name__,node.name),)
    for child in ast.iter_child_nodes(node):
        yield from scoped_nodes(child,scope)


def selection(tree):
    result=[]
    for scope,item in scoped_nodes(tree):
        if isinstance(item,DEFS+(ast.ClassDef,)):
            for dec in item.decorator_list:
                if name(dec) in SELECTION:
                    result.append((item.name,(scope,signature(dec)),dec.lineno))
            if item.name=="load_tests":
                result.append(("loader",(scope,signature(item)),item.lineno))
            elif isinstance(item,DEFS) and item.name in LIFECYCLE:
                result.append((item.name,(scope,signature(item)),item.lineno))
        elif isinstance(item,ast.Call) and name(item) in SELECTION:
            result.append(("call",(scope,signature(item)),item.lineno))
        elif isinstance(item,(ast.Assign,ast.AnnAssign)):
            targets=item.targets if isinstance(item,ast.Assign) else [item.target]
            if any(name(x) in MARKERS for x in targets):
                owner=scope+(tuple(map(signature,targets)),)
                result.append(("marker",(owner,signature(item)),item.lineno))
    return result


def assertion_call(node):
    return isinstance(node,ast.Call) and (name(node).startswith("assert") or name(node) in ("raises","fail","warns"))


def assertions(node):
    return [signature(x) for x in ast.walk(node) if isinstance(x,ast.Assert) or assertion_call(x)]


class HideExpectations(ast.NodeTransformer):
    def visit_Assert(self,node):
        return ast.Assert(test=ast.Constant(value=True),msg=None)

    def visit_Call(self,node):
        if assertion_call(node):
            return ast.Constant(value="assertion")
        return self.generic_visit(node)


def flow(node):
    masked=HideExpectations().visit(deepcopy(node))
    return [signature(n) for n in ast.walk(masked) if isinstance(n,FLOW)]


def nearby(a,b):
    old={t.string.strip() for t in tokens(a) if t.type==tokenize.COMMENT}
    adjacent=set()
    left,right=a.splitlines(),b.splitlines()
    if left==right or not old:
        return []
    for tag,_,_,start,end in difflib.SequenceMatcher(None,left,right).get_opcodes():
        if tag!="equal":
            adjacent.update(range(start,end+2))
    return sorted({t.start[0] for t in tokens(b) if t.type==tokenize.COMMENT
                   and t.start[0] in adjacent and t.string.strip() in old})


def targets(node):
    if isinstance(node,ast.Name):
        yield node.id
    elif isinstance(node,ast.Attribute) and isinstance(node.value,ast.Name):
        yield node.value.id+"."+node.attr
    elif isinstance(node,(ast.Tuple,ast.List)):
        for part in node.elts:
            yield from targets(part)
    elif isinstance(node,ast.Starred):
        yield from targets(node.value)


def writes(stmt):
    if isinstance(stmt,DEFS+(ast.ClassDef,)):
        yield stmt.name
    elif isinstance(stmt,(ast.Import,ast.ImportFrom)):
        for part in stmt.names:
            yield part.asname or part.name.split(".")[0]
    elif isinstance(stmt,(ast.Assign,ast.Delete)):
        for target in stmt.targets:
            yield from targets(target)
    elif isinstance(stmt,ast.AugAssign) or (isinstance(stmt,ast.AnnAssign) and stmt.value is not None):
        yield from targets(stmt.target)


def record_writes(stmt,active,events,prefix=""):
    keys=active.intersection(writes(stmt))
    if keys:
        value=((),signature(stmt))
        events.extend((prefix+key,value,stmt.lineno) for key in sorted(keys))


def collection(tree):
    headers={}
    events=[]
    active=set()
    for stmt in tree.body:
        record_writes(stmt,active,events)
        if isinstance(stmt,DEFS) and stmt.name.startswith("test"):
            active.add(stmt.name)
        if not isinstance(stmt,ast.ClassDef):
            continue
        owner=stmt.name
        methods=set()
        for item in stmt.body:
            record_writes(item,methods,events,owner+".")
            if isinstance(item,DEFS) and item.name.startswith("test"):
                methods.add(item.name)
        if methods:
            fields=(stmt.bases,stmt.keywords,stmt.decorator_list)
            header=tuple(tuple(map(signature,parts)) for parts in fields)
            headers.setdefault(owner,(header,stmt.lineno))
            active.add(owner)
            active.update(owner+"."+key for key in methods)
    return headers,events


def ordered_events(events):
    # Keep relative order for writes to one name, independent of other classes.
    ordinal=Counter()
    for key,(owner,value),line in events:
        if key!="call":
            ordinal[owner,key]+=1
        yield key,(owner,ordinal[owner,key],value),line


def event_changes(old,new,kind,flag):
    old,new=list(ordered_events(old)),list(ordered_events(new))
    for source,other,side in ((new,old,"new"),(old,new,"old")):
        prior=Counter((k,s) for k,s,_ in other)
        for key,value,line in source:
            if prior[key,value]:
                prior[key,value]-=1
            else:
                flag(kind,key,line,side)


def compare(before,after):
    a,old,old_hash=source(before)
    b,new,new_hash=source(after)
    results=[]

    def flag(kind,key,line,side="new"):
        results.append(dict(kind=kind,test=key,line=line,side=side))

    first,_=tests(old)
    second,duplicates=tests(new)
    for key in sorted(duplicates):
        flag("duplicate_test",key,second[key].lineno)
    for key in sorted(first.keys()-second.keys()):
        flag("removed_test",key,first[key].lineno,"old")
    for key in sorted(first.keys()&second.keys()):
        lhs,rhs=first[key],second[key]
        if signature(lhs)==signature(rhs):
            continue
        start=len(results)
        if assertions(lhs)!=assertions(rhs):
            flag("changed_assertion",key,rhs.lineno)
        if flow(lhs)!=flow(rhs):
            flag("changed_flow",key,rhs.lineno)
        if len(results)==start:
            flag("changed_inputs",key,rhs.lineno)
    owners,former=collection(old)
    classes,current=collection(new)
    for key in sorted(owners.keys() & classes.keys()):
        if owners[key][0]!=classes[key][0]:
            flag("class_header",key,classes[key][1])
    event_changes(former,current,"test_binding",flag)
    event_changes(selection(old),selection(new),"selection",flag)
    for line in nearby(a,b):
        flag("nearby_comment",None,line)
    return int(bool(results)),dict(before_sha256=old_hash,after_sha256=new_hash,findings=results,
                                   before_tests=len(first),after_tests=len(second))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_subparsers(dest="mode",required=True)
    review=modes.add_parser("compare")
    review.add_argument("old",type=Path)
    review.add_argument("new",type=Path)
    depth=modes.add_parser("depth")
    depth.add_argument("file",type=Path)
    depth.add_argument("--line",type=int,action="append",default=[])
    args=parser.parse_args()
    try:
        if args.mode=="compare":
            return compare(args.old,args.new)
        text,_,digest=source(args.file)
        return 0,dict(sha256=digest,lines=depths(text,args.line))
    except (OSError,ValueError,RecursionError,SyntaxError,tokenize.TokenError) as e:
        return 2,dict(error=str(e) if type(e) is ValueError and str(e).isidentifier() else type(e).__name__)


if __name__=="__main__":
    code,data=main()
    print(json.dumps(dict(data,runtime_verified=False)))
    sys.exit(code)
