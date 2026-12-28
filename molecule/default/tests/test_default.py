"""Role testing files using testinfra."""

import re


def _domain(host):
    return host.ansible.get_variables()["inventory_hostname"].split(".", 1)[1]


def test_hosts_file_contains_the_new_entry(host):
    dom_re = re.escape(_domain(host))
    command = (
        "cat /etc/hosts | grep -Ec "
        f"'[0-9]{{1,3}}\\.[0-9]{{1,3}}\\.[0-9]{{1,3}}\\.[0-9]{{1,3}}"
        f"\\s+poc\\.{dom_re}'"
    )
    cmd = host.run(command)
    assert int(cmd.stdout) >= 1


def test_additional_hostname1_added(host):
    dom_re = re.escape(_domain(host))
    command = (
        "cat /etc/hosts | "
        f"grep -Ec '^192\\.168\\.122\\.1\\s+idm\\.{dom_re}$'"
    )
    cmd = host.run(command)
    assert '1' in cmd.stdout


def test_additional_hostname2_added(host):
    dom_re = re.escape(_domain(host))
    command = (
        "cat /etc/hosts | "
        f"grep -Ec '^192\\.168\\.122\\.2.+infra\\.{dom_re}'"
    )
    cmd = host.run(command)
    assert '1' in cmd.stdout


def test_hostname_is_updated(host):
    domain = _domain(host)
    command = f"hostname | grep -c 'dns.{domain}'"
    cmd = host.run(command)
    assert '1' in cmd.stdout
