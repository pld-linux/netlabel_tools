Summary:	Tools to manage the Linux NetLabel subsystem
Summary(pl.UTF-8):	Narzędzia do zarządzania linuksowym podsystemem NetLabel
Name:		netlabel_tools
Version:	0.30.0
Release:	1
License:	GPL v2
Group:		Daemons
Source0:	https://github.com/netlabel/netlabel_tools/releases/download/v%{version}/%{name}-%{version}.tar.gz
# Source0-md5:	fc6b07bf01bc3f68f5f05071072e521e
Source1:	%{name}.init
Source2:	%{name}.rules
URL:		https://github.com/netlabel/netlabel_tools
BuildRequires:	libnl-devel >= 3.0
BuildRequires:	rpmbuild(macros) >= 1.644
Requires(post,preun,postun):	systemd-units >= 38
Requires:	systemd-units >= 38
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%description
NetLabel is a kernel subsystem which implements explicit packet
labeling protocols such as CIPSO and RIPSO for Linux. Packet labeling
is used in secure networks to mark packets with the security
attributes of the data they contain. This package provides the
necessary user space tools to query and configure the kernel
subsystem.

%description -l pl.UTF-8
NetLabel to podsystem jądra implementujący pod Linuksem protokoły ze
znakowaniem pakietów wprost, takie jak CIPSO czy RIPSO. Znakowanie
pakietów jest używane w bezpiecznych sieciach do oznaczania pakietów
atrybutami bezpieczeństwa określającymi dane, które zawierają. Ten
pakiet udostępnia narzędzie przestrzeni użytkownika potrzebne do
odpytywania i konfigurowania podsystemu jądra.

%prep
%setup -q

%build
%configure \
	--sbindir=/sbin \
	ac_cv_prog_have_doxygen=no \
	--with-systemdsystemunitdir=%{systemdunitdir}
%{__make}

%install
rm -rf $RPM_BUILD_ROOT

%{__make} install \
	DESTDIR=$RPM_BUILD_ROOT

# unit hardcodes /usr/sbin, helper is installed in /sbin
%{__sed} -i -e 's,/usr/sbin/netlabel-config,/sbin/netlabel-config,' $RPM_BUILD_ROOT%{systemdunitdir}/netlabel.service

install -D %{SOURCE1} $RPM_BUILD_ROOT/etc/rc.d/init.d/netlabel
install %{SOURCE2} $RPM_BUILD_ROOT%{_sysconfdir}/netlabel.rules

%clean
rm -rf $RPM_BUILD_ROOT

%post
/sbin/chkconfig --add netlabel
%systemd_post netlabel.service

%preun
if [ "$1" = "0" ]; then
	/sbin/chkconfig --del netlabel
fi
%systemd_preun netlabel.service

%postun
%systemd_reload

%files
%defattr(644,root,root,755)
%doc CHANGELOG README
%attr(755,root,root) /sbin/netlabel-config
%attr(755,root,root) /sbin/netlabelctl
%attr(754,root,root) /etc/rc.d/init.d/netlabel
%config(noreplace) %verify(not md5 mtime size) %attr(640,root,root) %{_sysconfdir}/netlabel.rules
%{systemdunitdir}/netlabel.service
%{_mandir}/man8/netlabel-config.8*
%{_mandir}/man8/netlabelctl.8*
