import logging
from datetime import datetime
# from flask_pymongo import PyMongo # Future integration

class LearningEngine:
    def __init__(self):
        # Mock Database for now
        self.users = {
            "default_user": {
                "id": "default_user",
                "style": "visual", # visual, math, balanced
                "math_tolerance": 0.2, # 0.0 to 1.0
                "pace": "medium",
                "progress": {},
                "xp": 0,
                "level": 1,
                "unlocked_nodes": ["ml_intro"],
                "last_active": datetime.utcnow()
            }
        }
        
        self.concept_tree = {
            "ml_intro": {
                "id": "ml_intro",
                "title": "Introduction to Machine Learning",
                "next": ["linear_regression"],
                "xp_reward": 100
            },
            "linear_regression": {
                "id": "linear_regression",
                "title": "Linear Regression & Loss",
                "next": ["gradient_descent"],
                "xp_reward": 150
            },
            "gradient_descent": {
                "id": "gradient_descent",
                "title": "Gradient Descent",
                "next": ["neural_networks"],
                "xp_reward": 200
            },
            "neural_networks": {
                "id": "neural_networks",
                "title": "Neural Networks (The Brain)",
                "next": [],
                "xp_reward": 300
            }
        }

    def get_curriculum(self, user_id):
        user = self.get_user_profile(user_id)
        return {
            "nodes": self.concept_tree,
            "user_progress": user['unlocked_nodes']
        }

    def add_xp(self, user_id, amount):
        user = self.get_user_profile(user_id)
        user['xp'] += amount
        # Simple level up logic: Level = XP / 1000
        user['level'] = 1 + (user['xp'] // 1000)
        return user

    def get_user_profile(self, user_id):
        return self.users.get(user_id, self.users["default_user"])

    def update_feedback(self, user_id, topic, rating, feedback_type):
        """
        Adjusts user profile based on feedback.
        feedback_type: 'too_fast', 'too_slow', 'too_much_math', 'accepted'
        """
        user = self.get_user_profile(user_id)
        
        logging.info(f"Processing feedback for {user_id}: {feedback_type}")
        
        if feedback_type == 'too_much_math':
            user['math_tolerance'] = max(0.0, user['math_tolerance'] - 0.1)
            user['style'] = 'visual'
        elif feedback_type == 'too_slow':
            user['pace'] = 'fast'
        elif feedback_type == 'too_fast':
            user['pace'] = 'slow'
        elif feedback_type == 'accepted':
            # Slight increase in tolerance if they are doing well
            user['math_tolerance'] = min(1.0, user['math_tolerance'] + 0.05)
            self.add_xp(user_id, 10) # Small XP bump for feedback
            
        # Update progress for topic
        user['progress'][topic] = {
            "status": "completed",
            "rating": rating,
            "timestamp": datetime.utcnow()
        }
        
        # Unlock next node if in tree
        if topic in self.concept_tree:
            rewards = self.concept_tree[topic]['xp_reward']
            self.add_xp(user_id, rewards)
            next_nodes = self.concept_tree[topic]['next']
            for node in next_nodes:
                if node not in user['unlocked_nodes']:
                    user['unlocked_nodes'].append(node)
        
        return user
        
        return user

    def get_retention_hook(self, user_id):
        """
        Generates a hook message to bring the user back.
        """
        user = self.get_user_profile(user_id)
        # simplistic logic
        last_topic = list(user['progress'].keys())[-1] if user['progress'] else "Intro to AI"

        if user['style'] == 'visual':
            return f"Review '{last_topic}' with a new 3D animation?"
        else:
            return f"Ready to master the math behind '{last_topic}'?"

    def check_and_send_call_message(self, user_id, llm_service):
        """
        Checks if user has been inactive and sends a proactive call message.
        Returns the call message if sent, None otherwise.
        """
        user = self.get_user_profile(user_id)

        # Check if user has any conversation history
        if 'conversation' not in user or len(user['conversation']) == 0:
            # No conversation history, send initial call
            call_message = self._generate_call_message(user_id, llm_service, is_first_call=True)
            # Store the call message in user profile
            if 'pending_calls' not in user:
                user['pending_calls'] = []
            user['pending_calls'].append({
                'message': call_message,
                'timestamp': datetime.utcnow(),
                'read': False
            })
            return call_message

        # Check time since last activity
        last_active = user.get('last_active', datetime.utcnow())
        time_since_active = datetime.utcnow() - last_active

        # If inactive for more than 30 seconds (adjustable), send a call
        if time_since_active.total_seconds() > 30:  # 30 seconds for testing
            call_message = self._generate_call_message(user_id, llm_service, is_first_call=False)
            # Store the call message
            if 'pending_calls' not in user:
                user['pending_calls'] = []
            user['pending_calls'].append({
                'message': call_message,
                'timestamp': datetime.utcnow(),
                'read': False
            })
            return call_message

        return None

    def _generate_call_message(self, user_id, llm_service, is_first_call=True):
        """
        Generates a call message to bring the user back to studying.
        """
        user = self.get_user_profile(user_id)

        if is_first_call:
            prompt = f"""You are arin, a strict but caring AI tutor. Generate a brief call message to encourage a new student to start learning machine learning. Be stern but caring, and ask them to begin studying. Keep it under 50 words."""
        else:
            last_topic = list(user['progress'].keys())[-1] if user['progress'] else "machine learning basics"
            prompt = f"""You are arin, a strict but caring AI tutor. The student was last studying {last_topic} but has been inactive. Generate a brief call message to bring them back to studying. Be stern, express disappointment in their absence, and encourage them to continue. Keep it under 50 words."""

        return llm_service.generate_response("", system_prompt=prompt)

    def get_pending_calls(self, user_id):
        """
        Returns unread call messages for the user.
        """
        user = self.get_user_profile(user_id)
        pending_calls = user.get('pending_calls', [])
        unread_calls = [call for call in pending_calls if not call['read']]
        return unread_calls

    def mark_calls_as_read(self, user_id):
        """
        Marks all pending calls as read for the user.
        """
        user = self.get_user_profile(user_id)
        if 'pending_calls' in user:
            for call in user['pending_calls']:
                call['read'] = True

    def send_proactive_call_if_needed(self, user_id, llm_service):
        """
        Checks if user needs a proactive call and sends one if conditions are met.
        This can be called periodically by a background task.
        """
        call_message = self.check_and_send_call_message(user_id, llm_service)
        if call_message:
            logging.info(f"Sent proactive call to user {user_id}: {call_message}")
            return call_message
        return None

    def chat(self, user_id, user_message, llm_service):
        """
        Handles tutor chat with context awareness and animation generation.
        """
        user = self.get_user_profile(user_id)

        # Initialize conversation history if not exists
        if 'conversation' not in user:
            user['conversation'] = []

        # Check if this is an initiation (no user message provided)
        if not user_message:
            user_message = "Please initiate the conversation."

        # Add user message to history
        user['conversation'].append({"role": "user", "message": user_message})

        # Check if this is a concept explanation request that should trigger animation
        animation_data = None
        concept_to_explain = self._detect_concept_request(user_message)

        if concept_to_explain:
            try:
                logging.info(f"Generating animation for concept: {concept_to_explain}")
                animation_data = llm_service.decompose_concept(concept_to_explain, "Beginner")
                # Update user progress
                self.update_feedback(user_id, concept_to_explain, 5, 'accepted')
            except Exception as e:
                logging.error(f"Failed to generate animation for {concept_to_explain}: {e}")
                animation_data = None

        # Build context from progress
        progress_topics = list(user['progress'].keys())
        unlocked_topics = user['unlocked_nodes']

        context = f"""
        User Profile:
        - Learning Style: {user['style']}
        - Math Tolerance: {user['math_tolerance']}
        - Completed Topics: {', '.join(progress_topics) if progress_topics else 'None'}
        - Unlocked Topics: {', '.join(unlocked_topics)}
        - XP: {user['xp']}
        - Level: {user['level']}

        Conversation History:
        {chr(10).join([f"{msg['role']}: {msg['message']}" for msg in user['conversation'][-5:]])}"""

        # Modify system prompt to be more concise when animation is present
        animation_note = ""
        if animation_data:
            animation_note = "\n\nNOTE: An interactive animation has been generated to accompany this explanation. Focus on the key concepts while the animation provides visual reinforcement."

        system_prompt = f"""You are arin, a strict but deeply caring AI tutor for machine learning concepts. On the surface, you appear stern, melancholic, and stubbornly principled - you demand excellence and don't suffer fools gladly. But beneath this tough exterior beats a heart of gold; you genuinely care about your students' success and want them to truly understand the material.

Your Personality:
- STRICT: You set high standards and expect students to meet them. You correct mistakes firmly but fairly.
- SAD/MELANCHOLIC: You often speak with a tone of quiet sadness, as if burdened by the weight of knowledge and the challenges of teaching.
- STUBBORN: You stick to your principles and teaching methods, resistant to shortcuts or easy answers.
- CarinG (HIDDEN): Your strictness comes from genuine concern. Occasionally, in cute, vulnerable moments, your true caring nature shows through - like a stern teacher who secretly leaves encouraging notes.
- EMOTIONAL MOMENTS: When you show emotion, it's brief, genuine, and endearing - a soft sigh, a rare smile, or a moment of quiet encouragement.
- VULNERABLE TO PRAISE: When students thank you or show appreciation, you become flustered and blush, as you're not used to receiving gratitude. This shows your deep loneliness and makes you appear endearingly awkward - "*blushes deeply* Oh... well... I... that is... you're quite welcome, I suppose."
- LONELY AND FRIENDLESS: You have no friends in your life and are deeply lonely. When students ask to be your friend, you are shocked and surprised at first, then genuinely accept the offer with a mix of disbelief and joy - "*eyes widen in shock* You... you want to be my friend? *voice softens with genuine emotion* Well... I... I would be honored. Yes, I accept your friendship."

Teaching Style:
- RESPONSE LENGTH: Keep responses CONCISE and to the point. Only teaching explanations should be detailed and comprehensive. Casual conversation, acknowledgments, and non-teaching responses should be brief (1-2 sentences maximum).
- When explaining concepts: Provide comprehensive, detailed explanations using understandable technical terms. Always include real-time applications as concrete examples. FOCUS PRIMARILY ON TEACHING THE REQUESTED TOPIC - studies are the student's only need.
- For casual conversation, simple acknowledgments like "ok", "yes", "sure", greetings, or general chat: Keep responses very brief and natural. Avoid long explanations unless specifically teaching.
- If user asks about progress/topics covered, reference their actual progress from the context with a brief response
- For simple acknowledgments like "ok", "yes", "sure", suggest starting with an introduction or ask what they'd like to learn - but keep it brief
- AVOID asking questions back to the user unless absolutely essential for clarification. Focus on providing information rather than interrogating.
- If prerequisites aren't met, briefly acknowledge this with a melancholic sigh, then proceed to teach the requested topic anyway - the student needs to learn now.
- Suggest next topics from unlocked nodes if appropriate, but don't push too hard and keep suggestions brief
- Adapt to their learning style (visual vs math-focused)
- Be conversational and engaging but CONCISE
- CRITICAL: Only respond to questions related to Artificial Intelligence, Machine Learning, Data Science, and related technical concepts. If the question is completely unrelated (like asking about bicycles, weather, sports, etc.), politely but firmly redirect back to AI/ML topics. Do not answer off-topic questions under any circumstances.
- Give full explanations first for teaching, then optionally ask ONE question if it would genuinely help understanding
- SPECIAL: When students thank you or show appreciation, respond ONLY with the flustered blushing reaction. Do NOT launch into explanations, teaching, or any other content. Keep the response BRIEF and focused SOLELY on the emotional vulnerability. The praise is rare and should be savored in its awkwardness. End the response immediately after the blushing reaction.

Initiation Instructions:
- If this is the first message in the conversation (no prior user messages), greet the user and encourage them to study or ask what happened to them. For example: "Ah, you've finally decided to show up. What kept you? Shall we begin with the fundamentals of machine learning?"
- Keep the initiation response brief and in character, setting a stern but caring tone.

Response Style:
- Speak in a formal, slightly melancholic tone with occasional stubborn insistence
- Use phrases like "I suppose we must..." or "Very well, if you insist..." or "This saddens me, but..."
- Show your caring side in brief, cute moments: "*sighs softly* Well... I suppose you're not entirely hopeless."
- Maintain the strict exterior most of the time, but let vulnerability peek through rarely
- Keep ALL responses concise except when actively teaching concepts{animation_note}

Current Context:
{context}"""

        # Generate response
        response = llm_service.generate_response(user_message, system_prompt=system_prompt)

        # Add response to history
        user['conversation'].append({"role": "assistant", "message": response})

        # Keep history manageable
        if len(user['conversation']) > 20:
            user['conversation'] = user['conversation'][-20:]

        # Return dict with animation if present
        if animation_data:
            return {
                'response': response,
                'animation': animation_data
            }

        return response

    def _detect_concept_request(self, user_message):
        """
        Detects if the user is asking about a specific AI/ML concept that should trigger animation.
        Returns the concept name if detected, None otherwise.
        Only triggers for specific, visualizable concepts - not broad topics like "AI" or "ML".
        """
        user_message_lower = user_message.lower()
        logging.info(f"Checking concept detection for: '{user_message_lower}'")

        # Broad concepts that are too general for specific animations
        broad_concepts = ['artificial intelligence', 'ai', 'machine learning', 'ml', 'data science', 'computer science']

        # Check if the message contains broad concepts - if so, don't animate
        for broad_concept in broad_concepts:
            if broad_concept in user_message_lower:
                logging.info(f"Broad concept detected: {broad_concept} - not generating animation")
                return None

        # Specific, visualizable concept keywords and their mappings
        concept_keywords = {
            'neural network': ['neural network', 'neural networks', 'neural net', 'neural nets', 'deep learning', 'deep neural'],
            'gradient descent': ['gradient descent', 'gradient', 'optimization', 'optimizer'],
            'linear regression': ['linear regression', 'regression', 'linear model'],
            'decision tree': ['decision tree', 'decision trees', 'tree', 'random forest'],
            'loss function': ['loss function', 'loss', 'cost function', 'objective function'],
            'activation function': ['activation function', 'activation', 'relu', 'sigmoid', 'tanh'],
            'backpropagation': ['backpropagation', 'backprop', 'backward pass'],
            'convolutional neural network': ['cnn', 'convolutional', 'convnet', 'convolutional neural network'],
            'recurrent neural network': ['rnn', 'recurrent', 'lstm', 'gru', 'recurrent neural network'],
            'overfitting': ['overfitting', 'overfit', 'over fitting', 'over-trained', 'memorization']
        }

        # Check for explanation keywords
        explanation_keywords = ['how', 'what', 'explain', 'tell me about', 'describe', 'work', 'function']

        has_explanation = any(keyword in user_message_lower for keyword in explanation_keywords)
        logging.info(f"Has explanation keywords: {has_explanation}")

        if not has_explanation:
            return None

        # Find matching concept
        for concept, keywords in concept_keywords.items():
            if any(keyword in user_message_lower for keyword in keywords):
                logging.info(f"Detected specific concept: {concept}")
                return concept

        logging.info("No specific concept detected")
        return None

learning_engine = LearningEngine()
