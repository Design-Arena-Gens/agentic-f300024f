import json
import os
from typing import Any, Dict

import httpx
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv("BACKEND_API_URL", "http://localhost:8000/api/v1")

st.set_page_config(page_title="PerplexiPlay", layout="wide")


def api_request(method: str, endpoint: str, token: str | None = None, json_data: Dict[str, Any] | None = None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    url = f"{API_BASE_URL}{endpoint}"
    with httpx.Client(timeout=30.0) as client:
        response = client.request(method, url, json=json_data, headers=headers)
    if response.status_code >= 400:
        raise RuntimeError(response.json().get("detail", response.text))
    if response.status_code == 204:
        return None
    return response.json()


def ensure_session_state() -> None:
    defaults = {
        "access_token": None,
        "refresh_token": None,
        "user": None,
        "agents": [],
        "experiments": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def handle_login() -> None:
    st.subheader("Login")
    with st.form("login_form"):
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        submitted = st.form_submit_button("Login")
        if submitted:
            try:
                tokens = api_request("POST", "/auth/login", json_data={"email": email, "password": password})
                st.session_state.access_token = tokens["access_token"]
                st.session_state.refresh_token = tokens["refresh_token"]
                st.success("Logged in successfully")
            except Exception as exc:
                st.error(f"Login failed: {exc}")


def handle_register() -> None:
    st.subheader("Register")
    with st.form("register_form"):
        username = st.text_input("Username", key="register_username")
        email = st.text_input("Email", key="register_email")
        password = st.text_input("Password", type="password", key="register_password")
        submitted = st.form_submit_button("Create Account")
        if submitted:
            try:
                api_request(
                    "POST",
                    "/auth/register",
                    json_data={"username": username, "email": email, "password": password},
                )
                st.success("Registration successful. Please log in.")
            except Exception as exc:
                st.error(f"Registration failed: {exc}")


def fetch_user_profile():
    try:
        user = api_request("GET", "/auth/me", token=st.session_state.access_token)
        st.session_state.user = user
    except Exception as exc:
        st.error(f"Failed to fetch profile: {exc}")


def refresh_tokens() -> None:
    try:
        tokens = api_request(
            "POST",
            "/auth/refresh",
            json_data={"refresh_token": st.session_state.refresh_token},
        )
        st.session_state.access_token = tokens["access_token"]
        st.session_state.refresh_token = tokens["refresh_token"]
    except Exception as exc:
        st.error(f"Token refresh failed: {exc}")


def load_agents() -> None:
    try:
        agents = api_request("GET", "/agents/", token=st.session_state.access_token)
        st.session_state.agents = agents
    except Exception as exc:
        st.error(f"Failed to load agents: {exc}")


def load_experiments() -> None:
    try:
        experiments = api_request("GET", "/experiments/", token=st.session_state.access_token)
        st.session_state.experiments = experiments
    except Exception as exc:
        st.error(f"Failed to load experiments: {exc}")


def render_agents_section():
    st.header("Agents")
    load_agents()
    with st.expander("Create Agent", expanded=False):
        name = st.text_input("Agent Name", key="agent_name")
        framework = st.selectbox("Framework", options=["openai", "langchain", "crewai"], key="agent_framework")
        config_text = st.text_area(
            "Configuration (JSON)",
            value=json.dumps({"model": "gpt-4o-mini", "system_prompt": "You are an assistant."}, indent=2),
            key="agent_config",
        )
        if st.button("Create Agent", key="create_agent_btn"):
            try:
                config = json.loads(config_text)
                agent = api_request(
                    "POST",
                    "/agents/",
                    token=st.session_state.access_token,
                    json_data={"name": name, "framework": framework, "config": config},
                )
                st.success(f"Agent {agent['name']} created")
                load_agents()
            except Exception as exc:
                st.error(f"Failed to create agent: {exc}")

    if not st.session_state.agents:
        st.info("No agents configured yet.")
        return

    for agent in st.session_state.agents:
        with st.expander(agent["name"], expanded=False):
            st.json(agent)
            col1, col2 = st.columns(2)
            with col1:
                if st.button(f"Delete {agent['id']}", key=f"del_{agent['id']}"):
                    try:
                        api_request("DELETE", f"/agents/{agent['id']}", token=st.session_state.access_token)
                        st.success("Agent deleted")
                        load_agents()
                    except Exception as exc:
                        st.error(f"Failed to delete agent: {exc}")
            with col2:
                new_name = st.text_input("New Name", value=agent["name"], key=f"upd_name_{agent['id']}")
                if st.button(f"Update {agent['id']}", key=f"upd_{agent['id']}"):
                    try:
                        api_request(
                            "PUT",
                            f"/agents/{agent['id']}",
                            token=st.session_state.access_token,
                            json_data={"name": new_name},
                        )
                        st.success("Agent updated")
                        load_agents()
                    except Exception as exc:
                        st.error(f"Failed to update agent: {exc}")


def render_experiments_section():
    st.header("Experiments")
    load_experiments()
    if not st.session_state.agents:
        st.warning("Create an agent before running experiments.")
        return

    with st.expander("Run Experiment", expanded=False):
        agent_map = {f"{agent['name']} (#{agent['id']})": agent["id"] for agent in st.session_state.agents}
        selected_agent_label = st.selectbox("Agent", options=list(agent_map.keys()), key="experiment_agent")
        payload_text = st.text_area(
            "Payload (JSON)", value=json.dumps({"input": "Hello world"}, indent=2), key="experiment_payload"
        )
        experiment_name = st.text_input("Experiment Name", key="experiment_name")
        if st.button("Start Experiment", key="start_experiment"):
            try:
                payload = json.loads(payload_text)
                experiment = api_request(
                    "POST",
                    "/experiments/",
                    token=st.session_state.access_token,
                    json_data={
                        "name": experiment_name or "Untitled Experiment",
                        "agent_id": agent_map[selected_agent_label],
                        "input_payload": payload,
                    },
                )
                st.success(f"Experiment {experiment['id']} started")
                load_experiments()
            except Exception as exc:
                st.error(f"Failed to run experiment: {exc}")

    if not st.session_state.experiments:
        st.info("No experiments run yet.")
        return

    for experiment in st.session_state.experiments:
        with st.expander(f"Experiment #{experiment['id']}: {experiment['name']}"):
            st.write(f"Status: {experiment['status']}")
            st.write("Result:")
            st.json(experiment.get("result"))
            if experiment.get("error"):
                st.error(experiment["error"])


def render_profile_section():
    st.header("Profile")
    if st.session_state.user:
        st.json(st.session_state.user)
    if st.button("Refresh Profile"):
        fetch_user_profile()
    if st.button("Refresh Token"):
        refresh_tokens()
    if st.button("Logout"):
        try:
            api_request(
                "POST",
                "/auth/logout",
                token=st.session_state.access_token,
                json_data={"refresh_token": st.session_state.refresh_token},
            )
        except Exception as exc:
            st.warning(f"Logout error: {exc}")
        finally:
            for key in ["access_token", "refresh_token", "user", "agents", "experiments"]:
                st.session_state[key] = None if key in {"access_token", "refresh_token", "user"} else []


def main():
    ensure_session_state()

    st.title("PerplexiPlay – Agent Playground")
    st.caption("Build, test, and benchmark agentic AI systems with ease.")

    if not st.session_state.access_token:
        col1, col2 = st.columns(2)
        with col1:
            handle_login()
        with col2:
            handle_register()
        return

    if not st.session_state.user:
        fetch_user_profile()

    tabs = st.tabs(["Agents", "Experiments", "Profile"])
    with tabs[0]:
        render_agents_section()
    with tabs[1]:
        render_experiments_section()
    with tabs[2]:
        render_profile_section()


if __name__ == "__main__":
    main()
