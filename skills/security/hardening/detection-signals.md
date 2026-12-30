# Detection Signals — Read-Only Checks per Control

> The command that reads each control, per distro and per cloud, with its **confidence tag**
> (✅ decidable / ⚠️ proxy / 🔬 needs-data — see [`scoring.md`](scoring.md)). IDs match the catalogue
> in [`design-patterns.md`](design-patterns.md) §2.
>
> **Every command here is read-only.** None installs, restarts, reloads or writes, and none prints a
> secret: keep the redacting `sed`, `-c`, `-l` and field filters when you adapt one. Most host checks
> need root to see everything; run them only with the user's say-so, or ask the user to run them and
> paste the output. Prefer commands that show the **effective** state (`sshd -T`, `sysctl`,
> `nft list ruleset`, the cloud API) over reading a config file that a later drop-in overrides.
>
> Scanners cover hundreds of checks consistently, but the **user** runs them (see "Scanners and active probes"):
> ask for their output, and use the commands here to confirm a finding in context or to fill gaps.
>
> In the blocks, each comment gives the control ID, the confidence tag and the pass condition for the
> commands under it.

## Platform detection (run first)

| What | Command |
|---|---|
| OS family and version | `cat /etc/os-release` |
| Init system | `ps -p 1 -o comm=` (`systemd`, `init` → check `/sbin/openrc`, `runit`) |
| Package manager | `command -v apt dnf yum zypper apk pacman 2>/dev/null` |
| Firewall front-end | `command -v nft iptables firewall-cmd ufw 2>/dev/null` |
| MAC | `command -v getenforce aa-status 2>/dev/null` |
| In a container? | `cat /proc/1/cgroup; ls /.dockerenv /run/.containerenv 2>/dev/null` |
| Cloud | `cat /sys/class/dmi/id/sys_vendor /sys/class/dmi/id/product_name 2>/dev/null` (Amazon EC2, Microsoft Corporation/Virtual Machine, Google, OracleCloud) — read-only, no metadata calls needed |

## identity

```bash
# IDN-01 ✅ pass: only root
awk -F: '$3==0{print $1}' /etc/passwd
# IDN-01 ⚠️ pass: no shared logins (admin, ubuntu, ec2-user) used by several people
last -n 50; lastlog | grep -v 'Never'
# IDN-01 ⚠️ pass: one owner's keys per account
for f in /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys; do echo "$f $(grep -c . "$f" 2>/dev/null)"; done
# IDN-09 ✅ pass: empty
awk -F: '$2==""{print $1}' /etc/shadow
# IDN-10 ✅ pass: empty (no MD5 hashes)
awk -F: '$2 ~ /^\$1\$/{print $1}' /etc/shadow
# IDN-10 ✅ pass: minlen ≥ 14 (generated) / 12 (chosen), lockout configured
grep -Ev '^[[:space:]]*(#|$)' /etc/security/pwquality.conf /etc/security/faillock.conf 2>/dev/null
grep -E '^PASS_(MAX|MIN|WARN)_' /etc/login.defs
# IDN-11 ✅ pass: parses; no NOPASSWD: ALL for humans
visudo -c; grep -rnE 'NOPASSWD|ALL[[:space:]]*=[[:space:]]*\(ALL(:ALL)?\)[[:space:]]*ALL' /etc/sudoers /etc/sudoers.d/
# IDN-11 ✅ pass: 440 root
stat -c '%a %U %n' /etc/sudoers /etc/sudoers.d/*
# IDN-11 ✅ pass: L/LK (locked) or policy-approved
passwd -S root
# IDN-06 ✅ pass: only named admins; docker/lxd treated as root-equivalent
getent group sudo wheel admin docker lxd libvirt
# IDN-12 ⚠️ pass: dormant accounts justified (then `chage -l <user>` per human)
lastlog -b 90 | awk 'NR>1 && $0 !~ /Never/'
# Service accounts with a shell ✅ pass: only sync/shutdown/halt
awk -F: -v m="$(awk '/^UID_MIN/{print $2}' /etc/login.defs)" '$3<(m?m:1000) && $1!="root" && $7!~/(nologin|false)$/{print $1,$7}' /etc/passwd
```

OpenRC/Alpine: `passwd -S` needs the `shadow` package; `doas` replaces `sudo` — read `/etc/doas.conf`.

**More identity checks (H3, H5, H6):**

```bash
# IDN-12 ✅ pass: none (locked accounts that still have keys)
passwd -S -a 2>/dev/null | awk '$2~/^L/{print $1}' | while read u; do h=$(getent passwd "$u" | cut -d: -f6); [ -s "$h/.ssh/authorized_keys" ] && echo "LOCKED-BUT-HAS-KEYS $u"; done
# IDN-15 ✅ pass: no wildcards or negations; logging defaults present
grep -rnE 'NOPASSWD|ALL[[:space:]]*=.*\*|![[:space:]]*/|!authenticate|timestamp_timeout|Defaults.*(logfile|log_input|use_pty)' /etc/sudoers /etc/sudoers.d/ 2>/dev/null
# IDN-15 ✅ pass: none for non-admins (editors, pagers and interpreters give a shell)
grep -rnE '/(vi|vim|nano|less|more|man|python[0-9.]*|perl|ruby|find|awk|tar|env)\b' /etc/sudoers /etc/sudoers.d/
# IDN-17 ✅ pass: other denies; no nullok/rhosts; su wheel-restricted; each sufficient justified (RHEL also: authselect current)
cat /etc/pam.d/other; grep -RInE 'nullok|pam_rhosts|pam_permit\.so|sufficient' /etc/pam.d/; grep -RIn pam_wheel /etc/pam.d/su
find / -xdev \( -name .rhosts -o -name hosts.equiv \) 2>/dev/null
# IDN-18 ✅ pass: no system account has a shell listed in /etc/shells
awk -F: -v m="$(awk '/^UID_MIN/{print $2}' /etc/login.defs)" '$3<(m?m:1000) && $1!="root"{print $1,$7}' /etc/passwd; cat /etc/shells
# IDN-19 ✅ pass: no nullok; publickey,keyboard-interactive; usepam yes (globally and per Match block, NET-13)
grep -nE 'pam_google_authenticator|pam_oath|pam_u2f|nullok' /etc/pam.d/sshd; sshd -T | grep -Ei '^(authenticationmethods|usepam|kbdinteractiveauthentication)'
# H5 ✅ pass: none on servers (reads key files; prints paths only)
for k in /root/.ssh/id_* /home/*/.ssh/id_*; do case $k in *.pub) ;; *) [ -f "$k" ] && ssh-keygen -y -P '' -f "$k" >/dev/null 2>&1 && echo "UNPROTECTED $k";; esac; done
# H3 ⚠️ pass: forced commands don't point at shell scripts
grep -RIn 'command=' /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys 2>/dev/null
# IDN-14 🔬 pass: present — breach-notification subscription and password screening (IdP setting, pam_pwquality dictionary)
```

**Cloud identity (read-only):**

| ID | AWS | Azure | Google Cloud | OCI |
|---|---|---|---|---|
| IDN-02 | `aws iam generate-credential-report; aws iam get-credential-report` (mfa_active per user); Identity Center MFA settings | `az rest --method get --url "https://graph.microsoft.com/v1.0/policies/identitySecurityDefaultsEnforcementPolicy"`; Conditional Access policy export; `az ad user list` + MFA registration report | Admin console 2SV enforcement report; `gcloud organizations get-iam-policy` for privileged principals | `oci iam user list` (`is-mfa-activated`) |
| IDN-06 | `aws iam list-attached-user-policies`/`list-entities-for-policy --policy-arn arn:aws:iam::aws:policy/AdministratorAccess` | `az role assignment list --all --include-inherited -o table` (Owner/Contributor at subscription scope) | `gcloud projects get-iam-policy <p>` (`roles/owner`, `roles/editor`) | `oci iam policy list --compartment-id <tenancy>` (`manage all-resources`) |
| IDN-07/08 | credential report `access_key_1_last_rotated`; `aws iam list-access-keys` | `az ad app credential list --id <app>` (`endDateTime`) | `gcloud iam service-accounts keys list --iam-account <sa>` (user-managed keys, `validAfterTime`) | `oci iam customer-secret-key list`, `api-key list` |
| IDN-03 | same principal in prod and non-prod account assignments | same object ID with roles in both subscriptions | same member in prod and non-prod project policies | same user in both compartments' policies |

## network

```bash
# NET-04, HST-01 ✅ pass: every listener in the role's baseline; admin ports bound to private/loopback addresses (busybox: netstat -tulpn)
ss -tulpn
# NET-13 ✅ pass: root login no; password and keyboard-interactive no; empty no; maxauthtries ≤ 4; no CBC ciphers, no hmac-md5/-sha1, no diffie-hellman-group1/group14-sha1
# Plain -T gives the global values only: a Match block can turn passwords or root login back on.
K='^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|permitemptypasswords|pubkeyauthentication|maxauthtries|x11forwarding|allowusers|allowgroups|clientaliveinterval|ciphers|macs|kexalgorithms)'
sshd -T | grep -Ei "$K"
grep -niE '^[[:space:]]*(match|include)[[:space:]]' /etc/ssh/sshd_config /etc/ssh/sshd_config.d/*.conf 2>/dev/null
# then once per Match block, with a user (a real member, for Match Group) and address it selects:
sshd -T -C user=<u>,host=<h>,addr=<ip> | grep -Ei "$K"
# NET-12 ✅ pass: default inbound drop/reject for IPv4 **and** IPv6; only baseline ports
ufw status verbose                                               # Debian/Ubuntu
firewall-cmd --state && firewall-cmd --list-all-zones            # RHEL/SUSE
nft list ruleset; iptables -S; ip6tables -S                      # any (Alpine: rc-service nftables status)
# NET-11 ✅ pass: empty (or justified internal-only); -u covers TFTP 69 and SNMP 161
ss -tulnp | grep -E ':(21|23|69|111|139|445|513|514|161)\b'
# HST-08 ✅ pass: forward 0 (unless router); redirects 0; source route 0; rp_filter 1/2; syncookies 1
sysctl net.ipv4.ip_forward net.ipv4.conf.all.accept_redirects net.ipv4.conf.all.send_redirects net.ipv4.conf.all.accept_source_route net.ipv4.conf.all.rp_filter net.ipv4.tcp_syncookies net.ipv6.conf.all.accept_redirects
```

**More network checks (H8, H27):**

```bash
# NET-15 ✅ pass: default drop with named destinations on servers
nft list chain inet filter output 2>/dev/null; iptables -S OUTPUT; ip6tables -S OUTPUT
# NET-16 ✅ pass: none inward (from an exposed-tier host; plus cloud egress rules from exposed subnets to internal CIDRs)
ss -tnp state established '( dport = :22 or dport = :3389 or dport = :5432 or dport = :3306 )'
# NET-17 ✅ pass: logging before drops; invalid dropped; martians logged; cloud flow logs on
nft list ruleset | grep -E 'log prefix|ct state invalid'; sysctl net.ipv4.conf.all.log_martians
# NET-18 ✅ pass: PMTUD/NDP types allowed, echo rate-limited, rp_filter 1/2
nft list ruleset | grep -iE 'icmp'; sysctl net.ipv4.conf.all.rp_filter net.ipv4.icmp_echo_ignore_broadcasts net.ipv4.icmp_ratelimit
# NET-19 ⚠️ pass: ordered before network-pre.target; file parses (-c only checks); running ruleset matches it
systemctl show nftables firewalld -p Before -p WantedBy 2>/dev/null; nft -c -f /etc/nftables.conf; nft list ruleset
# NET-20 ✅ with output pass: everything seen is in the register (plus DHCP leases, cloud inventory APIs)
ip neigh show
```

**Cloud exposure (read-only):**

| ID | AWS | Azure | Google Cloud | OCI |
|---|---|---|---|---|
| NET-01/02/04 | the security-group query below; NACLs | the NSG query below; rules with empty `description` | `gcloud compute firewall-rules list --filter="direction=INGRESS AND sourceRanges:(0.0.0.0/0 ::/0)"` | `oci network security-list list`, `nsg rules list` (`source` `0.0.0.0/0` or `::/0`) |
| NET-03 | `aws ec2 describe-instances --query "Reservations[].Instances[?PublicIpAddress]"` | `az network public-ip list` → attached `ipConfiguration` on a NIC (not an LB/gateway) | `gcloud compute instances list --format="table(name,networkInterfaces[].accessConfigs[].natIP)"` | `oci compute instance list-vnics` (`public-ip`) |
| NET-08 | `aws rds describe-db-instances --query "DBInstances[?PubliclyAccessible]"`; S3/endpoint policies | `az storage account list --query "[].{n:name,p:publicNetworkAccess,d:networkRuleSet.defaultAction}"`; `az sql server list` (`publicNetworkAccess`) + firewall rules | `gcloud sql instances list` (`ipConfiguration.ipv4Enabled`, `authorizedNetworks`) | `oci db autonomous-database list` (`is-access-control-enabled`, whitelisted IPs) |
| NET-06/07 | `aws ec2 describe-vpc-peering-connections`, route tables; CIDR overlap | `az network vnet list` (address spaces), `vnet peering list` | `gcloud compute networks peerings list` | `oci network drg-attachment list` |
| NET-09 | route tables with `0.0.0.0/0 → igw-` on private subnets; NAT GW presence | subnets with no NAT gateway and default outbound; UDRs | Cloud NAT config; instances with external IPs | NAT gateway + route rules |
| NET-10 | Shield subscriptions; WAF web ACL associations | `az network ddos-protection list`; VNet `ddosProtectionPlan`; WAF policies on App Gateway/Front Door | Cloud Armor policies on backend services | WAF policies |

```bash
# NET-01/02/04: groups and rules open to any IPv4 or IPv6 address
aws ec2 describe-security-groups --query "SecurityGroups[?IpPermissions[?IpRanges[?CidrIp=='0.0.0.0/0'] || Ipv6Ranges[?CidrIpv6=='::/0']]].[GroupId,GroupName,IpPermissions]"
az network nsg list --query "[].{nsg:name,open:securityRules[?direction=='Inbound' && access=='Allow' && (sourceAddressPrefix=='*' || sourceAddressPrefix=='Internet' || sourceAddressPrefix=='0.0.0.0/0' || sourceAddressPrefix=='::/0' || sourceAddressPrefixes[?@=='0.0.0.0/0' || @=='::/0'])]}"
```

## data

```bash
# DAT-01 ✅ pass: data and swap on crypt volumes (on-prem); on cloud, read the provider flag below
lsblk -o NAME,TYPE,FSTYPE,MOUNTPOINTS; blkid -t TYPE=crypto_LUKS; swapon --show
# DAT-02 ✅ pass: valid chain, SAN matches, not near expiry
openssl s_client -connect <host>:443 -servername <host> </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
# DAT-02 ✅ pass: the server **refuses** TLS 1.1. SECLEVEL=0 lets this client offer it; without it the
# client itself refuses and a bad server looks fine. "no protocols available" is the client: ⚠️, not a pass.
openssl s_client -connect <host>:443 -tls1_1 -cipher 'ALL:@SECLEVEL=0' </dev/null
# DAT-04 ✅ pass: no plaintext secrets — each prints **location and kind only**
gitleaks dir <path> --redact --no-banner --exit-code 0 -f json -r - | jq -c '.[]|{RuleID,File,StartLine}'
trufflehog filesystem <path> --no-verification --no-update --json 2>/dev/null | jq -c '{kind:.DetectorName,loc:(.SourceMetadata.Data|to_entries[0].value|{file,line})}'
grep -rIliE '://[^/:@[:space:]]+:[^/@[:space:]]+@|(password|passwd|secret|api[_-]?key|token|connectionstring)[A-Za-z0-9_-]*"?[[:space:]]*[:=]' /etc /opt /srv 2>/dev/null   # fallback
# DAT-04 ✅ pass: readable only by the service user (each candidate)
stat -c '%a %U:%G %n' <secret-file>
# Certificate renewal ✅ pass: automated
systemctl list-timers | grep -Ei 'certbot|acme'; crontab -l 2>/dev/null | grep -cEi 'certbot|acme'
```

**More data checks (H11, H26):**

```bash
# DAT-11 ✅ pass: TLS 1.2+; no 3DES/RC4/CBC-SHA1; profile from a maintained source
nginx -T 2>/dev/null | grep -E 'ssl_(protocols|ciphers|prefer)'; grep -rEn 'SSLProtocol|SSLCipherSuite' /etc/apache2 /etc/httpd 2>/dev/null
# DAT-12 ✅ pass: > 21 days left; renewal timer present (OpenRC: rc-update show; ls /etc/periodic/*); keys 600/640
echo | openssl s_client -connect <h>:443 -servername <h> 2>/dev/null | openssl x509 -noout -checkend $((21*86400))
systemctl list-timers --all | grep -Ei 'certbot|acme|lego'
stat -L -c '%a %U:%G %n' /etc/letsencrypt/live/*/privkey.pem /etc/ssl/private/* 2>/dev/null
# DAT-13 ✅ pass: 301 to HTTPS + HSTS; PostgreSQL 0 (`host` also accepts plaintext); MySQL ON; Postfix yes
curl -sI http://<h> | head -3; curl -sI https://<h> | grep -i strict-transport
grep -cE '^[[:space:]]*host(nossl)?[[:space:]]' "$(psql -Atc 'show hba_file')"
mysql -NBe "SHOW VARIABLES LIKE 'require_secure_transport'"
postconf smtpd_tls_auth_only
# DAT-14 ✅ pass: no CA key on service hosts; ≥ RSA-3072/P-256; SHA-256+
find / -xdev \( -name 'cakey*' -o -name 'ca.key' -o -name 'ca-key.pem' \) 2>/dev/null
openssl x509 -noout -text -in <cert> | grep -E 'Public-Key|Signature Algorithm|Not After'
# DAT-16 ✅ pass: swap on an encrypted volume; dumps off or root-only
swapon --show; sysctl fs.suid_dumpable kernel.core_pattern; coredumpctl list 2>/dev/null | head; ls -ld /var/crash 2>/dev/null; systemctl is-active kdump 2>/dev/null
# DAT-17 ✅ pass: stapled response where the CA supports it
openssl s_client -connect <h>:443 -servername <h> -status </dev/null 2>/dev/null | grep -A2 'OCSP Response'
# DAT-15 🔬 pass: evidence per disk — decommission records (crypto-erase / key destruction)
```

**Cloud data (read-only):**

| ID | AWS | Azure | Google Cloud | OCI |
|---|---|---|---|---|
| DAT-01 | `aws ec2 get-ebs-encryption-by-default`; `describe-volumes --query "Volumes[?!Encrypted]"`; `rds describe-db-instances` (`StorageEncrypted`) | `az vm list --query "[].{n:name,h:securityProfile.encryptionAtHost}"`; `az disk list` (`encryption.type`) | default (always on); CMEK via `gcloud compute disks describe` (`diskEncryptionKey`) | `oci bv volume get` (`kms-key-id`) |
| DAT-03 | `aws kms list-keys` + `get-key-rotation-status` | `az keyvault list` (`enablePurgeProtection`, `enableSoftDelete`); key `rotationPolicy` | `gcloud kms keys list --keyring … --location …` (`rotationPeriod`) | `oci kms management key list` |
| DAT-05 | `aws s3control get-public-access-block --account-id <id>`; `aws s3api get-bucket-policy-status` | `az storage account list --query "[].{n:name,b:allowBlobPublicAccess}"`; container `publicAccess` | `gcloud storage buckets describe gs://<b> --format="value(iam_configuration.public_access_prevention)"`; IAM `allUsers` | `oci os bucket get` (`public-access-type`) |
| DAT-06/07 | presigned URL lifetimes in code/config (max 7 days for SigV4); IAM user keys used by apps | `az storage account show` (`allowSharedKeyAccess`); SAS expiry in config; stored access policies | `gcloud storage sign-url` usage, HMAC keys `gcloud storage hmac list` | `oci os preauth-request list` (`time-expires`) |
| DAT-08 | RDS IAM auth, security groups, `pgaudit`/audit settings | SQL Entra-only auth, firewall rules, auditing settings | Cloud SQL IAM auth, authorized networks, audit flags | DB users and network ACLs |

## host

```bash
# HST-02 ✅ pass: inside security support (compare with the vendor lifecycle)
. /etc/os-release; echo "$ID $VERSION_ID"
# HST-03 ✅ pass: none past the window
apt list --upgradable 2>/dev/null | grep -i security      # Debian/Ubuntu
dnf updateinfo list --security                             # RHEL
zypper list-patches --category security                    # SUSE
apk list -u                                                # Alpine
checkupdates; arch-audit                                   # Arch
# HST-03 ✅ pass: automatic updates enabled, or an update manager enrolment
apt-config dump APT::Periodic::Unattended-Upgrade; systemctl is-enabled apt-daily-upgrade.timer   # Debian/Ubuntu
systemctl is-enabled dnf-automatic.timer                                                         # RHEL
systemctl list-timers | grep -Ei 'patch|transactional'                                           # SUSE
crontab -l 2>/dev/null | grep -cE 'apk|pacman'                                                   # Alpine/Arch (count only: cron lines can hold secrets)
# HST-03 ✅ pass: no reboot pending for weeks
test -f /var/run/reboot-required && cat /var/run/reboot-required.pkgs   # Debian/Ubuntu (RHEL: needs-restarting -r; SUSE: zypper needs-rebooting)
# HST-04 ✅ pass: no disabled signature checks; https repos (sed hides credentials in repo URLs)
grep -rnE 'trusted=yes|allow-insecure' /etc/apt/ 2>/dev/null | sed -E 's#://[^/@]+@#://<redacted>@#g'
grep -rnE 'gpgcheck[[:space:]]*=[[:space:]]*0' /etc/yum.repos.d /etc/dnf /etc/zypp/repos.d 2>/dev/null; grep -n '^SigLevel' /etc/pacman.conf 2>/dev/null
sed -E 's#://[^/@]+@#://<redacted>@#g' /etc/apk/repositories 2>/dev/null
# HST-01 ⚠️ pass: only the role's services
systemctl list-unit-files --type=service --state=enabled; systemctl list-units --type=socket   # systemd
rc-update show -v; rc-status --all                                                            # OpenRC
# HST-01 ⚠️ pass: gcc, gdb, tcpdump, nmap, telnet and X11 absent on prod servers (rpm -qa; apk info; pacman -Q)
dpkg-query -W -f='${Package}\n' | grep -xE 'gcc|gdb|tcpdump|nmap|telnet|xserver-xorg.*'
# HST-05 ✅ pass, in order: none; none; 644/≤640/644/≤640; none; 700/750
find / -xdev -type f -perm -0002 2>/dev/null
find / -xdev -type d -perm -0002 ! -perm -1000 2>/dev/null
stat -c '%a %n' /etc/passwd /etc/shadow /etc/group /etc/gshadow
find / -xdev \( -nouser -o -nogroup \) 2>/dev/null
stat -c '%a %n' /home/*
# HST-05 ✅ pass: 027 or 022
umask; grep -E '^UMASK' /etc/login.defs
# HST-06 ✅ pass: every binary owned by a distro package (dpkg -S / rpm -qf / pacman -Qo / apk info -W) and expected; diff against the previous scan
find / -xdev -type f \( -perm -4000 -o -perm -2000 \) 2>/dev/null
# HST-07 ✅ pass: nodev,nosuid (+noexec where the role allows); one path per findmnt call
for m in /tmp /var/tmp /dev/shm; do findmnt -no TARGET,OPTIONS -M "$m" || echo "NOT-A-MOUNT $m"; done
# HST-08 ✅ pass: 2, ≥1, 1, ≥1, 1, 1, ≥1, 0
sysctl kernel.randomize_va_space kernel.kptr_restrict kernel.dmesg_restrict kernel.yama.ptrace_scope fs.protected_symlinks fs.protected_hardlinks fs.protected_fifos fs.suid_dumpable
# HST-09 ✅ pass: Enforcing (RHEL family) / profiles loaded and enforcing (Debian/Ubuntu/SUSE)
getenforce; sestatus; aa-status
# HST-10 ✅ pass: yes / synchronised (OpenRC: chronyc tracking)
timedatectl show -p NTPSynchronized --value
# HST-11 ✅ pass: running / integrity check scheduled (or in cron)
systemctl is-active <edr-agent>; systemctl list-timers | grep aide
# HST-12 ✅ pass: enabled where available / loader password set (hash hidden)
mokutil --sb-state
grep -rE 'set superusers|password_pbkdf2' /boot/grub*/grub.cfg /etc/grub.d/ 2>/dev/null | sed -E 's/(grub\.pbkdf2\.[a-z0-9]+\.[0-9]+)\..*/\1.<redacted>/'
# HST-14 ⚠️ pass: managed (agent or ansible-pull timer); no unexpected changed files
systemctl is-active puppet salt-minion chef-client; dpkg --verify   # rpm -Va; pacman -Qkk; apk audit --system
# HST-15 ✅ pass: not privileged, non-root, no host net/PID, read-only root where possible
docker ps -q | xargs -r docker inspect --format '{{.Name}} priv={{.HostConfig.Privileged}} user={{.Config.User}} net={{.HostConfig.NetworkMode}} ro={{.HostConfig.ReadonlyRootfs}}'
kubectl get pods -A -o json | jq -r '.items[] | .metadata as $m | .spec as $s |
  (if $s.hostNetwork or $s.hostPID or $s.hostIPC then "host namespace" else empty end),
  (($s.containers + ($s.initContainers // []))[] | .name as $n | (.securityContext // {}) as $c |
    (if $c.privileged then "\($n) privileged" else empty end),
    (if ($c.runAsNonRoot // $s.securityContext.runAsNonRoot) != true
        and ($c.runAsUser // $s.securityContext.runAsUser // 0) == 0 then "\($n) may run as root" else empty end),
    (if $c.readOnlyRootFilesystem != true then "\($n) writable root" else empty end))
  | "\($m.namespace)/\($m.name): \(.)"'
```

**More host checks (H23, H25, H29, H30):**

```bash
# HST-04 ✅ pass: no insecure overrides; signature checks on
grep -rE 'AllowInsecure|allow-unauthenticated|AllowDowngradeToInsecure' /etc/apt 2>/dev/null; grep -RE 'localpkg_gpgcheck|repo_gpgcheck' /etc/dnf /etc/yum.conf 2>/dev/null
# HST-09 ✅ pass: runtime = configured = enforcing; no stray complain profiles
getenforce; sed -n 's/^SELINUX=//p' /etc/selinux/config; aa-status 2>/dev/null | grep -E 'complain|enforce'
# HST-10 ✅ pass: ≥ 3 sources, NTS or internal (timesyncd: timedatectl timesync-status)
chronyc -n sources; chronyc -n authdata 2>/dev/null
# HST-16 ✅ pass: locked loader where consoles are reachable (HST-12 command); ctrl-alt-del masked; sulogin on rescue; ≤ 2–3 kernels; serial-console, snapshot-share and volume-attach rights (§4) held by named roles
systemctl is-enabled ctrl-alt-del.target; systemctl cat rescue.service emergency.service 2>/dev/null | grep -E 'sulogin'
dpkg -l 'linux-image-*' | grep -c ^ii   # RHEL: rpm -q kernel | wc -l
# HST-17 ✅ pass: network daemons non-root and sandboxed, exposure score low (OpenRC: command_user, capabilities in /etc/init.d/<svc>)
systemd-analyze security --no-pager; systemctl show <unit> -p User -p NoNewPrivileges -p CapabilityBoundingSet -p ProtectSystem -p PrivateTmp
# HST-18 ✅ pass: limits set on exposed services; cores off
systemctl show <unit> -p MemoryMax -p TasksMax -p LimitNOFILE -p LimitCORE; grep -rE 'hard[[:space:]]+core' /etc/security/limits* 2>/dev/null; repquota -a 2>/dev/null
# HST-19 ✅ pass: separate where the role allows
for m in /tmp /var/tmp /var /var/log /home; do mountpoint -q $m && echo "sep $m" || echo "NOT-SEP $m"; done
# HST-20 ✅/⚠️ pass: database off-host or read-only; scheduled; reports read
grep -E '^(database|database_in|database_out)' /etc/aide/aide.conf /etc/aide.conf 2>/dev/null; stat -c '%U %a %n' <aide-db>; systemctl list-timers | grep -i aide; systemctl is-active wazuh-agent 2>/dev/null
# HST-21 ⚠️ pass: each extended ACL documented
getfacl -R -s -p /etc /home /srv 2>/dev/null | grep '^# file'
# HST-22 ✅ pass: blacklisted and not loaded
modprobe -c 2>/dev/null | grep -E '^(blacklist|install) +(cramfs|freevxfs|hfs|hfsplus|jffs2|udf|usb[-_]storage)'; lsmod | grep -E 'cramfs|hfs|udf|usb_storage'
# HST-23 ✅ pass: banner set
sshd -T | grep -i '^banner'; cat /etc/issue.net
# HST-24 ✅ pass: optional; a tripwire only
lsattr /etc/passwd /etc/shadow /etc/ssh/sshd_config 2>/dev/null; for m in /usr /boot; do findmnt -no TARGET,OPTIONS -M "$m" || echo "NOT-A-MOUNT $m"; done
# HST-25 ✅ pass: few distinct releases per role (run per host, count per role)
. /etc/os-release; echo "$ID $VERSION_ID"
# HST-08 ✅ pass: mitigated / not affected
grep -r . /sys/devices/system/cpu/vulnerabilities/ 2>/dev/null
```

**Admin workstation overlay (WKS, §8 of design-patterns):**

```bash
# WKS-01 ✅ pass: root and home on LUKS; no keyfile on an unencrypted partition
lsblk -o NAME,TYPE,FSTYPE,MOUNTPOINTS | grep -E 'crypt'; grep -Ev '^#' /etc/crypttab | awk '$3!="none" && $3!="-"'
# WKS-02 ✅ pass: lock on; ≤ 600 s
gsettings get org.gnome.desktop.screensaver lock-enabled; gsettings get org.gnome.desktop.session idle-delay   # GNOME
kreadconfig5 --file kscreenlockerrc --group Daemon --key Autolock                                              # KDE
# WKS-05 ✅ pass: no unprotected keys (the H5 loop above, on ~/.ssh); agent lifetime set
ssh-add -l
# WKS-03/04/06 🔬 pass: stated by the owner — travel, firmware and separation practice
```

**Windows hosts** (same controls, different commands): local admins `Get-LocalGroupMember Administrators`;
RDP exposure `Get-NetTCPConnection -LocalPort 3389 -State Listen`; firewall `Get-NetFirewallProfile`;
BitLocker `Get-BitLockerVolume`; updates `Get-HotFix | Sort InstalledOn`; Defender `Get-MpComputerStatus`;
audit policy `auditpol /get /category:*`; LAPS presence.

## service (only where the role exists)

```bash
# SVC-WEB-01 ✅ pass: workers non-root; docroot not owned or writable by the worker
ps -eo user:20,comm | grep -E 'nginx|apache2|httpd|caddy' | sort -u; find /var/www /srv/www -xdev \( -user www-data -o -user apache -o -user nginx -o -perm -o+w \) 2>/dev/null | head
# SVC-WEB-02 ✅ pass: $2y$/$2a$; no $apr1/{SHA}; files outside the docroot (prints username and hash prefix only)
awk -F: '{print $1, substr($2,1,4)}' /etc/nginx/*htpasswd* /etc/apache2/*htpasswd* /etc/httpd/*htpasswd* 2>/dev/null
# SVC-WEB-03 ✅ pass: On (not DetectionOnly past its end date)
grep -rEn '^[[:space:]]*SecRuleEngine' /etc/modsecurity* /etc/apache2 /etc/httpd /etc/nginx 2>/dev/null
# SVC-MAIL-01/02 ✅ pass: narrow mynetworks; reject_unauth_destination; AUTH only in TLS; disable_vrfy_command = yes; a size limit (Exim: exim -bP relay_from_hosts)
postconf -n | grep -E '^(mynetworks|smtpd_relay_restrictions|smtpd_recipient_restrictions|smtpd_tls_auth_only|smtpd_sasl_auth_enable|smtpd_tls_security_level|disable_vrfy_command|message_size_limit)'
# SVC-MAIL-03 ✅ pass: SPF -all (or ~all during rollout); DMARC with rua and a policy beyond none; DKIM ≥ 2048
dig +short TXT <d> | grep -i spf1; dig +short TXT _dmarc.<d>; dig +short TXT <sel>._domainkey.<d>
dig +short TXT <sel>._domainkey.<d> | tr -d '" ' | sed 's/.*p=//' | base64 -d 2>/dev/null | openssl pkey -pubin -inform DER -noout -text | head -1
# SVC-MAIL-04 ✅ pass: mode: enforce; TLS-RPT published
dig +short TXT _mta-sts.<d>; dig +short TXT _smtp._tls.<d>; curl -s https://mta-sts.<d>/.well-known/mta-sts.txt
# SVC-DNS-01..04 ✅ pass: recursion off on authoritative; transfers to named hosts; RRL on; no fixed query-source port; hmac-sha256 (-x hides TSIG secrets)
named-checkconf -px | grep -E 'recursion|allow-(query|recursion|transfer)|rate-limit|query-source|update-policy|algorithm'
grep -E 'access-control|interface|ratelimit' /etc/unbound/unbound.conf*   # Unbound
# SVC-DNS-04 ✅ pass: 600
stat -c '%a %U %n' /etc/bind/*.key /etc/named/*.key 2>/dev/null
# SVC-DNS-05 ✅ pass: expiry well ahead; DS present; "fully validated"
dig +dnssec +multi <d> SOA | grep -A1 RRSIG; dig +short DS <d>; delv <d> SOA
# SVC-DNS-06 ✅ pass: validation on; CAA present
resolvectl status 2>/dev/null | grep -E 'DNSSEC'; dig +short CAA <d>
# SVC-DB-01 ✅ pass: loopback or private addresses only
ss -tlnp | grep -E ':(3306|5432|1433|1521|27017|6379|9200)\b'
# SVC-DB-02..04 (PostgreSQL) ✅ pass: hostssl only; no trust; no md5; no 0.0.0.0/0 (LDAP and RADIUS secrets hidden)
psql -Atc "show listen_addresses" -c "show ssl" -c "show password_encryption"
grep -Ev '^[[:space:]]*(#|$)' "$(psql -Atc 'show hba_file')" | sed -E 's/((ldapbindpasswd|radiussecrets)[[:space:]]*=[[:space:]]*)("[^"]*"|[^[:space:]]+)/\1<redacted>/g'
# SVC-DB-02..04 (MySQL/MariaDB) ✅ pass: no anonymous, empty or % accounts; TLS required
mysql -NBe "SELECT user,host,plugin FROM mysql.user WHERE user='' OR host='%' OR authentication_string=''"; mysql -NBe "SHOW VARIABLES WHERE Variable_name IN ('bind_address','require_secure_transport','tls_version','local_infile')"
# SVC-DB-05/06 ✅ pass: 600; no key-bearing statements in logs (filenames only)
stat -c '%a %U %n' /root/.my.cnf /root/.pgpass /home/*/.my.cnf /home/*/.pgpass 2>/dev/null
grep -lEi 'pgp_sym_encrypt|aes_encrypt' /var/log/postgresql/* /var/log/mysql/* 2>/dev/null
# SVC-FILE-01 ✅ pass: no FTP listener (or chrooted legacy only); SFTP configured (check Match blocks, NET-13)
ss -tlnp | grep -E ':(20|21)\b'; sshd -T | grep -Ei '^(subsystem|chrootdirectory)'
# SVC-FILE-02 ✅ pass: no *, no no_root_squash; clients nosuid,nodev
exportfs -v 2>/dev/null; grep -Ev '^[[:space:]]*(#|$)' /etc/exports /etc/exports.d/* 2>/dev/null; findmnt -t nfs,nfs4 -o TARGET,OPTIONS
# SVC-VPN-01 ✅ pass: crl-verify and tls-crypt set; narrow push route; CA key absent from the server; peers individually listed
# OpenVPN: named directives only, since the file can hold inline private keys
grep -hE '^[[:space:]]*(port|proto|crl-verify|verify-client-cert|duplicate-cn|push|client-config-dir|cipher|data-ciphers|auth|tls-version-min|user|group|ca|key|tls-crypt|tls-crypt-v2|tls-auth)([[:space:]]|$)' /etc/openvpn/server*.conf /etc/openvpn/server/*.conf 2>/dev/null
find / -xdev \( -name 'ca.key' -o -name 'ca-key.pem' \) 2>/dev/null
wg show   # WireGuard; **not** `wg showconf`, which prints the private key
# SVC-VPN-02 ✅ pass: restricted on bastions, globally and per Match block (NET-13); no data-tier egress to port 22
sshd -T | grep -Ei '^(allowtcpforwarding|gatewayports|permittunnel|permitopen|allowagentforwarding)'
# H27 signal ✅ pass: no Tor daemon or relay on prod unless a ticketed exception
ss -tlnp | grep -E ':(9050|9001)\b'; pgrep -a tor
```

## continuity

| ID | AWS | Azure | Google Cloud | OCI | On-prem / host |
|---|---|---|---|---|---|
| CON-01 | `aws backup list-protected-resources` vs the asset register | `az backup item list --vault-name <v> -g <rg>`; VMs not in any vault | `gcloud backup-dr` protected resources; snapshot schedules | `oci bv volume-backup-policy-assignment` | backup, restic or borg entries in `systemctl list-timers --all`; cron |
| CON-02 | `aws backup list-backup-jobs --by-state FAILED` | `az backup job list --status Failed` | backup job history | backup job status | `restic snapshots --latest 3` / `borg list` dates |
| CON-03 | restore job history `aws backup list-restore-jobs` | `az backup job list --operation Restore` | restore history | restore history | restore test records — 🔬 if not supplied |
| CON-04 | restore targets outside the restore account/OU | `az backup job list --operation Restore` targets ≠ the restore resource group; non-empty restore RG | restores outside the restore project | restores outside the restore compartment | restore paths |
| CON-05 | `aws backup describe-backup-vault` (`Locked`, `MinRetentionDays`); S3 Object Lock | `az backup vault show` (`immutabilitySettings.state = Locked`, soft delete) | backup vault enforced retention | Object Storage retention rules (locked) | WORM target / offline copy evidence |
| CON-06 | vault in a separate backup account; vault access policy | vault in a separate subscription; RBAC on vault vs source | backup vault project ≠ source project | separate compartment/tenancy | separate credentials for the backup target |
| CON-07 | backup plan rules (retention, lifecycle) | `az backup policy show` (daily retention, instant-restore days) | backup plan retention | policy schedules | job retention flags |
| CON-08 | `DeletionProtection`/termination protection flags; SCP deny `Delete*` | `az lock list` per RG and resource | `gcloud alpha resource-manager liens list`; `deletionProtection` flags | IAM deny policies | — |
| CON-10 | KMS key deletion window; Route 53 export | `az keyvault show` (`enablePurgeProtection`) | `gcloud kms` destroy-scheduled duration | vault deletion protection | DNS zone export, IaC in VCS |

CON-11 and CON-12 are document checks: the backup scope manifest diffed against the asset register (every data store, config, custom-built software and key), and a declared standby tier with a failover test record per tier-1 asset. Without them they are 🔬.

## monitoring

```bash
# MON-02 ✅ pass: persistent and forwarded off-host (plus log-agent status)
[ -d /var/log/journal ] && echo persistent; grep -E '^Storage=' /etc/systemd/journald.conf; grep -rEn '^[^#]*@@?[A-Za-z0-9]' /etc/rsyslog.conf /etc/rsyslog.d/ 2>/dev/null
# MON-02 ✅ pass: auth log present and shipped — /var/log/auth.log (Debian/Ubuntu), /var/log/secure (RHEL), journalctl -u sshd (SUSE/Arch), /var/log/messages (Alpine)
# MON-03 ✅ pass: enabled with rules on /etc/passwd, /etc/shadow, /etc/sudoers*, /etc/ssh/sshd_config, privileged commands, time changes
auditctl -s; auditctl -l
# MON-07 ✅ pass: ≤ 7 days since the scanner's last run (its timestamps or report age)
```

| ID | AWS | Azure | Google Cloud | OCI |
|---|---|---|---|---|
| MON-01 | `aws cloudtrail describe-trails` (`IsMultiRegionTrail`, `IsOrganizationTrail`), `get-trail-status`; log bucket policy and retention | `az monitor diagnostic-settings subscription list`; Log Analytics retention; Entra sign-in/audit export | `gcloud logging sinks list`; Data Access audit config in IAM policy | `oci audit configuration get` (retention) |
| MON-04 | `aws cloudwatch describe-alarms` (`AlarmActions` non-empty) | `az monitor metrics alert list`; `az monitor action-group list --query "[].{name:name,enabled:enabled}"` (webhook URLs can hold tokens) | `gcloud alpha monitoring policies list` (notification channels) | `oci monitoring alarm list` (destinations) |
| MON-05 | Security Hub enabled standards; Config recorder | `az security pricing list`; secure score; Advisor recommendations | `gcloud scc` findings | Cloud Guard targets |
| MON-06 | GuardDuty enabled; SIEM ingestion | Sentinel workspace + analytics rules | Security Operations ingestion | Logging Analytics + SIEM |
| MON-08 | `aws ssm describe-instance-patch-states` | Azure Update Manager compliance (`az graph query -q "patchassessmentresources"`) | `gcloud compute os-config patch-jobs list`; VM Manager compliance | OS Management Hub reports |

**More monitoring checks (H19, H28, H29):**

```bash
# MON-02 ✅ pass: TCP with TLS or RELP — not a single @ (UDP)
grep -rEn '^[^#]*@@|protocol="tcp"|StreamDriver|omrelp' /etc/rsyslog.conf /etc/rsyslog.d/ 2>/dev/null; grep -rn 'transport' /etc/syslog-ng 2>/dev/null
systemctl is-active systemd-journal-upload 2>/dev/null
# MON-03 ✅ pass: rules persisted, keyed, reviewed
ls /etc/audit/rules.d; auditctl -l | grep -c -- '-k '; aureport --summary 2>/dev/null | head
# MON-11 ✅ / 🔬 pass: disks survive stop where forensics matter; runbook exists
aws ec2 describe-instances --query 'Reservations[].Instances[].BlockDeviceMappings[].Ebs.DeleteOnTermination'
az vm show -g <rg> -n <vm> --query storageProfile.osDisk.deleteOption
gcloud compute instances describe <i> --format='value(disks[].autoDelete)'
# MON-12 ✅ with a baseline pass: no unexplained additions — diff each against the stored baseline
cat /etc/ld.so.preload 2>/dev/null; ip -d link | grep -i promisc; lsmod; systemctl list-unit-files --state=enabled; systemctl list-timers --all; ls -la /var/spool/cron* /etc/cron.* 2>/dev/null; find / -xdev -name authorized_keys 2>/dev/null
# MON-12 ⚠️ pass: changes match tickets (ctime can't be reset with `touch`; GNU find only)
find /etc /usr /bin /sbin -xdev -newerct '<ISO date>' -printf '%C+ %u %p\n' 2>/dev/null | sort | tail
# MON-13 ✅ pass: own filesystem; audit enabled 2; journal verifies
findmnt /var/log; lsattr /var/log/* 2>/dev/null | grep -- '-a-'; auditctl -s | grep enabled; journalctl --verify 2>&1 | tail -3
# MON-10, MON-14, MON-15 🔬 pass: present and current — IR plan and contacts; external-exposure review notes; advisory subscription and the ticket trail
# H28 — deleted-but-open files and live connections. **On a suspected host, don't run these: preserve and image first**
lsof -nP +L1; ss -tnp state established
```

## governance

| ID | AWS | Azure | Google Cloud | OCI |
|---|---|---|---|---|
| GOV-01 | `aws organizations list-accounts` + `environment` tag per account | `az account list`; `environment` tag distribution per subscription | `gcloud projects list --format="table(projectId,labels.environment)"` | `oci iam compartment list` |
| GOV-03 | name regex over `aws resourcegroupstaggingapi get-resources` | `az resource list --query "[].name"` vs regex | `gcloud asset search-all-resources --format="value(name)"` | `oci search resource structured-search --query-text "query all resources"` |
| GOV-04 | `aws resourcegroupstaggingapi get-resources` (missing keys); tag policies | `az resource list --query "[?tags.owner==null]"`; `az policy assignment list` (require-tag) | `gcloud asset search-all-resources --query="NOT labels:owner"` | tag defaults per compartment |
| GOV-05 | SCP deny-delete on prod OUs | `az lock list --resource-group <rg>` for every prod RG | liens on prod projects | deny policies |
| GOV-07 | CloudTrail change events vs ticket IDs in change descriptions/tags | Activity Log vs ticket references | Admin Activity logs vs tickets | Audit events vs tickets | 

GOV-06, GOV-08, GOV-09 and the exceptions register are **process evidence**: ask for the ticket
export, the readiness checklist and the evidence repository index. Without them they are 🔬.

GOV-12 needs the scope record: the named systems, the permission, the tool and the window for every
active test. Without it, it is 🔬.

## Scanners and active probes — the user runs these, with authorisation

These write logs, reports or databases, load the host, or probe a target. The skill does **not** run
them; it asks the user (or their tooling) to, against named systems with written permission (GOV-12),
and reads the output as evidence. The two secret scanners under DAT-04 are not on this list: with the
flags shown they only read files.

| Probe | What it settles |
|---|---|
| `nmap -sn <range>`, `nmap -sS -sV <host>` | NET-20 discovery; listeners as seen from outside |
| `testssl.sh <host>`, `sslyze <host>` | DAT-02, DAT-11, DAT-13: no SSLv3/TLS 1.0/1.1, no weak suites, HSTS on public web |
| SMTP relay test: `EHLO` / `MAIL FROM` / `RCPT TO:<external>` against port 25 | SVC-MAIL-01 |
| `dig @<ns> <zone> AXFR` and a recursive query to an unrelated domain, **from outside** | SVC-DNS-01, SVC-DNS-02 |
| Greenbone/OpenVAS, Nikto, ZAP baseline, Trivy against a running service | MON-07 |
| `lynis audit system` (writes `/var/log/lynis.log` and a report file), `oscap xccdf eval --profile <cis|stig> <ssg-content>`, CIS-CAT | Broad host baseline |
| `aide --check` (reads every file; heavy I/O) | HST-11, HST-20 |
| `kube-bench`, `trivy fs`/`config`/`k8s`, `prowler <provider>`, `scout <provider>` | HST-15, MON-05, MON-07; cloud account baseline |
| Password audits (hashcat against exported hashes) | IDN-10 — only with explicit approval, never on production without a window |

## Book commands that change state — never use them as checks

Several recipes in the source books **change** the system. They may appear in a remediation plan
(Propose), never in collection (Review):

`cryptsetup luksFormat` · `dd of=/dev/…` · `setenforce` · `passwd -l/-u`, `usermod -L/-U` ·
`chmod -R`, `chown -R`, `setfacl` · `tune2fs -o acl` · `iptables -A … -j DROP` (lockout risk),
`iptables-persistent` · `postconf -e` · `a2enmod` · `systemctl stop/start/enable` · `sysctl -p` /
`sysctl -w` · `wg-quick up` · `certbot --apache` (rewrites config) · `rkhunter --propupd` (rewrites
its baseline) · `tripwire --check --interactive` (saving updates the database) · `make install` ·
`unattended-upgrades` / `apt upgrade` / `dnf upgrade` (apply updates now) · `aide --update`.

