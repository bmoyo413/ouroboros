<h1 align="center">ouroboros</h1>

<p align="center">
  <img alt="Proxmox VE 9" src="https://img.shields.io/badge/Proxmox_VE-9-b2ed91?logo=proxmox&style=for-the-badge&labelColor=1d2526&logoColor=b2ed91">
  <img alt="Ansible: host prep" src="https://img.shields.io/badge/Ansible-host_prep-b2ed91?logo=ansible&style=for-the-badge&labelColor=1d2526&logoColor=b2ed91">
  <img alt="Status: under construction" src="https://img.shields.io/badge/status-under_construction-e5c07b?style=for-the-badge&labelColor=1d2526">
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#what-it-does">What it does</a> ·
  <a href="#files">Files</a> ·
  <a href="#whats-next">What's next</a>
</p>

> [!WARNING]
> **Under construction.** The lab is mid-rebuild and this repo fills in as it goes. Only the Proxmox host prep
> and the admin user for node 2 are done so far. The SSH lockdown is written but has not run on a host yet.

The plan is to wipe the lab and rebuild it from this repo every month, so anything I fix by hand and forget to write
down here gets eaten on the next lap. The repo is the only source of truth, because it is the only thing that survives.

## Quick start

```sh
cd ansible
cp inventory/hosts.example.yml inventory/hosts.yml   # fill in the real values
# first run on a fresh node logs in as root, so skip the SSH lockdown
ansible-playbook playbooks/proxmox-hosts.yml --limit node2 --skip-tags ssh_hardening --check --diff   # dry run first
ansible-playbook playbooks/proxmox-hosts.yml --limit node2 --skip-tags ssh_hardening
```

Real hostnames and IPs only go in `hosts.yml`, which is gitignored. Everything in the repo is a placeholder.

Once the admin login works, point `ansible_user` at the admin user and run the playbook again without
`--skip-tags` to lock SSH down.

## What it does

`pve_post_install` takes a fresh Proxmox VE 9 node and sets it up to run without a subscription. Adapted from the
community-scripts "PVE Post Install" script, keeping only what this lab needs.

- **Checks the host first.** Stops unless it is Proxmox VE on Debian trixie.
- **Free package sources.** Swaps the enterprise sources for the no-subscription ones (PVE and Ceph).
- **No subscription popup.** Hides it, and leaves an apt hook that hides it again after every update.
- **Full upgrade.** Runs a dist-upgrade.
- **Reboots only when needed.** Only if the upgrade installed a newer kernel than the one running.

Left out on purpose: the high-availability toggles (the nodes join a cluster), the mobile UI patch, and the test
repository. Every step is a switch in `defaults/main.yml`.

Ran on node 2. The second run changed nothing.

`admin_user` gives each node a non-root admin login, so day-to-day work does not happen as root.

- **Key-only login.** The account has no password, so the SSH key is the only way in.
- **Passwordless sudo.** The sudoers file is checked with `visudo` before it is put in place, so a typo cannot break
  sudo on the host.
- **Dry run works on a fresh node.** A dry run does not really create the user, so the key step is skipped until the
  user exists. Anywhere the user already exists, the dry run still shows whether the key would change.

Ran on node 2: login and `sudo` checked by hand, and the second run changed nothing.

`ssh_hardening` turns off root and password logins over SSH, leaving the admin user's key as the way in.

- **Refuses to run as root.** It stops unless Ansible is logged in as the admin user, so it cannot cut off the
  login it is using.
- **Its own config file.** The settings go in a drop-in under `sshd_config.d`, which survives upgrades that rewrite
  `sshd_config`. `sshd -t` checks the file before it is put in place.
- **Reload, not restart.** Open SSH sessions, including Ansible's, stay up.
- **Cluster exception.** Other cluster nodes can be allowed root by key only, for joins and migrations. Empty by
  default.

The Proxmox web UI login is not touched. Not run on a real host yet.

## Files

| File | Purpose |
|------|---------|
| [`ansible/ansible.cfg`](ansible/ansible.cfg) | Inventory path, roles path, SSH pipelining |
| [`ansible/inventory/hosts.example.yml`](ansible/inventory/hosts.example.yml) | Template for the real inventory (`hosts.yml`, gitignored) |
| [`ansible/playbooks/proxmox-hosts.yml`](ansible/playbooks/proxmox-hosts.yml) | Host prep, admin user, and SSH lockdown for a freshly installed Proxmox VE node |
| [`ansible/roles/pve_post_install/`](ansible/roles/pve_post_install/) | Host prep: tasks, defaults, handler, and the popup patch script |
| [`ansible/roles/admin_user/`](ansible/roles/admin_user/) | Admin login: tasks and defaults |
| [`ansible/roles/ssh_hardening/`](ansible/roles/ssh_hardening/) | SSH lockdown: tasks, defaults, handler, and the sshd drop-in template |
| [`install/`](install/) | Unattended install, in progress: `coldboot.py` asks one node's install questions and checks each answer; `answer.example.toml` is the answer file template |

## What's next

**An unattended install.** A Proxmox answer file that picks the boot disk by its serial number, so node 2 can be
wiped and reinstalled without anyone at the keyboard.

---

<p align="center"><i>The snake that eats its own tail: a homelab that gets torn down and grows back from its own code.</i></p>
