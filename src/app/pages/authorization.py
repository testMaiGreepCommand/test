import time
from uuid import UUID

import streamlit as st

from user.application.errors import InvalidCredentialsError, UsernameAlreadyTakenError
from user.application.use_cases import Login, Register
from user.domain.errors import InvalidPasswordFormatError, InvalidUsernameFormatError


def register(username: str, password: str) -> None:
    uc = Register(
        user_repository=st.session_state.app_container.user_repository,
        user_service=st.session_state.app_container.user_service,
        password_service=st.session_state.app_container.password_service,
    )
    uc.execute(username=username, password=password)


def login(username: str, password: str) -> UUID:
    uc = Login(
        user_repository=st.session_state.app_container.user_repository,
        password_service=st.session_state.app_container.password_service,
    )
    user_id = uc.execute(username=username, password=password)
    return user_id


@st.dialog("Регистрация")
def display_registration_popup() -> None:
    username = st.text_input("Имя пользователя")

    col1, col2 = st.columns(2)
    password = col1.text_input("Пароль", type="password")
    repeated_password = col2.text_input("Подтверждение пароля", type="password")

    st.caption(
        "Минимум 5 символов, может содержать только "
        "буквы латинского алфавита, цифры и символы из набора !@#$%^&*()_+-="
    )

    if st.button("Зарегистрироваться", type="primary"):
        if not username or not password or not repeated_password:
            st.error("Не все поля заполнены")
            return

        if password != repeated_password:
            st.error("Введенные пароли не совпадают")
            return

        try:
            register(username, password)
        except InvalidUsernameFormatError:
            st.error(
                "Имя пользователя может содержать только буквы латинского алфавита и цифры"
            )
            return
        except InvalidPasswordFormatError:
            st.error("Введенный пароль не соответствует формату")
            return
        except UsernameAlreadyTakenError:
            st.error("Имя пользователя уже используется")
            return
        except Exception:
            st.error("Произошла непредвиденная ошибка, попробуйте позже")
            return

        st.success("Вы успешно зарегистрировались")
        time.sleep(1)
        st.rerun()


@st.fragment
def display_login_form() -> None:
    with st.form("login_form"):
        username = st.text_input("Логин")
        password = st.text_input("Пароль", type="password")

        col1, col2, _ = st.columns([3, 3, 4])

        if col2.form_submit_button(
            "Зарегистрироваться", type="primary", use_container_width=True
        ):
            display_registration_popup()

        if col1.form_submit_button("Войти", use_container_width=True):
            try:
                st.session_state.user_id = login(username, password)
            except InvalidCredentialsError:
                st.error("Неверный логин или пароль")
                return
            except Exception:
                st.error("Произошла непредвиденная ошибка, попробуйте позже")
                return

            st.toast(body="Авторизация прошла успешно")
            time.sleep(1)
            st.rerun()


def render() -> None:
    st.title("Otiva")
    st.caption("Не найдется ничего")
    display_login_form()
