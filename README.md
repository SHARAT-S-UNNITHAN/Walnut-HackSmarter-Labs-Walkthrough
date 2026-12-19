# Walnut - HackSmarter Labs Walkthrough

> Authorized assumed-breach Linux lab walkthrough. Target: `10.0.29.14` (`walnut.local`).

**Platform:** HackSmarter Labs - Walnut (Medium), author TheKeen  
**Date:** 2026-12-19 UTC  
**Author:** [Sharat S Unnithan](https://github.com/SHARAT-S-UNNITHAN)  
**Result:** Root achieved; both flags recovered and verified live.

---

## Answers

| Question | Answer | Source |
| --- | --- | --- |
| What is the user flag? | `c3dcdda3950b1eca68477ce65da82392` | `/home/automation/user.txt` through the SMB `automation` share |
| What is the root flag? | `f42a447b64f431b99d7fe59f65f71bc7` | `/root/root.txt` through an NFS `/root` `no_root_squash` export |

---

## Attack chain

```text
larryburns / IloveMontgommery! (supplied assumed-breach credentials)
  -> valid only for LDAP bind as uid=larryburns,ou=people,dc=walnut,dc=local
  -> LDAP dump leaks automation's old password in the description attribute
  -> SMB `automation` share yields user.txt, .ssh/id_rsa, scripts/runScript.sh
  -> SSH as automation with the private key
  -> runScript.sh feeds .hidden/<md5(username)> to su -> pivot to localjob1-4
  -> localjob3 password recovered from the .bak password file
  -> localjob3 has sudo NOPASSWD for `systemctl restart nfs-kernel-server.service`
  -> /etc/exports has an ACL granting localjob3 rw- (getfacl)
  -> append /root *(rw,sync,no_root_squash,no_subtree_check) and restart NFS
  -> NetExec NFS reads /root/root.txt and uploads a throwaway authorized key
  -> SSH as root (uid=0) confirmed; all changes cleaned up
```

## Key vulnerabilities

1. Plaintext old password stored in the `automation` LDAP `description`.
2. Password reuse: the leaked password still opened the SMB `automation` share.
3. SSH private key exposed in the readable SMB home directory.
4. Password-wrapper script (`runScript.sh`) with readable `.hidden/<md5>` password files.
5. Backup password file (`.bak`) for `localjob3` still valid while the live file was emptied.
6. Narrow sudo rule to restart NFS + ACL write permission on `/etc/exports`.
7. NFS `no_root_squash` export of `/root` leading to full root access.

## Repository contents

| File | Description |
| --- | --- |
| [`Walnut_Walkthrough.txt`](Walnut_Walkthrough.txt) | Full human-style engagement notes, commands, outputs, dead ends, lessons, evidence index |
| [`Guide.md`](Guide.md) | Step-by-step teaching guide for every phase and tool |
| [`answers.txt`](answers.txt) | Clean question -> answer mapping with sources |
| [`evidence/`](evidence/) | Raw scan output, LDAP dump, SMB loot, logs, proof of root, cleanup verification |

## Cleanup performed

- Restored `/root/.ssh/authorized_keys` to its original 0-byte state.
- Removed the `/root` export from `/etc/exports` and restarted `nfs-kernel-server.service`.
- Restored the empty `localjob3` `.hidden` password file.
- Removed generated log files, temporary files and the throwaway root key.
- Verified root SSH is denied again while automation SSH still works.

## Disclaimer

This walkthrough documents an authorized CTF lab environment. Do not test
these techniques against systems without explicit written permission.
