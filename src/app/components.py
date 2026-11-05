from dataclasses import dataclass
from typing import Any, Iterable, Literal, Optional

import streamlit as st

UNIVERSAL_FILTER_OPTION = "Все"


@st.dialog("Вы уверены?")
def display_confirmation_window(key: str) -> None:
    col1, col2 = st.columns(2)
    if col1.button("Да", width="stretch"):
        st.session_state[f"confirmed_{key}"] = True
        st.rerun()
    if col2.button("Нет", type="primary", width="stretch"):
        st.rerun()


def confirm_window_button(
    label: str,
    key: str,
    button_type: Literal["primary", "secondary", "tertiary"] = "secondary",
    width: Literal["content", "stretch"] = "content",
    disabled: bool = False,
) -> bool:
    """Render a button that asks for confirmation before the action.

    A click opens a confirmation dialog, which on "Yes" sets the
    ``confirmed_{key}`` flag in ``st.session_state`` and reruns the script.
    The flag is popped on read, so ``True`` is returned only once per confirmation.

    :param label: Button label.
    :type label: str
    :param key: Unique widget key, also used to build the session state flag name.
    :type key: str
    :param button_type: Button style.
    :type button_type: Literal["primary", "secondary", "tertiary"]
    :param width: Button width.
    :type width: Literal["content", "stretch"]
    :param disabled: Whether the button is disabled.
    :type disabled: bool
    :return: ``True`` if the action was confirmed during this run, ``False`` otherwise.
    :rtype: bool
    """
    if st.button(label, type=button_type, width=width, key=key, disabled=disabled):
        display_confirmation_window(key)

    return st.session_state.pop(f"confirmed_{key}", False)


@dataclass(frozen=True)
class FilterData:
    field: str
    option: Any


class NotEqual:
    """Sentinel that is never equal to anything.

    Used as a default for missing attributes, so that objects without
    the attribute never match a filter option.
    """

    def __eq__(self, other: Any) -> bool:
        return False


def sort_key(value: Any) -> tuple[Any, ...]:
    """Build a sort key that orders mixed values safely.

    The order is: ``None`` first, then values convertible to ``float``
    (numerically, numeric strings included), then everything else as strings.

    :param value: Value to build the key for.
    :type value: Any
    :return: Comparable key.
    :rtype: tuple[Any, ...]
    """
    if value is None:
        return (0, 0, "")

    try:
        return (1, float(value), "")
    except (TypeError, ValueError):
        return (2, 0, str(value))


def page_filter(
    label: str,
    field: str,
    options: Iterable[Any],
    key: Optional[str] = None,
) -> FilterData:
    options = [UNIVERSAL_FILTER_OPTION] + sorted(options, key=sort_key)
    option = st.selectbox(label=label, options=options, key=key)
    filter_data = FilterData(field=field, option=option)
    return filter_data


def apply_filter(filter: FilterData, items: Iterable[Any]) -> list[Any]:
    """Keep the items whose attribute equals the selected filter option.

    The universal option keeps all items. Items without the filtered attribute
    are excluded.

    :param filter: Filter field and selected option.
    :type filter: FilterData
    :param items: Items to filter.
    :type items: Iterable[Any]
    :return: Filtered items.
    :rtype: list[Any]
    """
    if filter.option == UNIVERSAL_FILTER_OPTION:
        return list(items)

    return [i for i in items if getattr(i, filter.field, NotEqual()) == filter.option]
