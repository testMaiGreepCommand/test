import streamlit as st

from app.pages.controller import get_pages
from bootstrap import bootstrap


def main() -> None:
    st.session_state.app_container = bootstrap()

    pages = get_pages()
    navigation = st.navigation(pages)
    navigation.run()


if __name__ == "__main__":
    main()
