from adk_tut.agent import Agent


def test_agent_echo():
    agent = Agent()
    out = agent.run("hello world")
    assert "hello world" in out


def test_tool_invocation():
    agent = Agent()
    out = agent.run("tool:echo test123")
    assert out == "test123"
