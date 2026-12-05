# Durcissement de la VM de recette : SSH, mises à jour de sécurité, journal d'audit.
# Vérification : puppet parser validate infra/puppet/manifests/durcissement.pp
class finops::durcissement (
  String $utilisateur_admin = 'deploiement',
) {
  package { ['auditd', 'unattended-upgrades', 'fail2ban']:
    ensure => installed,
  }

  service { 'auditd':
    ensure  => running,
    enable  => true,
    require => Package['auditd'],
  }

  service { 'fail2ban':
    ensure  => running,
    enable  => true,
    require => Package['fail2ban'],
  }

  file { '/etc/ssh/sshd_config.d/10-durcissement.conf':
    ensure  => file,
    owner   => 'root',
    group   => 'root',
    mode    => '0600',
    content => @("SSHD"),
      PermitRootLogin no
      PasswordAuthentication no
      KbdInteractiveAuthentication no
      X11Forwarding no
      MaxAuthTries 3
      AllowUsers ${utilisateur_admin}
      | SSHD
    notify  => Service['ssh'],
  }

  service { 'ssh':
    ensure => running,
    enable => true,
  }

  file { '/etc/apt/apt.conf.d/20auto-upgrades':
    ensure  => file,
    mode    => '0644',
    content => "APT::Periodic::Update-Package-Lists \"1\";\nAPT::Periodic::Unattended-Upgrade \"1\";\n",
    require => Package['unattended-upgrades'],
  }

  file { '/etc/audit/rules.d/docker.rules':
    ensure  => file,
    mode    => '0640',
    content => "-w /usr/bin/docker -p rwxa -k docker\n-w /etc/docker -p wa -k docker\n",
    require => Package['auditd'],
    notify  => Service['auditd'],
  }
}

include finops::durcissement
