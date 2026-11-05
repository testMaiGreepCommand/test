from typing import NoReturn

import streamlit as st
from streamlit.navigation.page import StreamlitPage

from . import account as account_page
from . import authorization as authorization_page
from . import home as home_page

AUTHORIZATION_PAGE = st.Page(
    authorization_page.render,
    url_path="login",
    title="Авторизация",
    icon=":material/login:",
)
HOME_PAGE = st.Page(
    home_page.render,
    url_path="home",
    title="Главная",
    icon=":material/home:",
)
ACCOUNT_PAGE = st.Page(
    account_page.render,
    url_path="me",
    title="Личный кабинет",
    icon=":material/account_circle:",
)
LOGOUT_PAGE = st.Page(
    lambda: logout(),
    url_path="logout",
    title="Выйти",
    icon=":material/logout:",
)


def logout() -> NoReturn:
    st.session_state.clear()
    st.rerun()


def get_pages() -> list[StreamlitPage] | dict[str, list[StreamlitPage]]:
    if "user_id" not in st.session_state:
        return [AUTHORIZATION_PAGE]

    return {"": [HOME_PAGE, ACCOUNT_PAGE, LOGOUT_PAGE]}
