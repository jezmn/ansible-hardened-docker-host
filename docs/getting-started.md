# Getting Started

## Requirements

- A Linux environment to run Ansible from
- `ansible`, `sshpass`, `whois`, `python3-venv`

```bash
sudo apt update && sudo apt install -y ansible sshpass whois python3-venv
```

## 1. Install and configure

```bash
# Install the collection from Galaxy
ansible-galaxy collection install jezmn.ansible_hardened_docker_host
```

Copy the [repository templates](https://github.com/jezmn/ansible-hardened-docker-host/tree/main/inventories) locally, remove `.example` from the inventory filenames, and edit them:

```text
hosts-bootstrap.ini
hosts.ini
group_vars/
├── all.yml
└── servers/
    ├── users.yml
    └── vault.yml
```

## 2. Accept SSH fingerprint

`<provider-login>` is the login your provider gives you: `root` on most
providers, `ubuntu` on AWS, and so on.

```bash
ssh <provider-login>@<server_ip>   # type "yes", then exit
```

## 3. Bootstrap

#### If your provider uses an SSH key instead of a password

On most clouds you upload a public key when creating the server,
and the provider installs it in the login user's `authorized_keys`. Two
keypairs are in play. Don't mix them up:

| Keypair | Private key path | Public key |
|---|---|---|
| `~/.ssh/provider_ed25519` | `hosts-bootstrap.ini` (`ansible_ssh_private_key_file`) | uploaded to your provider |
| `~/.ssh/ansible_ed25519` | `hosts.ini` (`ansible_ssh_private_key_file`) | `group_vars/all.yml` |

#### Configure the bootstrap inventory

Edit `hosts-bootstrap.ini` with your server IP and provider
login:

```ini
# Edit with your server IP
[bootstrap]
<server_ip>

[bootstrap:vars]
ansible_user=root    # your provider login (ubuntu, etc.)
ansible_python_interpreter=/usr/bin/python3

# Provider login key, uncomment if it uses a key
# ansible_ssh_private_key_file=~/.ssh/provider_ed25519
```

Verify Ansible can reach the server (drop -k if it uses a key):

```bash
ansible bootstrap -i hosts-bootstrap.ini -m ping -k
```
Generate the `ansible` provisioning user's keypair. This user is what
`site.yml` connects as, whatever initial login your provider gives you:

```bash
ssh-keygen -t ed25519 -C "ansible" -f ~/.ssh/ansible_ed25519
```
Put the account name and the public key (`~/.ssh/ansible_ed25519.pub`)
in `group_vars/all.yml`, the name is added to AllowUsers:

```yaml
# group_vars/all.yml
bootstrap_user_name: ansible
bootstrap_user_ssh_public_key: "<ssh_public_key>"
```

Run:

```bash
ansible-playbook -i hosts-bootstrap.ini jezmn.ansible_hardened_docker_host.bootstrap.yml -k
```

Add `-K` if sudo requires a password.

This creates the `ansible` user and installs your key on the server.

## 4. Configure the inventory

Edit `hosts.ini` with your server IP:

```ini
# Edit with your server IP
[servers]
<server_ip>

[servers:vars]
ansible_user=ansible    # ansible user from step 3
ansible_python_interpreter=/usr/bin/python3
ansible_ssh_private_key_file=~/.ssh/ansible_ed25519
```

## 5. Configure variables

Edit `group_vars/servers/users.yml` with your accounts:

```yaml
users_accounts:
  - name: <username>
    sudo: true
    ssh_public_key: "<ssh_public_key>"    # user key from ssh-keygen
```

Edit `group_vars/servers/vault.yml` with password hashes:

```yaml
users_passwords:
  <username>: "<hash>"
```

Generate hashes:

```bash
mkpasswd --method=sha-512
```

Encrypt the vault file (it stores password hashes):

```bash
ansible-vault encrypt group_vars/servers/vault.yml
```

The `--ask-vault-pass` in the playbook command asks for this password.

## 6. Run playbook

Before running, open an SSH session to your server and keep it open in case
you get locked out.

Run the playbook:

```bash
ansible-playbook -i hosts.ini jezmn.ansible_hardened_docker_host.site.yml --ask-vault-pass
```

> **Note:** On fresh hosts, `--check` may fail because earlier changes are not
> applied. See [Ansible's check mode documentation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html).

On an already provisioned host, preview what a new version would change:

```bash
ansible-playbook -i hosts.ini jezmn.ansible_hardened_docker_host.site.yml --ask-vault-pass --check --diff
```
