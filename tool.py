# Created and owned by Shoukhin.
"""Allocate aligned subnet blocks from a finite offline pool."""
import argparse
import ipaddress
import json

def network(value):
    if not isinstance(value,str) or "/" not in value or "%" in value:
        raise ValueError("canonical CIDR required")
    return ipaddress.ip_network(value,strict=True)

def plan(pool,reserved,requests):
    p=network(pool)
    bits=p.max_prefixlen
    if not isinstance(reserved,list) or not isinstance(requests,list):
        raise ValueError("reserved and request arrays required")
    occupied=[]
    for item in reserved:
        n=network(item)
        if n.version!=p.version or not n.subnet_of(p):
            raise ValueError("reservation outside pool")
        occupied.append((int(n.network_address),int(n.broadcast_address)+1))
    merged=[]
    for a,b in sorted(occupied):
        if merged and a<=merged[-1][1]:
            merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
        else:merged.append((a,b))
    start=int(p.network_address);end=int(p.broadcast_address)+1
    free=[]
    for a,b in merged:
        if start<a:free.append((start,a))
        start=b
    if start<end:free.append((start,end))
    parsed=[];seen=set()
    for item in requests:
        if not isinstance(item,dict):raise ValueError("invalid request")
        name=item.get("id");prefix=item.get("prefix_length")
        if not isinstance(name,str) or not name.strip() or name in seen or type(prefix) is not int or not p.prefixlen<=prefix<=bits:
            raise ValueError("invalid request ID or prefix length")
        seen.add(name);parsed.append((prefix,name))
    allocations=[];unplaced=[]
    for prefix,name in sorted(parsed):
        size=1<<(bits-prefix)
        for i,(a,b) in enumerate(free):
            aligned=((a+size-1)//size)*size
            if aligned+size>b:continue
            cls=ipaddress.IPv4Network if p.version==4 else ipaddress.IPv6Network
            allocations.append({"id":name,"prefix":str(cls((aligned,prefix))),"addresses":size})
            replacement=[]
            if a<aligned:replacement.append((a,aligned))
            if aligned+size<b:replacement.append((aligned+size,b))
            free[i:i+1]=replacement
            break
        else:unplaced.append({"id":name,"prefix_length":prefix})
    return {"pool":str(p),"allocations":allocations,"unplaced":unplaced,
            "remaining_addresses":sum(b-a for a,b in free)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");a=p.parse_args()
    try:
        with open(a.file,encoding="utf-8") as f:x=json.load(f)
        if not isinstance(x,dict):raise ValueError("object required")
        print(json.dumps(plan(x.get("pool"),x.get("reserved"),x.get("requests")),indent=2))
    except (OSError,ValueError):p.error("invalid subnet inventory")
if __name__=="__main__":main()
