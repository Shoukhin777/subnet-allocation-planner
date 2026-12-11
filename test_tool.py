# Created and owned by Shoukhin.
import unittest
import ipaddress
from tool import plan
def r(name,p):return {"id":name,"prefix_length":p}
class Tests(unittest.TestCase):
    def test_alignment(self):
        x=plan("192.0.2.0/24",["192.0.2.0/26"],[r("a",26),r("b",27)])
        self.assertEqual([a["prefix"] for a in x["allocations"]],["192.0.2.64/26","192.0.2.128/27"])
        self.assertEqual(x["remaining_addresses"],96)
    def test_largest_first(self):
        x=plan("192.0.2.0/24",[],[r("small",28),r("large",25)])
        self.assertEqual(x["allocations"][0]["id"],"large")
    def test_overlap_reserved(self):
        self.assertEqual(plan("192.0.2.0/24",["192.0.2.0/25","192.0.2.0/26"],[])["remaining_addresses"],128)
    def test_unplaced(self):
        x=plan("192.0.2.0/24",["192.0.2.0/25"],[r("a",24),r("b",25)])
        self.assertEqual(x["unplaced"],[r("a",24)])
        self.assertEqual(x["remaining_addresses"],0)
    def test_ipv6(self):
        x=plan("2001:db8::/32",[],[r("a",64),r("b",64)])
        self.assertEqual(x["allocations"][1]["prefix"],"2001:db8:0:1::/64")
        self.assertEqual(x["remaining_addresses"],2**96-2*2**64)
    def test_no_overlap(self):
        x=plan("192.0.2.0/24",["192.0.2.0/27"],[r(str(i),27) for i in range(10)])
        nets=[ipaddress.ip_network(a["prefix"]) for a in x["allocations"]]
        self.assertEqual(len(nets),7)
        self.assertTrue(all(not a.overlaps(b) for i,a in enumerate(nets) for b in nets[i+1:]))
    def test_invalid(self):
        for args in (("192.0.2.1/24",[],[]),("192.0.2.0/24",["198.51.100.0/24"],[]),("192.0.2.0/24",[],[r("a",23)]),("192.0.2.0/24",[],[r("a",True)]),("192.0.2.0/24",[],[r("a",26),r("a",27)])):
            with self.assertRaises(ValueError):plan(*args)
