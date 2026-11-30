"""The Prime Minister in four stages: where the screening lives, what type the citizen
holds, whether the real subject is reached, and when it is created.
"""

from typing import get_type_hints

from printed import SRC, by, held_by, tidy_code_of

from dev.kaldiroglu.proxy.pm import pm1, pm2, pm3, pm4

REAL = "the bridge on the coast road is closed"
FAVOR = "my cousin needs a job at the ministry"
# Each holds one of the two words the screen refuses, so each rule is checked on its own.
JOB_ONLY = "please find my son a job"
COUSIN_ONLY = "my cousin wants to meet you"


# ------------------------------------------------------------------ stage 1


def test_stage_one_the_pm_hears_every_call_and_screens_it_herself() -> None:
    """stage 1: both calls reach the Prime Minister, and she screens them herself"""
    pm = pm1.PM()
    citizen = pm1.Citizen("Ayse", pm)

    citizen.tell_problem(REAL)
    citizen.tell_problem(FAVOR)

    assert pm.problems_heard == 2
    assert pm.problems_resolved == 1


# ------------------------------------------------------------------ stage 2


def test_stage_two_the_screening_moved_but_the_client_was_rewritten() -> None:
    """stage 2: one of two calls reaches the Prime Minister, and Proxy and PM share no
    type, so the citizen's attribute is a Proxy"""
    pm = pm2.PM()
    proxy = pm2.Proxy(pm)
    citizen = pm2.Citizen("Bora", proxy)

    citizen.tell_problem(REAL)
    citizen.tell_problem(FAVOR)

    assert proxy.calls_screened == 2
    assert proxy.calls_passed_on == 1
    assert pm.problems_heard == proxy.calls_passed_on

    assert not issubclass(pm2.Proxy, pm2.PM)
    assert pm2.Proxy.__bases__ == (object,)
    assert get_type_hints(pm2.Citizen) == {"name": str, "proxy": pm2.Proxy}


# ------------------------------------------------------------------ stage 3


def test_stage_three_the_client_holds_the_protocol() -> None:
    """stage 3: two calls screened, one passed on, one refused, and the citizen's
    attribute is the PM protocol"""
    secretary = pm3.PMSecretary()
    citizen = pm3.Citizen("Ayse", secretary)

    citizen.tell_problem(REAL)
    citizen.tell_problem(FAVOR)
    citizen.ask_for_job()

    proxy = secretary.get_pm()
    assert isinstance(proxy, pm3.ProxyPM)
    assert (proxy.calls_screened, proxy.calls_passed_on, proxy.calls_refused) == (2, 1, 1)
    assert get_type_hints(pm3.Citizen)["pm"] is pm3.PM


def test_the_proxy_forwards_each_passed_call_once_and_no_refused_one() -> None:
    """the real Prime Minister hears exactly the calls the proxy passes on: not the
    refused one, and not one twice"""
    real = pm3.RealPM()
    proxy = pm3.ProxyPM(real)

    proxy.listen(REAL)
    assert real.problems_heard == 1
    proxy.listen(FAVOR)
    assert real.problems_heard == 1
    proxy.listen(REAL)

    assert real.problems_heard == proxy.calls_passed_on == 2


def test_stage_three_refuses_a_job() -> None:
    """stage 3: a request that asks only for a job is refused"""
    real = pm3.RealPM()
    proxy = pm3.ProxyPM(real)

    by(lambda: proxy.listen(JOB_ONLY))

    assert real.problems_heard == 0
    assert proxy.calls_passed_on == 0


def test_stage_three_refuses_a_cousin() -> None:
    """stage 3: a request that names only a cousin is refused"""
    real = pm3.RealPM()
    proxy = pm3.ProxyPM(real)

    by(lambda: proxy.listen(COUSIN_ONLY))

    assert real.problems_heard == 0
    assert proxy.calls_passed_on == 0


def test_the_proxy_can_replace_the_real_pm_and_the_secretary_hands_out_the_proxy() -> None:
    """the proxy and the real Prime Minister both satisfy PM, and the secretary hands out
    the proxy, never the real one"""
    secretary = pm3.PMSecretary()

    assert isinstance(pm3.ProxyPM(pm3.RealPM()), pm3.PM)
    assert isinstance(pm3.RealPM(), pm3.PM)
    assert type(secretary.get_pm()) is pm3.ProxyPM
    assert get_type_hints(pm3.PMSecretary.get_pm)["return"] is pm3.PM


def test_the_secretary_creates_the_pm_on_the_first_get_pm_and_only_once() -> None:
    """the secretary creates the Prime Minister on the first get_pm, and only once"""
    secretary = pm3.PMSecretary()

    assert not secretary.has_been_asked_for_the_pm
    first = secretary.get_pm()
    assert secretary.has_been_asked_for_the_pm
    assert secretary.get_pm() is first


def test_a_proxy_may_answer_by_itself() -> None:
    """find_job is answered by the proxy and never reaches the Prime Minister"""
    real = pm3.RealPM()
    proxy = pm3.ProxyPM(real)

    printed = by(lambda: proxy.find_job("Bora"))

    assert printed == ["ProxyPM: I will see what can be done, Bora."]
    assert real.problems_heard == 0
    assert proxy.calls_passed_on == 0


def test_stage_three_still_has_three_faults() -> None:
    """stage 3: Citizen takes a PMSecretary, RealPM is public, and the first citizen
    creates the Prime Minister"""
    assert get_type_hints(pm3.Citizen.__init__)["secretary"] is pm3.PMSecretary
    assert not pm3.RealPM.__name__.startswith("_")

    secretary = pm3.PMSecretary()
    pm3.Citizen("Ayse", secretary)
    assert secretary.has_been_asked_for_the_pm


# ------------------------------------------------------------------ stage 4


def test_stage_four_creates_the_pm_on_the_first_forwarded_call() -> None:
    """stage 4: a refused call and find_job do not create the Prime Minister, and the
    first forwarded call does"""
    proxy = pm4.ProxyPM()
    citizen = pm4.Citizen("Bora", proxy)
    assert not proxy.real_pm_created

    citizen.tell_problem(FAVOR)
    citizen.ask_for_job()
    assert not proxy.real_pm_created
    assert not [held for held in held_by(proxy) if isinstance(held, pm4._RealPM)]

    citizen.tell_problem(REAL)
    assert proxy.real_pm_created
    assert (proxy.calls_screened, proxy.calls_passed_on, proxy.calls_refused) == (2, 1, 1)


def test_stage_four_creates_one_pm_and_forwards_each_passed_call_once() -> None:
    """stage 4: two forwarded calls create one Prime Minister, who resolves each of them
    once, and a refused call in between does not reach her"""
    proxy = pm4.ProxyPM()

    printed = by(lambda: (proxy.listen(REAL), proxy.listen(FAVOR), proxy.listen(REAL)))
    created = [held for held in held_by(proxy) if isinstance(held, pm4._RealPM)]

    assert len(created) == 1
    assert printed.count("RealPM: the Prime Minister takes office.") == 1
    assert printed.count(f"RealPM: I will have this resolved — {REAL}") == 2
    assert not [line for line in printed if FAVOR in line]


def test_stage_four_refuses_a_job() -> None:
    """stage 4: a request that asks only for a job is refused, and creates no Prime
    Minister"""
    proxy = pm4.ProxyPM()

    by(lambda: proxy.listen(JOB_ONLY))

    assert proxy.calls_refused == 1
    assert not proxy.real_pm_created


def test_stage_four_refuses_a_cousin() -> None:
    """stage 4: a request that names only a cousin is refused, and creates no Prime
    Minister"""
    proxy = pm4.ProxyPM()

    by(lambda: proxy.listen(COUSIN_ONLY))

    assert proxy.calls_refused == 1
    assert not proxy.real_pm_created


def test_stage_four_the_citizen_knows_only_the_protocol() -> None:
    """stage 4: Citizen takes a name and a PM, and its code names no proxy and no real
    Prime Minister"""
    code = tidy_code_of(pm4.Citizen)

    assert get_type_hints(pm4.Citizen) == {"name": str, "pm": pm4.PM}
    assert get_type_hints(pm4.Citizen.__init__) == {
        "name": str, "pm": pm4.PM, "return": type(None)}
    assert "ProxyPM" not in code
    assert "_RealPM" not in code


def test_stage_four_the_real_pm_is_private_to_its_module() -> None:
    """stage 4: the real subject's name starts with an underscore, and in the course's
    code only ProxyPM creates one"""
    others = [path for path in (SRC / "dev/kaldiroglu/proxy").rglob("*.py")
              if path.name != "pm4.py"]

    assert pm4._RealPM.__name__.startswith("_")
    assert not hasattr(pm4, "RealPM")
    assert tidy_code_of("dev/kaldiroglu/proxy/pm/pm4.py").count("_RealPM()") == 1
    assert "_RealPM()" in tidy_code_of(pm4.ProxyPM)
    assert others
    assert not [path for path in others
                if "_RealPM" in tidy_code_of(str(path.relative_to(SRC)))]


# ------------------------------------------------------------------ the runs


def test_the_stage_one_run() -> None:
    """what the stage 1 run prints"""
    assert by(pm1.everyone_gets_through) == [
        "PM: listening to you.",
        f"PM: I will have this resolved — {REAL}",
        "",
        "PM: listening to you.",
        "PM: that is not something I deal with.",
        "",
        "PM: do not ask me to find a job for you, Bora.",
        "",
        "problems heard by the PM herself : 2",
        "problems actually resolved       : 1",
        "",
        "Both calls reached her. She listened to both, and screened both,",
        "before doing any work of her own.",
        "",
        "Two things are wrong, and neither is the screening rule:",
        "  1. The Prime Minister's class contains a job that is not hers.",
        "  2. Every citizen holds a direct reference to her. There is no",
        "     way to change who answers without changing the citizens.",
    ]


def test_the_stage_two_run() -> None:
    """what the stage 2 run prints"""
    assert by(pm2.a_stand_in_with_no_shared_type) == [
        "Proxy: let me hear it first.",
        "PM: listening to you.",
        f"PM: I will have this resolved — {REAL}",
        "",
        "Proxy: let me hear it first.",
        "Proxy: I am afraid that is not something she deals with.",
        "",
        "calls screened by the proxy : 2",
        "calls passed to the PM      : 1",
        "problems the PM heard       : 1",
        "",
        "Better: the Prime Minister's class no longer screens anything,",
        "and one of the two calls never reached her.",
        "",
        "Still wrong: Citizen holds a Proxy, not a PM. The two classes",
        "share no type, so the stand-in is visible to every client — and",
        "every client had to be edited to accept it.",
        "",
        "A stand-in the client can see is not a proxy.",
    ]


def test_the_stage_three_screening_run_says_the_pm_exists_before_any_call() -> None:
    """what the stage 3 screening run prints: two screened, one passed on, one refused,
    and the Prime Minister created with the first citizen"""
    assert by(pm3.every_call_is_screened) == [
        "ProxyPM: let me hear it first.",
        "RealPM: listening to you.",
        f"RealPM: I will have this resolved — {REAL}",
        "",
        "ProxyPM: let me hear it first.",
        "ProxyPM: I am afraid that is not something she deals with.",
        "",
        "ProxyPM: I will see what can be done, Bora.",
        "",
        "calls screened : 2",
        "passed on      : 1",
        "refused        : 1",
        "",
        "Citizen holds PM, which is now an interface. In stage 1 PM was a",
        "class; the name is the same, the type is not. Citizen does not",
        "know that its calls are screened, and RealPM screens nothing.",
        "",
        "This is a protection proxy: one call was refused, and find_job never",
        "reached her.",
        "",
        "It is not yet a virtual proxy. The Prime Minister was created when",
        "the first citizen was built, before any call.",
    ]


def test_the_stage_three_secretary_run() -> None:
    """what the stage 3 secretary run prints: no Prime Minister, then one"""
    assert by(pm3.the_secretary_creates_the_pm) == [
        "Prime Minister created yet? False",
        "Prime Minister created yet? True",
    ]


def test_the_stage_four_run() -> None:
    """what the stage 4 run prints: the Prime Minister takes office on the first
    forwarded call"""
    assert by(pm4.created_on_the_first_forwarded_call) == [
        "Prime Minister created yet? False",
        "",
        "ProxyPM: let me hear it first.",
        "ProxyPM: I am afraid that is not something she deals with.",
        "ProxyPM: I will see what can be done, Bora.",
        "Prime Minister created yet? False",
        "",
        "ProxyPM: let me hear it first.",
        "RealPM: the Prime Minister takes office.",
        f"RealPM: I will have this resolved — {REAL}",
        "Prime Minister created yet? True",
        "",
        "calls screened : 2",
        "passed on      : 1",
        "refused        : 1",
    ]
