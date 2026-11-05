import os
import time
from pathlib import Path
from uuid import UUID

import streamlit as st

from market.application.use_cases import GetUserFlats, SellFlat
from market.domain.entities import Flat
from user.application.use_cases import GetUser
from user.domain.entities import User

from ..components import confirm_window_button

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


def get_user(user_id: UUID) -> User:
    uc = GetUser(user_repository=st.session_state.app_container.user_repository)
    user = uc.execute(user_id=user_id)
    return user


def get_user_property(user_id: UUID) -> list[Flat]:
    uc = GetUserFlats(
        market_repository=st.session_state.app_container.market_repository
    )
    user_property = uc.execute(user_id=user_id)
    return user_property


def sell_flat(user_id: UUID, flat_id: int) -> None:
    uc = SellFlat(
        user_repository=st.session_state.app_container.user_repository,
        market_repository=st.session_state.app_container.market_repository,
    )
    uc.execute(user_id=user_id, flat_id=flat_id)


def format_rub(amount: int) -> str:
    return f"{amount:,}".replace(",", "\u00a0") + "\u00a0₽"


@st.fragment
def display_profile(user: User) -> None:
    with st.container(border=True):
        col_avatar, col_info = st.columns([1, 3], vertical_alignment="center")

        with col_avatar:
            st.image(ASSETS_DIR / "user.jpg", width=140)

        with col_info:
            st.subheader(user.username.value)
            st.metric(label="Баланс", value=format_rub(user.balance))


@st.fragment
def display_card(flat: Flat) -> None:
    title_full = f"{flat.address}, кв. {flat.number}"
    title = title_full if len(title_full) <= 19 else f"{title_full[:19]}..."
    st.markdown(f"#### {title}", help=title_full)

    flat_image_path = ASSETS_DIR / "flat_images" / f"{flat.id}.jpg"
    placeholder_path = ASSETS_DIR / "image_placeholder.jpg"
    is_path_exists = os.path.exists(flat_image_path)
    image_path = flat_image_path if is_path_exists else placeholder_path
    st.image(image_path, width="stretch")

    st.write(f"Количество комнат: {flat.room_amount}")
    st.markdown(f"#### {flat.price:,} ₽".replace(",", " "))

    is_selling_confirmed = confirm_window_button(
        label="Продать",
        button_type="primary",
        width="stretch",
        key=f"sell_button{flat.id}",
    )

    if is_selling_confirmed:
        try:
            sell_flat(st.session_state.user_id, flat.id)
        except Exception:
            st.toast("Произошла непредвиденная ошибка, попробуйте позже")
            time.sleep(1)
            st.rerun()

        st.toast("Квартира успешно продана")
        time.sleep(1)
        st.rerun()


@st.fragment
def display_property(user_property: list[Flat]) -> None:
    st.header("Ваша собственность")

    if not user_property:
        st.info("Пока вы ничего не приобрели. Самое время купить квартиру!")
        return

    column_count = 2
    columns = st.columns(column_count)
    for i, flat in enumerate(user_property):
        card_container = columns[i % column_count].container(height=400, border=True)
        with card_container:
            display_card(flat)


def render() -> None:
    try:
        user = get_user(st.session_state.user_id)
        user_property = get_user_property(st.session_state.user_id)
    except Exception:
        st.error("Произошла непредвиденная ошибка, попробуйте позже")
        return

    display_profile(user)
    display_property(user_property)
