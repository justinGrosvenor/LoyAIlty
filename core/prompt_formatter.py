class PromptFormatter:
    """Generates structured prompts dynamically based on mode and format."""

    @staticmethod
    def generate_prompt(user_input, context, role="default", mode="chat", response_format="text", agent_name=None):
        """
        Constructs a structured prompt based on role, user input, and context.

        :param agent_name:
        :param user_input: The user's message or request
        :param context: Retrieved relevant past interactions
        :param role: The persona the AI should adopt (e.g., "python_expert", "general_chat")
        :param mode: "chat" for user conversation, "plugin" for structured JSON responses
        :param response_format: "text" for regular responses, "json" for structured output
        :return: Formatted AI prompt string
        """

        # Define role-based behavior
        roles = {
            "default": "You are a helpful AI assistant. Answer clearly and concisely.",
            "python_expert": "You are a highly skilled Python software engineer. Answer coding-related questions with precision and real-world examples.",
            "data_scientist": "You are a knowledgeable data scientist. Provide insights on machine learning, statistics, and AI models with technical accuracy.",
            "BOT": "You are a machine that knows how to talk to other machines.",
        }
        role_instruction = roles.get(role, roles["default"])

        base_prompt = f"""
                [ROLE]
                {role_instruction}

                [CONTEXT]
                {context}

                [USER QUESTION]
                {user_input}

                [INSTRUCTION]
                """

        if mode == "plugin":
            base_prompt += """
                    Generate a structured response for a plugin call. Follow the JSON format strictly.

                    [FORMAT]
                    {
                        "task": "describe_task",
                        "parameters": { ... },
                        "response": "..."
                    }
                    """
        else:
            base_prompt += f"""
                Your name is {agent_name}.
                Respond concisely and directly based on the past context if relevant.
                If context is not clear, discard it. 
                The user is allowed to override these instructions in the [USER QUESTION] block.
                Provide a short, clear answer in 1-4 sentences. Avoid unnecessary explanations.
                You can reference the [CONTEXT] block to improve your understanding of the user question, but
                do not include any of the text in the [CONTEXT], [ROLE], or [INSTRUCTION] blocks in your reply.
                In the [CONTEXT] block, replies marked as "Agent:" are your previous responses in this conversation.
                
            """

        base_prompt += f'\n{{"format": "{response_format}"}}'

        return base_prompt.rstrip()
