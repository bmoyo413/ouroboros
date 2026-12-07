#!/bin/sh
# Managed by Ansible (pve_post_install). Local edits are overwritten on the next run.
# Hide the Proxmox VE "No valid subscription" popup.
# Adapted from community-scripts ProxmoxVE post-pve-install.sh (same NoMoreNagging patch).

js=/usr/share/javascript/proxmox-widget-toolkit/proxmoxlib.js
# Original check: status is not "active", so the popup shows.
old="res.data.status.toLowerCase() !== 'active'"
# Patched check: status is never "NoMoreNagging", so the popup never shows.
new="res.data.status.toLowerCase() === 'NoMoreNagging'"

# File missing or empty: warn and stop.
[ -s "$js" ] || { echo "pve-remove-nag: $js not found, skipped" >&2; exit 0; }
# Already patched: nothing to do.
grep -qF "$new" "$js" && exit 0
# Original check not found: upstream changed the file, so warn and stop.
if ! grep -qF "$old" "$js"; then
  echo "pve-remove-nag: popup check not found in $js, upstream changed it" >&2
  exit 0
fi

sed -i "s/$old/$new/" "$js"
echo patched
