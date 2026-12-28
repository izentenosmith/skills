# Detection Signals — Reproducible Grep Appendix

> Copy-pasteable detection commands for the rubric's anti-patterns, each with its **confidence tag**
> (✅ decidable / ⚠️ proxy / 🔬 needs-data — see [`scoring.md`](scoring.md)). Run them from the
> evidence root. They make evaluations reproducible and feed the triage signal-scan. A match is a
> *candidate* finding: ✅ signals are usually conclusive, ⚠️ need the object read in context, and 🔬
> need a live network. Each section has a table and a code block; copy commands from either as they are.
>
> The signals that need a graph or address arithmetic — overlap, containment, articulation points,
> bridges, connectivity, shadowed rules — are **not grep problems**. Build `topology.json` and run
> `python3 scripts/netgraph.py analyze topology.json` on it. Grep finds the lines; the graph finds the structure.

## Platform notes

The commands are written for **Terraform/azurerm** and **Cisco IOS/NX-OS**, the most common evidence.
On another platform the anti-pattern holds; the signal changes.

| Concern | Terraform azurerm | Terraform AWS / GCP | Bicep / ARM | Cisco IOS / NX-OS | Junos | FortiOS | Kubernetes / compose |
|---|---|---|---|---|---|---|---|
| Network and prefix | `azurerm_virtual_network.address_space`, `azurerm_subnet.address_prefixes` | `aws_vpc.cidr_block`, `aws_subnet.cidr_block`; `google_compute_subnetwork.ip_cidr_range` | `Microsoft.Network/virtualNetworks` `addressPrefixes` | `ip address A M`, `interface Vlan` | `family inet address` | `set ip` under `config system interface` | `ipam.config.subnet` in compose; pod/service CIDRs in CNI config |
| Filter rule | `azurerm_network_security_rule` / `security_rule {}` | `aws_security_group(_rule)`, `aws_network_acl`; `google_compute_firewall` | `securityRules` | `access-list`, `ip access-list extended` | `security policies`, `firewall filter` | `config firewall policy` | `kind: NetworkPolicy` |
| Any source | `source_address_prefix = "*"`, `"Internet"`, `"0.0.0.0/0"` | `cidr_blocks = ["0.0.0.0/0"]`, `source_ranges = ["0.0.0.0/0"]` | `"sourceAddressPrefix": "*"` | `permit … any` | `source-address any` | `set srcaddr "all"` | `ingress: - {}` |
| Steering route | `azurerm_route.next_hop_type = "VirtualAppliance"` | `aws_route.network_interface_id`, `google_compute_route.next_hop_ip` | `routes[].nextHopType` | `ip route` | `routing-options static` | `config router static` | — |
| Peering / transit | `azurerm_virtual_network_peering` | `aws_vpc_peering_connection`, `aws_ec2_transit_gateway*`; `google_compute_network_peering` | `virtualNetworkPeerings` | — | — | — | services on two compose networks |
| Tunnel crypto | `azurerm_virtual_network_gateway_connection.ipsec_policy` | `aws_vpn_connection` tunnel options | `ipsecPolicies` | `crypto isakmp policy`, `crypto ikev2 proposal` | `security ike`, `security ipsec` | `config vpn ipsec phase1-interface` | — |
| Public exposure | `azurerm_public_ip`, `public_network_access_enabled` | `associate_public_ip_address`, `map_public_ip_on_launch` | `publicIPAddresses`, `publicNetworkAccess` | `ip nat inside source static` | `static-nat` | `config firewall vip` | `type: LoadBalancer`, `ports:` publishing |

> ⚠️ **These are triage starting points, not a validated linter.** HCL, Bicep and vendor configs are
> nested; one-line grep can't follow a rule's association to a subnet or an ACL's binding to an
> interface. Read the object in context before recording a finding. Rule ordering, inheritance and
> platform defaults decide whether a matched line has any effect.

## Segmentation

| Anti-pattern | Command | Conf. |
|---|---|---|
| AWS open security group | `grep -rnE 'cidr_blocks\s*=\s*\["0\.0\.0\.0/0"\]' --include='*.tf' .` | ⚠️ (read ingress vs egress) |
| ACL with no explicit deny at the end | review per ACL. Grep lists the candidates: `grep -rnE 'ip access-list' configs/` | ⚠️ (IOS has an implicit deny; cite it) |

```bash
# Any source on inbound rules — ⚠️ (read the direction, access and ports)
grep -rnE 'source_address_prefix(es)?\s*=\s*\[?"(\*|Internet|0\.0\.0\.0/0|Any)"' --include='*.tf' .
# Management ports in an inbound allow — ⚠️, then ✅ once the source and access are confirmed
grep -rnE 'destination_port_ranges?\s*=\s*\[?"?(22|23|3389|161|445|5985|5986)"?' --include='*.tf' .
# Port wildcards — ⚠️
grep -rnE 'destination_port_ranges?\s*=\s*\[?"(\*|0-65535|1-65535)"' --include='*.tf' .
# IOS permit any any — ✅
grep -rnE '^\s*(access-list \S+ (extended )?)?([0-9]+ )?permit (ip|tcp|udp) any any( log[a-z-]*)?\s*$' configs/
# Namespace without NetworkPolicy — ✅ when the manifests are complete
comm -23 <(grep -rhoE 'namespace:\s*\S+' k8s/ | sort -u) <(grep -rlE 'kind:\s*NetworkPolicy' k8s/ | xargs grep -hoE 'namespace:\s*\S+' | sort -u)
# Allow-all NetworkPolicy — ✅
grep -rnE -A1 '^\s*(ingress|egress):' k8s/ | grep -E '(-|\[)\s*\{\}'
# Trunk carrying every VLAN — ✅
grep -rnE 'switchport trunk allowed vlan (all|1-4094)' configs/
# Rules without description — ⚠️ (compare with the rule count)
grep -rnE 'resource "azurerm_network_security_rule"' -A12 --include='*.tf' . | grep -c description
```

## Addressing

| Anti-pattern | Command | Conf. |
|---|---|---|
| Inventory of prefixes (input to the overlap check) | `grep -rnoE '([0-9]{1,3}\.){3}[0-9]{1,3}/[0-9]{1,2}' --include='*.tf' --include='*.bicep' --include='*.json' . configs/` | — (feed `networks[]`; overlap is computed) |
| Non-private internal prefixes | from the inventory: anything outside `10/8`, `172.16/12`, `192.168/16`, `100.64/10` | ✅ for the range; ownership is 🔬 |
| IOS interface addresses | `grep -rnE '^\s*ip address ([0-9.]+) ([0-9.]+)' configs/` | — (feed the model) |

```bash
# Very large subnets — ⚠️
grep -rnE 'address_prefix(es)?\s*=\s*\[?"[0-9.]+/(8|9|1[0-6])"' --include='*.tf' .
```

## Routing

| Anti-pattern | Command | Conf. |
|---|---|---|
| OSPF on non-passive user interfaces | `grep -rnE 'passive-interface' configs/` vs. the interfaces facing hosts | ⚠️ |
| Static routes | `grep -rcE '^\s*ip route ' configs/` | ⚠️ (sprawl is a judgement on the count) |

```bash
# eBGP neighbours, then their filters — ✅ by set difference per neighbour
grep -rnE 'neighbor \S+ remote-as' configs/
grep -rnE 'neighbor \S+ (prefix-list|route-map|maximum-prefix|filter-list)' configs/
# OSPF without authentication — ✅ (compare with the process count; interfaces: `ip ospf authentication`)
grep -rnE '^router ospf' -A20 configs/ | grep -c authentication
# Null routes — ✅ (read whether the range is in use); azurerm: next_hop_type = "None"
grep -rnE 'ip route .* (Null0|null0)' configs/
# Default route to an NVA — ✅ (feed a `route` edge)
grep -rnE 'address_prefix\s*=\s*"0\.0\.0\.0/0"' -A3 --include='*.tf' . | grep VirtualAppliance
# Peering transit flags — ✅ for the flag; intent is ⚠️
grep -rnE '(allow_forwarded_traffic|allow_gateway_transit|use_remote_gateways)\s*=\s*true' --include='*.tf' .
```

## Services

| Anti-pattern | Command | Conf. |
|---|---|---|
| PaaS public access left on | `grep -rnE 'public_network_access_enabled\s*=\s*true' --include='*.tf' .` | ✅ |
| Per-NIC public IPs | `grep -rnE 'public_ip_address_id\s*=' --include='*.tf' .`; AWS `associate_public_ip_address\s*=\s*true` | ✅ |
| Single DNS server | `grep -rnE 'dns_servers\s*=\s*\[[^],]*[^],[:space:]][^],]*\]' --include='*.tf' .` (an empty list means the platform's own DNS); IOS `ip name-server` count | ✅ |

```bash
# Gateway SKU / active-active — ✅ for config; capacity is ⚠️
grep -rnE -A20 'resource "azurerm_[a-z_]*gateway"' --include='*.tf' . | grep -E '(sku|sku_name|active_active[a-z_]*)\s*='
# LB without probe — ✅
find . -name '*.tf' -exec awk '/resource "azurerm_lb_rule"/{r=FILENAME":"FNR;p=0} r&&/probe_id/{p=1} r&&/^}/{if(!p)print r;r=""}' {} +
```

## Security

| Anti-pattern | Command | Conf. |
|---|---|---|
| No logging / NTP | absence of `logging host`, `ntp server`; azurerm absence of `azurerm_network_watcher_flow_log` (a VNet target; one on an NSG is retiring) | ✅ for the config |

```bash
# Telnet / HTTP management — ✅
grep -rnE 'transport input (telnet|all)|^ip http server|set system services telnet' configs/
# Weak IKE/IPsec, IOS — ✅
grep -rnE 'encr(yption)? (des|3des)|(hash|integrity) (md5|sha|sha1)$|group (1|2|5)$|esp-(des|3des|md5-hmac)|aggressive-mode client-endpoint' configs/
# Weak IKE/IPsec, azurerm — ✅
grep -rnE '(ike|ipsec)_encryption\s*=\s*"(DES|DES3)"|dh_group\s*=\s*"(DHGroup1|DHGroup2)"' --include='*.tf' .
# VTY lines without access-class — ✅ (compare with the VTY blocks)
grep -rnE '^line vty' -A6 configs/ | grep -c access-class
# TLS verification disabled — ✅
grep -rnE 'insecure_skip_verify\s*[:=]\s*true|verify\s*=\s*False|rejectUnauthorized:\s*false' .
```

### Secrets: run these before opening any file

They print `file:line` and the kind, never the value. Keep it that way: don't drop the `-o` or the
`cut`, and don't open a line they list. All are ✅.

```bash
# SNMP v1/v2c community; then the ones left at a default value
grep -rnoE 'snmp-server (community|host [^ ]+( (traps|informs))?( version (1|2c))?) |set snmp community ' configs/
grep -rniE 'community "?(public|private)("|\s|$)' configs/ | cut -d: -f1,2
# Reversible or cleartext passwords
grep -rnoE '(^|\s)password ([07] )?' configs/
# IPsec pre-shared keys: IKEv2 keyring or profile, IKEv1, FortiOS
grep -rnoE 'pre-shared-key |crypto isakmp key |set psksecret ' configs/
# RADIUS and TACACS+ keys, routing, NTP and HSRP/VRRP authentication, key chains, plaintext user secrets
grep -rnE '(radius|tacacs).* key |^ *(server-private .*)?key ([0-9] )?[^ ]+$|key-string |message-digest-key |authentication-key |(standby|vrrp) .*authentication |username .* (password|secret) 0 ' configs/ | cut -d: -f1,2
# Secrets in IaC, one kind per run
for k in shared_key password client_secret authorization_key secret_key access_key; do
  echo "$k:"; grep -rnE "$k\s*=\s*\"[^\$]" --include='*.tf' --include='*.tfvars' . | cut -d: -f1,2
done
```

## Resilience (inputs for the graph)

| Signal | Command | Conf. |
|---|---|---|
| LAG / port-channel members | `grep -rnE 'channel-group [0-9]+' configs/` | — (feed `redundancy_group`) |
| STP disabled | `grep -rnE 'no spanning-tree' configs/` | ✅ |

```bash
# HA pairing: feed `shared_config`, or `shared_fate` when the units share a control plane, host or zone; azurerm: zones =
grep -rnE '^\s*(standby|vrrp) [0-9]+|config system ha|redundancy-group' configs/
# STP root priority — ✅
grep -rnE 'spanning-tree vlan \S+ (priority|root)' configs/
# Backup path tracking — ✅ for presence; behaviour is 🔬
grep -rnE 'ip sla|track [0-9]+|bfd' configs/
```
