"""Headless smoke test of every page of the Streamlit app."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")

PAGES = ["Overview & method", "1 · Institution profile", "2 · Assessment units", "3 · Results & priority plan",
         "4 · Registers & reports"]


def run_all_pages(at):
    for p in PAGES:
        at.sidebar.radio(key="page").set_value(p).run(timeout=60)
        assert not at.exception, (p, at.exception)


def test_blank_app():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    run_all_pages(at)


def test_demo_portfolio_and_examples():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.sidebar.button[0].click().run()  # Load (demo bank is the default choice)
    assert not at.exception
    run_all_pages(at)
    at.sidebar.selectbox(key="ex_choice").set_value("4.5 ATM, POS and card estate").run()
    at.sidebar.button[0].click().run()
    run_all_pages(at)


def test_add_unit_and_edit():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.sidebar.radio(key="page").set_value("2 · Assessment units").run()
    at.button[0].click().run()  # Add unit
    assert not at.exception
    at.button[0].click().run()  # Add another
    assert not at.exception
    at.button[1].click().run()  # Duplicate
    at.button[2].click().run()  # Delete
    assert not at.exception
    at.sidebar.radio(key="page").set_value("3 · Results & priority plan").run()
    assert not at.exception
    at.sidebar.radio(key="page").set_value("4 · Registers & reports").run()
    assert not at.exception
