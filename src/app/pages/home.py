import os
import time
from pathlib import Path
from uuid import UUID

import streamlit as st

from market.application.use_cases import BuyFlat, GetAllFlats
from market.domain.entities import Flat
from user.domain.errors import InsufficientFundsError

from ..components import apply_filter, confirm_window_button, page_filter

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


def get_flats() -> list[Flat]:
    uc = GetAllFlats(market_repository=st.session_state.app_container.market_repository)
    flats = uc.execute()
    return flats


def buy_flat(user_id: UUID, flat_id: int) -> None:
    uc = BuyFlat(
        user_repository=st.session_state.app_container.user_repository,
        market_repository=st.session_state.app_container.market_repository,
    )
    uc.execute(user_id=user_id, flat_id=flat_id)


def set_filters(flats: list[Flat]) -> list[Flat]:
    """Render the flat filters and apply them.

    Renders a room count selectbox, an availability checkbox and a price slider.
    The slider range is built from the flats left after the previous filters.
    Its step is 500 000, and the upper bound is rounded up to the step, so it may
    exceed the actual maximum price.

    :param flats: Flats to filter.
    :type flats: list[Flat]
    :return: Flats matching all selected filters.
    :rtype: list[Flat]
    """
    col1, col2 = st.columns(2)

    with col1:
        room_options = {f.room_amount for f in flats}
        room_filter = page_filter(
            label="Количество комнат",
            field="room_amount",
            options=room_options,
        )
        flats = apply_filter(room_filter, flats)

    if col2.checkbox("Только квартиры в наличии"):
        flats = [f for f in flats if f.is_available]

    flat_prices = {f.price for f in flats}
    min_price = min(flat_prices, default=0)
    max_price = max(flat_prices, default=min_price)

    price_step = 500_000
    steps = -(-(max_price - min_price) // price_step)
    max_price = min_price + steps * price_step + 1

    min_selected, max_selected = st.slider(
        "Цена",
        min_value=min_price,
        max_value=max_price,
        value=(min_price, max_price),
        step=price_step,
        disabled=not flats,
    )
    flats = [f for f in flats if min_selected <= f.price <= max_selected]

    return flats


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

    is_buying_confirmed = confirm_window_button(
        label="Купить" if flat.is_available else "Продано",
        button_type="primary",
        key=f"buy_button{flat.id}",
        width="stretch",
        disabled=not flat.is_available,
    )

    if is_buying_confirmed:
        try:
            buy_flat(user_id=st.session_state.user_id, flat_id=flat.id)
        except InsufficientFundsError:
            st.toast("На балансе недостаточно средств")
            time.sleep(1)
            st.rerun()
        except Exception:
            st.toast("Произошла непредвиденная ошибка, попробуйте позже")
            time.sleep(1)
            st.rerun()

        st.toast("Оплата прошла успешно")
        time.sleep(1)
        st.rerun()


@st.fragment
def display_flat_cards(flats: list[Flat]) -> None:
    flats = set_filters(flats)
    flats.sort(key=lambda f: f.price)

    if not flats:
        st.info("По вашему запросу ничего не найдено")
        return

    st.caption(f"Квартир по вашему запросу: {len(flats)}")

    column_count = 2
    columns = st.columns(column_count)
    for i, flat in enumerate(flats):
        card_container = columns[i % column_count].container(height=400, border=True)
        with card_container:
            display_card(flat)


def render() -> None:
    st.title("Квартиры")

    try:
        flats = get_flats()
    except Exception:
        st.error("Произошла непредвиденная ошибка, попробуйте позже")
        return

    display_flat_cards(flats)
