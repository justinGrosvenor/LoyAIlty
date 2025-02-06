import pytest


@pytest.mark.asyncio
async def test_process_user_input_success(agent):
    """
    Test that process_user_input returns the expected response when llm.generate works.
    """
    user_input = "Hello"
    response = await agent.process_user_input(user_input, agent_id=1, session_id=1)

    assert response == "Dummy response"


@pytest.mark.asyncio
async def test_process_user_input_llm_failure(agent, monkeypatch):
    """
    Test that if llm.generate fails, process_user_input returns a fallback error message.
    """
    # Define a failing generate method.
    def failing_generate(prompt, max_tokens=4096, temperature=0.7):
        raise Exception("LLM failure")
    monkeypatch.setattr(agent.llm, "generate", failing_generate)

    user_input = "Test"
    response = await agent.process_user_input(user_input, agent_id=1, session_id=1)
    expected = "I'm sorry, I encountered an error processing your request."
    assert response == expected


def test_register_plugin(agent, monkeypatch):
    """
    Test that register_plugin calls the plugin loader's load_plugin method.
    """
    plugin_called = False

    def dummy_load_plugin(plugin_name):
        nonlocal plugin_called
        plugin_called = True

    monkeypatch.setattr(agent.plugin_loader, "load_plugin", dummy_load_plugin)
    agent.register_plugin("dummy_plugin")
    assert plugin_called is True


def test_add_event_and_event_queue(agent):
    """
    Test that add_event properly adds events to the agent's event queue.
    """
    # Add an event.
    agent.add_event("Test event")
    # Retrieve the event without blocking.
    event = agent.event_queue.get_nowait()
    assert event == "Test event"


def test_run_async(agent):
    """
    Test that run_async correctly executes an async coroutine.
    """
    async def sample_coro():
        return "Async result"

    result = agent.run_async(sample_coro())
    assert result == "Async result"
