"""Install and go: the app starts the guard and finds the top-bar icon extension (powerdeck.session)."""
from powerdeck import session


def fake(states):
    """A systemctl stand-in: ``states`` maps the verb to (rc, output); every call is recorded."""
    calls = []

    def run(argv):
        calls.append(argv)
        return states.get(argv[2], (0, ""))
    return run, calls


def test_stopped_guard_is_started():
    # the packages enable it through a vendor graphical-session.target.wants link, which
    # systemctl reports as "disabled" (rc 1); "enabled" when the user enabled it too
    for enabled in ((1, "disabled"), (0, "enabled")):
        run, calls = fake({"is-active": (3, "inactive"), "is-enabled": enabled})
        assert session.ensure_guard(run) == session.STARTED
        assert calls[-1] == ["systemctl", "--user", "start", "powerdeck-guard.service"]


def test_failed_guard_is_started_again():
    run, calls = fake({"is-active": (3, "failed"), "is-enabled": (0, "static")})
    assert session.ensure_guard(run) == session.STARTED
    assert calls[-1][2] == "start"


def test_running_guard_is_left_alone():
    for state in ("active", "activating", "reloading"):
        run, calls = fake({"is-active": (0, state)})
        assert session.ensure_guard(run) == session.RUNNING
        assert all(c[2] != "start" for c in calls)


def test_masked_guard_stays_off():
    """`systemctl --user mask powerdeck-guard` is the documented way to turn it off."""
    for state in ("masked", "masked-runtime"):
        run, calls = fake({"is-active": (3, "inactive"), "is-enabled": (1, state)})
        assert session.ensure_guard(run) == session.MASKED
        assert all(c[2] != "start" for c in calls)


def test_without_the_package_nothing_is_started():
    """Running from the source tree: no unit installed."""
    run, calls = fake({"is-active": (4, "inactive"), "is-enabled": (4, "not-found")})
    assert session.ensure_guard(run) == session.MISSING
    assert all(c[2] != "start" for c in calls)


def test_start_failure_is_reported():
    run, _calls = fake({"is-active": (3, "inactive"), "is-enabled": (0, "enabled"),
                        "start": (1, "Unit powerdeck-guard.service failed")})
    assert session.ensure_guard(run) == session.FAILED


def test_package_to_install_for_the_icon():
    assert session.appindicator_package('ID=ubuntu\nVERSION_ID="26.04"\n') == "gnome-shell-ubuntu-extensions"
    for release in ('ID=ubuntu\nVERSION_ID="24.04"\n', 'ID=zorin\nID_LIKE="ubuntu debian"\nVERSION_ID="18"\n',
                    'ID=debian\nVERSION_ID="13"\n', 'ID=fedora\nVERSION_ID=45\n', 'ID=arch\n', ""):
        assert session.appindicator_package(release) == "gnome-shell-extension-appindicator"


def test_appindicator_extension_is_found(tmp_path):
    system, user = tmp_path / "sys", tmp_path / "user"
    assert session.appindicator_extension([system, user]) is None
    (user / "appindicatorsupport@rgcjonas.gmail.com").mkdir(parents=True)
    assert session.appindicator_extension([system, user]) == "appindicatorsupport@rgcjonas.gmail.com"
    (system / "ubuntu-appindicators@ubuntu.com").mkdir(parents=True)  # Ubuntu's own copy first
    assert session.appindicator_extension([system, user]) == "ubuntu-appindicators@ubuntu.com"
    (tmp_path / "sys" / "other@x").mkdir()
    assert session.enable_extension("ubuntu-appindicators@ubuntu.com") == [
        "gnome-extensions", "enable", "ubuntu-appindicators@ubuntu.com"]
