import re


def test_user_exists(host):
    assert host.user("alice").exists


def test_ssh_key_installed(host):
    key = host.file("/home/alice/.ssh/authorized_keys")
    assert key.exists


def test_sshd_password_auth_disabled(host):
    effective = host.check_output(
        "sshd -T -C user=root,host=localhost,addr=127.0.0.1"
    )
    assert "passwordauthentication no" in effective


def test_sshd_forwarding_disabled(host):
    effective = host.check_output(
        "sshd -T -C user=root,host=localhost,addr=127.0.0.1"
    )
    assert "allowtcpforwarding no" in effective
    assert "allowagentforwarding no" in effective
    assert "x11forwarding no" in effective


def test_docker_installed(host):
    assert host.package("docker-ce").is_installed


def test_docker_cleanup_cron(host):
    cron = host.check_output("crontab -l")
    assert "docker cleanup" in cron
    assert "168h" in cron
    assert "--keep-storage=5GB" in cron

def test_fail2ban_jail_configured(host):
    jail = host.file("/etc/fail2ban/jail.local")
    assert jail.exists
    assert "[sshd]" in jail.content_string


def test_sshd_restored_after_rollback(host):
    config = host.file("/etc/ssh/sshd_config")
    assert not re.search(r"^PasswordAuthentication yes", config.content_string, re.MULTILINE)


def test_journald_max_use(host):
    f = host.file("/etc/systemd/journald.conf")
    assert "SystemMaxUse=" in f.content_string


def test_docker_daemon_config(host):
    f = host.file("/etc/docker/daemon.json")
    assert f.exists
    assert "log-opts" in f.content_string
    assert "max-size" in f.content_string
    assert "max-file" in f.content_string

def test_sudo_granted(host):
    assert "sudo" in host.user("alice").groups

def test_sudo_revoked_for_non_sudo_user(host):
    assert "sudo" not in host.user("bob").groups
