# Linux common software

* `chatup linux --list` lists the QuickSetup-Ubuntu APT catalog with 27 selected by default. nginx, openssh-server and network-manager are opt-in.
* `chatup linux --profile quicksetup --dry-run` previews all 30 entries. Previews and listings can run offline on any host.
* `chatup linux --app git --app jq --no-update --dry-run` previews just these packages without refreshing package lists.
* In a disposable Ubuntu or Debian test system, `chatup linux --app tree --sudo --yes -I` installs and verifies tree. Repeat to verify reuse. No service, remote script or external repository should be added by this example.
* `chatup all --only linux --dry-run -I` must only offer this action on Ubuntu and Debian.
