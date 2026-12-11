# subnet-allocation-planner

Created and owned by Shoukhin.

Allocate aligned IPv4 or IPv6 subnets from a declared address pool around reserved ranges.

## Usage (Python 3.10+)

```sh
python tool.py pool.json
python -m unittest -v
```

Example JSON input:

```json
{
  "pool": "192.0.2.0/24",
  "reserved": [
    "192.0.2.0/26"
  ],
  "requests": [
    {
      "id": "segment-a",
      "prefix_length": 26
    },
    {
      "id": "segment-b",
      "prefix_length": 27
    }
  ]
}
```

Uses strict canonical CIDRs and integer intervals. Requests are processed largest first, then by ID; each receives the lowest available aligned block. Reserved ranges may overlap and are merged. Unplaceable requests are listed without assigning a conflicting subnet. Counts represent total addresses, not usable IPv4 host counts. This is a greedy planner, not a live IPAM system; it does not discover leases, routes, reserved addresses outside the supplied inventory or configure devices. Use documentation prefixes for public examples.

## License
MIT. See LICENSE.
