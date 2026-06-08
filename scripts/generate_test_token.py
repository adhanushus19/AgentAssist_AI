from support_copilot.core.security import create_access_token


if __name__ == "__main__":
    print(create_access_token(subject="demo-agent", roles=["support_agent", "support_lead"]))
