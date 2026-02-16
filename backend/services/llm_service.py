import requests
import json
import logging
from config import Config
from services.learning_engine import learning_engine

class LLMService:
    def __init__(self):
        self.base_url = Config.OLLAMA_BASE_URL
        self.model = "llama3.1:8b" # Using installed model (smaller than mistral)

    def generate_response(self, prompt, system_prompt=None):
        """
        Generic wrapper for Ollama generation.
        """
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }
        if system_prompt:
            payload["system"] = system_prompt

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json().get('response', '')
        except Exception as e:
            logging.error(f"Ollama API Error: {e}")
            return f"Error: Could not connect to Ollama (Is it running?). Details: {str(e)}"

    def is_aiml_related(self, question):
        """
        Check if the question is related to AI/ML concepts.
        Returns True if related, False otherwise.
        """
        system_prompt = """
        You are a classifier for AI/ML topics. Determine if the given question is related to Artificial Intelligence or Machine Learning concepts, techniques, algorithms, applications, or theory.

        Respond with ONLY 'YES' if it is related, or 'NO' if it is not. Do not provide any explanation.
        """
        response = self.generate_response(question, system_prompt)
        return response.strip().upper() == 'YES'

    def get_topics_seen(self, user_id="default_user"):
        """
        Get the list of topics the user has seen/progressed through.
        """
        user_profile = learning_engine.get_user_profile(user_id)
        progress = user_profile.get('progress', {})
        topics = list(progress.keys())
        return topics

    def decompose_concept(self, topic, user_level="Beginner"):
        """
        The Core Concept Decomposer.
        Generates multi-step SVG animations that progress through the explanation.
        """
        # Get the LLM to break down the concept into sequential steps
        steps_prompt = f"""Break down the concept '{topic}' into 4-6 sequential steps that build understanding progressively.

For a {user_level} learner, create a step-by-step explanation where each step introduces one key idea.

Return a JSON object with:
{{
    "steps": [
        {{
            "step_number": 1,
            "title": "Step title",
            "explanation": "What happens in this step",
            "visual_focus": "What should be highlighted visually",
            "key_insight": "The main takeaway from this step"
        }}
    ],
    "animation_type": "one of: neural_network, gradient_descent, decision_tree, data_flow, algorithm_steps, concept_diagram",
    "overall_description": "Brief description of the entire animation sequence"
}}

Focus on building intuition step by step."""

        steps_response = self.generate_response(steps_prompt + " Respond ONLY in JSON.", "")
        try:
            steps_data = json.loads(steps_response.replace('```json', '').replace('```', '').strip())
        except:
            # Fallback steps for common concepts
            steps_data = self._get_fallback_steps(topic)

        # Generate multi-step SVG animation
        animation_steps = self._generate_multi_step_svg(topic, steps_data)

        # Get overall explanation
        explanation_prompt = f"Explain the concept '{topic}' in 2-3 sentences for a {user_level} learner. Focus on intuition and practical applications."
        intuition = self.generate_response(explanation_prompt)

        # Get math explanation
        math_prompt = f"Provide a concise mathematical definition of '{topic}' using LaTeX notation."
        math_explanation = self.generate_response(math_prompt)

        return {
            "concept": topic.title(),
            "intuition": intuition,
            "visual_metaphor": steps_data.get("overall_description", f"Step-by-step visualization of {topic}"),
            "animation_steps": animation_steps,
            "total_steps": len(animation_steps),
            "math_explanation": math_explanation,
            "narration": f"Let me walk you through {topic} step by step with this interactive visualization."
        }

    def _generate_multi_step_svg(self, topic, steps_data):
        """
        Generate multi-step SVG animations that progress through the explanation.
        """
        steps = steps_data.get("steps", [])
        animation_type = steps_data.get("animation_type", "concept_diagram")

        animation_steps = []

        for i, step in enumerate(steps):
            step_svg = self._generate_step_svg(topic, step, i + 1, len(steps), animation_type)
            animation_steps.append({
                "step_number": step["step_number"],
                "title": step["title"],
                "explanation": step["explanation"],
                "visual_focus": step["visual_focus"],
                "key_insight": step["key_insight"],
                "svg_animation": step_svg
            })

        return animation_steps

    def _generate_step_svg(self, topic, step, step_number, total_steps, animation_type):
        """
        Generate SVG for a specific step in the animation sequence.
        """
        if animation_type == "neural_network":
            return self._generate_neural_network_step_svg(topic, step, step_number, total_steps)
        elif animation_type == "gradient_descent":
            return self._generate_gradient_descent_step_svg(topic, step, step_number, total_steps)
        elif animation_type == "decision_tree":
            return self._generate_decision_tree_step_svg(topic, step, step_number, total_steps)
        else:
            return self._generate_concept_diagram_step_svg(topic, step, step_number, total_steps)

    def _generate_neural_network_step_svg(self, topic, step, step_number, total_steps):
        """Generate neural network step-by-step visualization."""
        opacity_step = step_number / total_steps

        if step_number == 1:
            # Step 1: Show input layer
            return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes fadeIn {{ 0% {{ opacity: 0; }} 100% {{ opacity: 1; }} }}
      .neuron {{ fill: #3b82f6; stroke: #1e40af; stroke-width: 2; }}
      .connection {{ stroke: #6b7280; stroke-width: 2; opacity: 0.3; }}
      .layer-label {{ font-family: Arial; font-size: 14px; font-weight: bold; fill: #374151; text-anchor: middle; }}
      .step-text {{ font-family: Arial; font-size: 16px; fill: #1e40af; text-anchor: middle; font-weight: bold; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Step Indicator -->
  <text x="200" y="30" class="step-text">Step {step_number}: Input Layer</text>

  <!-- Input Layer -->
  <text x="80" y="70" class="layer-label">Input</text>
  <circle cx="80" cy="100" r="12" class="neuron" style="animation: fadeIn 1s ease-in;"/>
  <circle cx="80" cy="140" r="12" class="neuron" style="animation: fadeIn 1.2s ease-in;"/>
  <circle cx="80" cy="180" r="12" class="neuron" style="animation: fadeIn 1.4s ease-in;"/>

  <!-- Hidden Layer (faded) -->
  <text x="200" y="70" class="layer-label" opacity="0.3">Hidden</text>
  <circle cx="200" cy="120" r="12" fill="#e5e7eb" stroke="#9ca3af" opacity="0.3"/>
  <circle cx="200" cy="160" r="12" fill="#e5e7eb" stroke="#9ca3af" opacity="0.3"/>

  <!-- Output Layer (faded) -->
  <text x="320" y="70" class="layer-label" opacity="0.3">Output</text>
  <circle cx="320" cy="140" r="12" fill="#e5e7eb" stroke="#9ca3af" opacity="0.3"/>

  <!-- Explanatory Text -->
  <text x="200" y="250" class="info-text">
    <tspan x="200" dy="0">The input layer receives data from the outside world.</tspan>
    <tspan x="200" dy="20">Each neuron represents a feature or input value.</tspan>
  </text>
</svg>'''

        elif step_number == 2:
            # Step 2: Show connections
            return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes drawLine {{ 0% {{ stroke-dashoffset: 100; }} 100% {{ stroke-dashoffset: 0; }} }}
      .neuron {{ fill: #3b82f6; stroke: #1e40af; stroke-width: 2; }}
      .connection {{ stroke: #6b7280; stroke-width: 2; stroke-dasharray: 5,5; animation: drawLine 2s ease-in; }}
      .layer-label {{ font-family: Arial; font-size: 14px; font-weight: bold; fill: #374151; text-anchor: middle; }}
      .step-text {{ font-family: Arial; font-size: 16px; fill: #1e40af; text-anchor: middle; font-weight: bold; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Step Indicator -->
  <text x="200" y="30" class="step-text">Step {step_number}: Connections</text>

  <!-- Input Layer -->
  <text x="80" y="70" class="layer-label">Input</text>
  <circle cx="80" cy="100" r="12" class="neuron"/>
  <circle cx="80" cy="140" r="12" class="neuron"/>
  <circle cx="80" cy="180" r="12" class="neuron"/>

  <!-- Hidden Layer -->
  <text x="200" y="70" class="layer-label">Hidden</text>
  <circle cx="200" cy="120" r="12" class="neuron"/>
  <circle cx="200" cy="160" r="12" class="neuron"/>

  <!-- Output Layer -->
  <text x="320" y="70" class="layer-label">Output</text>
  <circle cx="320" cy="140" r="12" class="neuron"/>

  <!-- Connections -->
  <line x1="92" y1="100" x2="188" y2="120" class="connection"/>
  <line x1="92" y1="140" x2="188" y2="120" class="connection"/>
  <line x1="92" y1="180" x2="188" y2="120" class="connection"/>
  <line x1="92" y1="100" x2="188" y2="160" class="connection"/>
  <line x1="92" y1="140" x2="188" y2="160" class="connection"/>
  <line x1="92" y1="180" x2="188" y2="160" class="connection"/>
  <line x1="212" y1="120" x2="308" y2="140" class="connection"/>
  <line x1="212" y1="160" x2="308" y2="140" class="connection"/>

  <!-- Explanatory Text -->
  <text x="200" y="250" class="info-text">
    <tspan x="200" dy="0">Connections (weights) link neurons between layers.</tspan>
    <tspan x="200" dy="20">Each connection has a strength that gets adjusted during learning.</tspan>
  </text>
</svg>'''

        else:
            # Step 3+: Show data flow and computation
            return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes flow {{ 0% {{ opacity: 0; transform: translateX(-20px); }} 50% {{ opacity: 1; }} 100% {{ opacity: 0; transform: translateX(20px); }} }}
      @keyframes pulse {{ 0%, 100% {{ r: 12; }} 50% {{ r: 16; }} }}
      .neuron {{ fill: #3b82f6; stroke: #1e40af; stroke-width: 2; }}
      .connection {{ stroke: #6b7280; stroke-width: 2; }}
      .data-flow {{ animation: flow 2s infinite; fill: #ef4444; }}
      .layer-label {{ font-family: Arial; font-size: 14px; font-weight: bold; fill: #374151; text-anchor: middle; }}
      .step-text {{ font-family: Arial; font-size: 16px; fill: #1e40af; text-anchor: middle; font-weight: bold; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Step Indicator -->
  <text x="200" y="30" class="step-text">Step {step_number}: Data Processing</text>

  <!-- Input Layer -->
  <text x="80" y="70" class="layer-label">Input</text>
  <circle cx="80" cy="100" r="12" class="neuron"/>
  <circle cx="80" cy="140" r="12" class="neuron"/>
  <circle cx="80" cy="180" r="12" class="neuron"/>

  <!-- Hidden Layer -->
  <text x="200" y="70" class="layer-label">Hidden</text>
  <circle cx="200" cy="120" r="12" class="neuron" style="animation: pulse 2s infinite;"/>
  <circle cx="200" cy="160" r="12" class="neuron" style="animation: pulse 2s infinite;"/>

  <!-- Output Layer -->
  <text x="320" y="70" class="layer-label">Output</text>
  <circle cx="320" cy="140" r="12" class="neuron" style="animation: pulse 2s infinite;"/>

  <!-- Connections -->
  <line x1="92" y1="100" x2="188" y2="120" class="connection"/>
  <line x1="92" y1="140" x2="188" y2="120" class="connection"/>
  <line x1="92" y1="180" x2="188" y2="120" class="connection"/>
  <line x1="92" y1="100" x2="188" y2="160" class="connection"/>
  <line x1="92" y1="140" x2="188" y2="160" class="connection"/>
  <line x1="92" y1="180" x2="188" y2="160" class="connection"/>
  <line x1="212" y1="120" x2="308" y2="140" class="connection"/>
  <line x1="212" y1="160" x2="308" y2="140" class="connection"/>

  <!-- Data Flow Animation -->
  <circle cx="136" cy="110" r="4" class="data-flow"/>
  <circle cx="264" cy="130" r="4" class="data-flow"/>

  <!-- Explanatory Text -->
  <text x="200" y="250" class="info-text">
    <tspan x="200" dy="0">Data flows forward through the network.</tspan>
    <tspan x="200" dy="20">Each neuron computes a weighted sum and applies activation.</tspan>
  </text>
</svg>'''

    def _generate_gradient_descent_step_svg(self, topic, step, step_number, total_steps):
        """Generate gradient descent step-by-step visualization."""
        if step_number == 1:
            # Step 1: Show the loss curve
            return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes drawCurve {{ 0% {{ stroke-dashoffset: 400; }} 100% {{ stroke-dashoffset: 0; }} }}
      .curve {{ stroke: #3b82f6; stroke-width: 3; fill: none; stroke-dasharray: 400; animation: drawCurve 2s ease-in; }}
      .axis {{ stroke: #374151; stroke-width: 2; }}
      .label {{ font-family: Arial; font-size: 12px; fill: #374151; }}
      .step-text {{ font-family: Arial; font-size: 16px; fill: #1e40af; text-anchor: middle; font-weight: bold; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Step Indicator -->
  <text x="200" y="30" class="step-text">Step {step_number}: The Loss Landscape</text>

  <!-- Axes -->
  <line x1="30" y1="250" x2="350" y2="250" class="axis"/>
  <line x1="30" y1="250" x2="30" y2="50" class="axis"/>
  <text x="190" y="275" class="label">Model Parameters</text>
  <text x="10" y="155" class="label" transform="rotate(-90 10 155)">Loss Value</text>

  <!-- Loss Curve -->
  <path d="M 50 80 Q 125 60 200 200 Q 275 240 300 180" class="curve"/>

  <!-- Labels -->
  <text x="50" y="70" class="label">Start</text>
  <text x="200" y="220" class="label">Minimum</text>

  <!-- Explanatory Text -->
  <text x="200" y="260" class="info-text">
    <tspan x="200" dy="0">The loss function creates a landscape we want to navigate.</tspan>
    <tspan x="200" dy="20">Our goal is to find the lowest point (minimum loss).</tspan>
  </text>
</svg>'''

        elif step_number == 2:
            # Step 2: Show initial point
            return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes fadeIn {{ 0% {{ opacity: 0; }} 100% {{ opacity: 1; }} }}
      .curve {{ stroke: #3b82f6; stroke-width: 3; fill: none; }}
      .point {{ fill: #ef4444; stroke: #dc2626; stroke-width: 2; animation: fadeIn 1s ease-in; }}
      .axis {{ stroke: #374151; stroke-width: 2; }}
      .label {{ font-family: Arial; font-size: 12px; fill: #374151; }}
      .step-text {{ font-family: Arial; font-size: 16px; fill: #1e40af; text-anchor: middle; font-weight: bold; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Step Indicator -->
  <text x="200" y="30" class="step-text">Step {step_number}: Starting Point</text>

  <!-- Axes -->
  <line x1="30" y1="250" x2="350" y2="250" class="axis"/>
  <line x1="30" y1="250" x2="30" y2="50" class="axis"/>
  <text x="190" y="275" class="label">Model Parameters</text>
  <text x="10" y="155" class="label" transform="rotate(-90 10 155)">Loss Value</text>

  <!-- Loss Curve -->
  <path d="M 50 80 Q 125 60 200 200 Q 275 240 300 180" class="curve"/>

  <!-- Starting Point -->
  <circle cx="80" cy="100" r="8" class="point"/>
  <text x="80" y="85" class="label">Start</text>

  <!-- Explanatory Text -->
  <text x="200" y="260" class="info-text">
    <tspan x="200" dy="0">We begin with random parameter values.</tspan>
    <tspan x="200" dy="20">The loss is high - we need to find better parameters.</tspan>
  </text>
</svg>'''

        else:
            # Step 3+: Show movement toward minimum
            return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes moveDown {{ 0% {{ cx: 80; cy: 100; }} 50% {{ cx: 150; cy: 120; }} 100% {{ cx: 220; cy: 190; }} }}
      @keyframes drawArrow {{ 0% {{ stroke-dashoffset: 50; }} 100% {{ stroke-dashoffset: 0; }} }}
      .curve {{ stroke: #3b82f6; stroke-width: 3; fill: none; }}
      .point {{ fill: #ef4444; stroke: #dc2626; stroke-width: 2; animation: moveDown 3s ease-in-out infinite; }}
      .path {{ stroke: #10b981; stroke-width: 3; stroke-dasharray: 10,5; animation: drawArrow 2s ease-in; }}
      .axis {{ stroke: #374151; stroke-width: 2; }}
      .label {{ font-family: Arial; font-size: 12px; fill: #374151; }}
      .step-text {{ font-family: Arial; font-size: 16px; fill: #1e40af; text-anchor: middle; font-weight: bold; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Step Indicator -->
  <text x="200" y="30" class="step-text">Step {step_number}: Finding the Minimum</text>

  <!-- Axes -->
  <line x1="30" y1="250" x2="350" y2="250" class="axis"/>
  <line x1="30" y1="250" x2="30" y2="50" class="axis"/>
  <text x="190" y="275" class="label">Model Parameters</text>
  <text x="10" y="155" class="label" transform="rotate(-90 10 155)">Loss Value</text>

  <!-- Loss Curve -->
  <path d="M 50 80 Q 125 60 200 200 Q 275 240 300 180" class="curve"/>

  <!-- Optimization Path -->
  <path d="M 80 100 Q 125 110 150 120 Q 175 130 200 150 Q 215 165 220 180" class="path"/>

  <!-- Moving Point -->
  <circle cx="80" cy="100" r="8" class="point"/>

  <!-- Labels -->
  <text x="220" y="210" class="label">Minimum</text>

  <!-- Explanatory Text -->
  <text x="200" y="260" class="info-text">
    <tspan x="200" dy="0">Gradient descent follows the steepest downward path.</tspan>
    <tspan x="200" dy="20">Each step reduces the loss until we reach the minimum.</tspan>
  </text>
</svg>'''

    def _generate_concept_diagram_step_svg(self, topic, step, step_number, total_steps):
        """Generate concept diagram step-by-step visualization."""
        elements = ["Input", "Process", "Components", "Output"]
        visible_elements = elements[:step_number]

        opacity_base = 0.3
        opacity_active = 1.0

        return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes fadeIn {{ 0% {{ opacity: 0; transform: scale(0.8); }} 100% {{ opacity: 1; transform: scale(1); }} }}
      .concept-circle {{ fill: #3b82f6; stroke: #1e40af; stroke-width: 3; }}
      .element {{ fill: #10b981; stroke: #059669; stroke-width: 2; }}
      .connection {{ stroke: #6b7280; stroke-width: 2; }}
      .label {{ font-family: Arial; font-size: 12px; fill: white; text-anchor: middle; font-weight: bold; }}
      .title {{ font-family: Arial; font-size: 16px; fill: #1e40af; text-anchor: middle; font-weight: bold; }}
      .step-text {{ font-family: Arial; font-size: 16px; fill: #1e40af; text-anchor: middle; font-weight: bold; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Step Indicator -->
  <text x="200" y="30" class="step-text">Step {step_number}: {step.get("title", f"Understanding {topic}")}</text>

  <!-- Central Concept -->
  <circle cx="200" cy="120" r="40" class="concept-circle"/>
  <text x="200" y="130" class="title">{topic[:10]}</text>

  <!-- Element 1: Input -->
  <circle cx="100" cy="200" r="25" class="element" opacity="{opacity_active if 'Input' in visible_elements else opacity_base}" style="animation: fadeIn 1s ease-in;"/>
  <text x="100" y="208" class="label">Input</text>

  <!-- Element 2: Process -->
  <circle cx="200" cy="220" r="25" class="element" opacity="{opacity_active if 'Process' in visible_elements else opacity_base}" style="animation: fadeIn 1.5s ease-in;"/>
  <text x="200" y="228" class="label">Process</text>

  <!-- Element 3: Components -->
  <circle cx="300" cy="200" r="25" class="element" opacity="{opacity_active if 'Components' in visible_elements else opacity_base}" style="animation: fadeIn 2s ease-in;"/>
  <text x="300" y="208" class="label">Parts</text>

  <!-- Element 4: Output -->
  <circle cx="200" cy="280" r="25" fill="#f59e0b" stroke="#d97706" stroke-width="2" opacity="{opacity_active if 'Output' in visible_elements else opacity_base}" style="animation: fadeIn 2.5s ease-in;"/>
  <text x="200" y="288" class="label">Output</text>

  <!-- Connections -->
  <line x1="200" y1="160" x2="125" y2="185" class="connection" opacity="{opacity_active if step_number >= 2 else opacity_base}"/>
  <line x1="200" y1="160" x2="200" y2="195" class="connection" opacity="{opacity_active if step_number >= 3 else opacity_base}"/>
  <line x1="200" y1="160" x2="275" y2="185" class="connection" opacity="{opacity_active if step_number >= 3 else opacity_base}"/>
  <line x1="200" y1="245" x2="200" y2="255" class="connection" opacity="{opacity_active if step_number >= 4 else opacity_base}"/>

  <!-- Explanatory Text -->
  <text x="200" y="260" class="info-text">
    <tspan x="200" dy="0">{step.get("explanation", f"Step {step_number} in understanding {topic}")}</tspan>
  </text>
</svg>'''

    def _get_fallback_steps(self, topic):
        """Generate fallback steps for concepts when LLM fails."""
        return {
            "steps": [
                {
                    "step_number": 1,
                    "title": "Introduction",
                    "explanation": f"Understanding the basic concept of {topic}",
                    "visual_focus": "Core concept representation",
                    "key_insight": f"What {topic} fundamentally represents"
                },
                {
                    "step_number": 2,
                    "title": "Components",
                    "explanation": f"Breaking down {topic} into its key components",
                    "visual_focus": "Individual parts and relationships",
                    "key_insight": "How the components work together"
                },
                {
                    "step_number": 3,
                    "title": "Process",
                    "explanation": f"How {topic} operates or functions",
                    "visual_focus": "Flow and transformation",
                    "key_insight": "The mechanism behind the concept"
                },
                {
                    "step_number": 4,
                    "title": "Applications",
                    "explanation": f"Practical uses and importance of {topic}",
                    "visual_focus": "Real-world connections",
                    "key_insight": "Why this concept matters"
                }
            ],
            "animation_type": "concept_diagram",
            "overall_description": f"Step-by-step breakdown of {topic} from basics to applications"
        }

        return {
            "concept": topic.title(),
            "intuition": intuition,
            "visual_metaphor": steps_data.get("overall_description", f"Step-by-step visualization of {topic}"),
            "animation_steps": animation_steps,
            "total_steps": len(animation_steps),
            "math_explanation": math_explanation,
            "narration": f"Let me walk you through {topic} step by step with this interactive visualization."
        }

    def _generate_dynamic_svg(self, topic, analysis):
        """
        Generate dynamic SVG animation based on LLM analysis of the concept.
        """
        animation_type = analysis.get("animation_type", "concept_diagram")
        key_elements = analysis.get("key_elements", ["concept", "components"])

        if animation_type == "neural_network":
            return self._generate_neural_network_svg(topic, key_elements)
        elif animation_type == "gradient_descent":
            return self._generate_gradient_descent_svg(topic, key_elements)
        elif animation_type == "decision_tree":
            return self._generate_decision_tree_svg(topic, key_elements)
        elif animation_type == "data_flow":
            return self._generate_data_flow_svg(topic, key_elements)
        elif animation_type == "algorithm_steps":
            return self._generate_algorithm_steps_svg(topic, key_elements)
        else:
            return self._generate_concept_diagram_svg(topic, key_elements)

    def _generate_neural_network_svg(self, topic, key_elements):
        """Generate neural network visualization."""
        return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes flow {{ 0% {{ opacity: 0; transform: translateX(-20px); }} 50% {{ opacity: 1; }} 100% {{ opacity: 0; transform: translateX(20px); }} }}
      @keyframes pulse {{ 0%, 100% {{ r: 12; }} 50% {{ r: 16; }} }}
      .neuron {{ fill: #3b82f6; stroke: #1e40af; stroke-width: 2; }}
      .connection {{ stroke: #6b7280; stroke-width: 2; }}
      .data-flow {{ animation: flow 2s infinite; fill: #ef4444; }}
      .layer-label {{ font-family: Arial; font-size: 14px; font-weight: bold; fill: #374151; text-anchor: middle; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Input Layer -->
  <text x="80" y="30" class="layer-label">Input</text>
  <circle cx="80" cy="80" r="12" class="neuron"/>
  <circle cx="80" cy="120" r="12" class="neuron"/>
  <circle cx="80" cy="160" r="12" class="neuron"/>

  <!-- Hidden Layer -->
  <text x="200" y="30" class="layer-label">Hidden</text>
  <circle cx="200" cy="100" r="12" class="neuron"/>
  <circle cx="200" cy="140" r="12" class="neuron"/>

  <!-- Output Layer -->
  <text x="320" y="30" class="layer-label">Output</text>
  <circle cx="320" cy="120" r="12" class="neuron"/>

  <!-- Connections -->
  <line x1="92" y1="80" x2="188" y2="100" class="connection"/>
  <line x1="92" y1="120" x2="188" y2="100" class="connection"/>
  <line x1="92" y1="160" x2="188" y2="100" class="connection"/>
  <line x1="92" y1="80" x2="188" y2="140" class="connection"/>
  <line x1="92" y1="120" x2="188" y2="140" class="connection"/>
  <line x1="92" y1="160" x2="188" y2="140" class="connection"/>
  <line x1="212" y1="100" x2="308" y2="120" class="connection"/>
  <line x1="212" y1="140" x2="308" y2="120" class="connection"/>

  <!-- Data Flow Animation -->
  <circle cx="136" cy="90" r="4" class="data-flow"/>
  <circle cx="264" cy="110" r="4" class="data-flow"/>

  <!-- Explanatory Text -->
  <text x="200" y="250" class="info-text">
    <tspan x="200" dy="0">Neural network processing data through</tspan>
    <tspan x="200" dy="20">multiple layers of computation</tspan>
  </text>
</svg>'''

    def _generate_gradient_descent_svg(self, topic, key_elements):
        """Generate gradient descent optimization visualization."""
        return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes moveDown {{ 0% {{ cx: 50; cy: 80; }} 100% {{ cx: 200; cy: 200; }} }}
      .curve {{ stroke: #3b82f6; stroke-width: 3; fill: none; }}
      .point {{ fill: #ef4444; animation: moveDown 3s ease-in-out infinite; }}
      .axis {{ stroke: #374151; stroke-width: 2; }}
      .label {{ font-family: Arial; font-size: 12px; fill: #374151; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Axes -->
  <line x1="30" y1="250" x2="350" y2="250" class="axis"/>
  <line x1="30" y1="250" x2="30" y2="50" class="axis"/>
  <text x="190" y="275" class="label">Parameters</text>
  <text x="10" y="155" class="label" transform="rotate(-90 10 155)">Loss</text>

  <!-- Loss Curve -->
  <path d="M 50 80 Q 125 60 200 200 Q 275 240 300 180" class="curve"/>

  <!-- Moving Point -->
  <circle cx="50" cy="80" r="6" class="point"/>

  <!-- Labels -->
  <text x="50" y="70" class="label">Start</text>
  <text x="200" y="220" class="label">Minimum</text>

  <!-- Explanatory Text -->
  <text x="200" y="260" class="info-text">
    <tspan x="200" dy="0">Gradient descent finds optimal parameters</tspan>
    <tspan x="200" dy="20">by minimizing the loss function</tspan>
  </text>
</svg>'''

    def _generate_decision_tree_svg(self, topic, key_elements):
        """Generate decision tree visualization."""
        return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes grow {{ 0% {{ opacity: 0; transform: scale(0); }} 100% {{ opacity: 1; transform: scale(1); }} }}
      .node {{ fill: #10b981; stroke: #059669; stroke-width: 2; animation: grow 1s ease-out; }}
      .connection {{ stroke: #374151; stroke-width: 2; }}
      .label {{ font-family: Arial; font-size: 11px; fill: white; text-anchor: middle; font-weight: bold; }}
      .condition {{ font-family: Arial; font-size: 10px; fill: #374151; text-anchor: middle; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Root Node -->
  <circle cx="200" cy="60" r="25" class="node"/>
  <text x="200" y="68" class="label">Feature</text>

  <!-- Branches -->
  <line x1="200" y1="85" x2="120" y2="130" class="connection"/>
  <line x1="200" y1="85" x2="280" y2="130" class="connection"/>
  <text x="160" y="115" class="condition">True</text>
  <text x="240" y="115" class="condition">False</text>

  <!-- Child Nodes -->
  <circle cx="120" cy="160" r="20" class="node"/>
  <circle cx="280" cy="160" r="20" class="node"/>
  <text x="120" y="167" class="label">Split</text>
  <text x="280" y="167" class="label">Leaf</text>

  <!-- Final Branches -->
  <line x1="120" y1="180" x2="80" y2="220" class="connection"/>
  <line x1="120" y1="180" x2="160" y2="220" class="connection"/>

  <!-- Leaf Nodes -->
  <circle cx="80" cy="240" r="15" fill="#ef4444"/>
  <circle cx="160" cy="240" r="15" fill="#22c55e"/>
  <circle cx="280" cy="240" r="15" fill="#22c55e"/>
  <text x="80" y="245" class="label">No</text>
  <text x="160" y="245" class="label">Yes</text>
  <text x="280" y="245" class="label">Yes</text>

  <!-- Explanatory Text -->
  <text x="200" y="280" class="info-text">
    <tspan x="200" dy="0">Decision trees make predictions by</tspan>
    <tspan x="200" dy="20">traversing conditional branches</tspan>
  </text>
</svg>'''

    def _generate_data_flow_svg(self, topic, key_elements):
        """Generate data flow visualization."""
        return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes flow {{ 0% {{ opacity: 0; transform: translateX(-30px); }} 50% {{ opacity: 1; }} 100% {{ opacity: 0; transform: translateX(30px); }} }}
      .data-point {{ animation: flow 3s infinite; fill: #3b82f6; }}
      .process {{ fill: #10b981; stroke: #059669; stroke-width: 2; }}
      .arrow {{ fill: #6b7280; }}
      .label {{ font-family: Arial; font-size: 12px; fill: #374151; text-anchor: middle; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Input -->
  <rect x="50" y="120" width="60" height="40" rx="8" class="process"/>
  <text x="80" y="145" class="label">Input</text>

  <!-- Arrow -->
  <polygon points="120,130 140,140 120,150" class="arrow"/>

  <!-- Process -->
  <rect x="160" y="120" width="80" height="40" rx="8" class="process"/>
  <text x="200" y="145" class="label">Process</text>

  <!-- Arrow -->
  <polygon points="250,130 270,140 250,150" class="arrow"/>

  <!-- Output -->
  <rect x="290" y="120" width="60" height="40" rx="8" fill="#f59e0b" stroke="#d97706" stroke-width="2"/>
  <text x="320" y="145" class="label">Output</text>

  <!-- Data Flow Animation -->
  <circle cx="80" cy="140" r="4" class="data-point"/>
  <circle cx="200" cy="140" r="4" class="data-point"/>
  <circle cx="320" cy="140" r="4" class="data-point"/>

  <!-- Explanatory Text -->
  <text x="200" y="200" class="info-text">
    <tspan x="200" dy="0">Data flows through transformation steps</tspan>
    <tspan x="200" dy="20">from input to final output</tspan>
  </text>
</svg>'''

    def _generate_algorithm_steps_svg(self, topic, key_elements):
        """Generate algorithm steps visualization."""
        steps = key_elements[:5] if len(key_elements) > 5 else key_elements + [""] * (5 - len(key_elements))

        return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes step {{ 0% {{ opacity: 0.3; }} 50% {{ opacity: 1; }} 100% {{ opacity: 0.7; }} }}
      .step-box {{ fill: #e5e7eb; stroke: #9ca3af; stroke-width: 2; }}
      .active-step {{ fill: #3b82f6; animation: step 2s infinite; }}
      .step-text {{ font-family: Arial; font-size: 10px; fill: #374151; text-anchor: middle; }}
      .arrow {{ fill: #6b7280; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Step 1 -->
  <rect x="20" y="80" width="60" height="30" rx="5" class="step-box active-step"/>
  <text x="50" y="100" class="step-text">{steps[0] or "Step 1"}</text>

  <!-- Arrow -->
  <polygon points="90,90 110,95 90,100" class="arrow"/>

  <!-- Step 2 -->
  <rect x="130" y="80" width="60" height="30" rx="5" class="step-box"/>
  <text x="160" y="100" class="step-text">{steps[1] or "Step 2"}</text>

  <!-- Arrow -->
  <polygon points="200,90 220,95 200,100" class="arrow"/>

  <!-- Step 3 -->
  <rect x="240" y="80" width="60" height="30" rx="5" class="step-box"/>
  <text x="270" y="100" class="step-text">{steps[2] or "Step 3"}</text>

  <!-- Arrow -->
  <polygon points="310,90 330,95 310,100" class="arrow"/>

  <!-- Step 4 -->
  <rect x="350" y="80" width="30" height="30" rx="5" class="step-box"/>
  <text x="365" y="100" class="step-text">...</text>

  <!-- Explanatory Text -->
  <text x="200" y="160" class="info-text">
    <tspan x="200" dy="0">Algorithm executes step-by-step</tspan>
    <tspan x="200" dy="20">processing through defined stages</tspan>
  </text>
</svg>'''

    def _generate_concept_diagram_svg(self, topic, key_elements):
        """Generate general concept diagram."""
        elements = key_elements[:4] if len(key_elements) > 4 else key_elements + [""] * (4 - len(key_elements))

        return f'''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes rotate {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      .concept-circle {{ fill: #3b82f6; stroke: #1e40af; stroke-width: 3; }}
      .element {{ fill: #10b981; stroke: #059669; stroke-width: 2; }}
      .connection {{ stroke: #6b7280; stroke-width: 2; }}
      .label {{ font-family: Arial; font-size: 12px; fill: white; text-anchor: middle; font-weight: bold; }}
      .title {{ font-family: Arial; font-size: 16px; fill: #1e40af; text-anchor: middle; font-weight: bold; }}
      .info-text {{ font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }}
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Central Concept -->
  <circle cx="200" cy="120" r="40" class="concept-circle"/>
  <text x="200" y="130" class="title">{topic[:10]}</text>

  <!-- Element 1 -->
  <circle cx="120" cy="200" r="25" class="element"/>
  <text x="120" y="208" class="label">{elements[0][:6] or "Part"}</text>

  <!-- Element 2 -->
  <circle cx="280" cy="200" r="25" class="element"/>
  <text x="280" y="208" class="label">{elements[1][:6] or "Part"}</text>

  <!-- Element 3 -->
  <circle cx="160" cy="250" r="20" class="element"/>
  <text x="160" y="257" class="label">{elements[2][:5] or "Comp"}</text>

  <!-- Element 4 -->
  <circle cx="240" cy="250" r="20" class="element"/>
  <text x="240" y="257" class="label">{elements[3][:5] or "Comp"}</text>

  <!-- Connections -->
  <line x1="200" y1="160" x2="120" y2="175" class="connection"/>
  <line x1="200" y1="160" x2="280" y2="175" class="connection"/>
  <line x1="120" y1="225" x2="160" y2="230" class="connection"/>
  <line x1="280" y1="225" x2="240" y2="230" class="connection"/>

  <!-- Explanatory Text -->
  <text x="200" y="290" class="info-text">
    <tspan x="200" dy="0">Interactive concept visualization</tspan>
    <tspan x="200" dy="15">showing relationships and components</tspan>
  </text>
</svg>'''

        # Get explanation from LLM
        explanation_prompt = f"Explain the concept '{topic}' in 2-3 sentences for a {user_level} learner. Focus on intuition and practical applications."
        intuition = self.generate_response(explanation_prompt)

        # Get math explanation
        math_prompt = f"Provide a concise mathematical definition of '{topic}' using LaTeX notation."
        math_explanation = self.generate_response(math_prompt)

        return {
            "concept": topic.title(),
            "intuition": intuition,
            "visual_metaphor": analysis["animation_description"],
            "animation_svg": svg_animation,
            "math_explanation": math_explanation,
            "narration": f"Let me show you how {topic} works with this interactive visualization."
        }

    def _get_concept_data(self, topic):
        """Return hardcoded SVG animations for common ML concepts."""
        animations = {
            "neural network": {
                "description": "A neural network with three layers: input, hidden, and output, showing data flow.",
                "svg": '''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes flow { 0% { opacity: 0; transform: translateX(-20px); } 50% { opacity: 1; } 100% { opacity: 0; transform: translateX(20px); } }
      @keyframes pulse { 0%, 100% { r: 12; } 50% { r: 16; } }
      .neuron { fill: #3b82f6; stroke: #1e40af; stroke-width: 2; }
      .connection { stroke: #6b7280; stroke-width: 2; }
      .data-flow { animation: flow 2s infinite; fill: #ef4444; }
      .layer-label { font-family: Arial; font-size: 14px; font-weight: bold; fill: #374151; text-anchor: middle; }
      .info-text { font-family: Arial; font-size: 12px; fill: #6b7280; }
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Input Layer -->
  <text x="80" y="30" class="layer-label">Input</text>
  <circle cx="80" cy="80" r="12" class="neuron"/>
  <circle cx="80" cy="120" r="12" class="neuron"/>
  <circle cx="80" cy="160" r="12" class="neuron"/>

  <!-- Hidden Layer -->
  <text x="200" y="30" class="layer-label">Hidden</text>
  <circle cx="200" cy="100" r="12" class="neuron"/>
  <circle cx="200" cy="140" r="12" class="neuron"/>

  <!-- Output Layer -->
  <text x="320" y="30" class="layer-label">Output</text>
  <circle cx="320" cy="120" r="12" class="neuron"/>

  <!-- Connections -->
  <line x1="92" y1="80" x2="188" y2="100" class="connection"/>
  <line x1="92" y1="120" x2="188" y2="100" class="connection"/>
  <line x1="92" y1="160" x2="188" y2="100" class="connection"/>
  <line x1="92" y1="80" x2="188" y2="140" class="connection"/>
  <line x1="92" y1="120" x2="188" y2="140" class="connection"/>
  <line x1="92" y1="160" x2="188" y2="140" class="connection"/>
  <line x1="212" y1="100" x2="308" y2="120" class="connection"/>
  <line x1="212" y1="140" x2="308" y2="120" class="connection"/>

  <!-- Data Flow Animation -->
  <circle cx="136" cy="90" r="4" class="data-flow"/>
  <circle cx="264" cy="110" r="4" class="data-flow"/>

  <!-- Explanatory Text -->
  <text x="200" y="250" class="info-text" text-anchor="middle">
    <tspan x="200" dy="0">Click neurons to see data flow</tspan>
    <tspan x="200" dy="20">Hover for explanations</tspan>
  </text>
</svg>'''
            },
            "gradient descent": {
                "description": "A point moving down a loss curve to find the minimum value.",
                "svg": '''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes moveDown { 0% { cx: 50; cy: 80; } 100% { cx: 200; cy: 200; } }
      .curve { stroke: #3b82f6; stroke-width: 3; fill: none; }
      .point { fill: #ef4444; animation: moveDown 3s ease-in-out infinite; }
      .axis { stroke: #374151; stroke-width: 2; }
      .label { font-family: Arial; font-size: 12px; fill: #374151; }
      .info-text { font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Axes -->
  <line x1="30" y1="250" x2="350" y2="250" class="axis"/>
  <line x1="30" y1="250" x2="30" y2="50" class="axis"/>
  <text x="190" y="275" class="label">Parameters</text>
  <text x="10" y="155" class="label" transform="rotate(-90 10 155)">Loss</text>

  <!-- Loss Curve -->
  <path d="M 50 80 Q 125 60 200 200 Q 275 240 300 180" class="curve"/>

  <!-- Moving Point -->
  <circle cx="50" cy="80" r="6" class="point"/>

  <!-- Labels -->
  <text x="50" y="70" class="label">Start</text>
  <text x="200" y="220" class="label">Minimum</text>

  <!-- Explanatory Text -->
  <text x="200" y="260" class="info-text">
    <tspan x="200" dy="0">Gradient descent finds the minimum</tspan>
    <tspan x="200" dy="20">by following the steepest path down</tspan>
  </text>
</svg>'''
            },
            "decision tree": {
                "description": "A tree structure showing how decisions branch based on features.",
                "svg": '''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes grow { 0% { opacity: 0; transform: scale(0); } 100% { opacity: 1; transform: scale(1); } }
      .node { fill: #10b981; stroke: #059669; stroke-width: 2; animation: grow 1s ease-out; }
      .connection { stroke: #374151; stroke-width: 2; }
      .label { font-family: Arial; font-size: 11px; fill: white; text-anchor: middle; font-weight: bold; }
      .condition { font-family: Arial; font-size: 10px; fill: #374151; text-anchor: middle; }
      .info-text { font-family: Arial; font-size: 12px; fill: #6b7280; text-anchor: middle; }
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Root Node -->
  <circle cx="200" cy="60" r="25" class="node"/>
  <text x="200" y="68" class="label">Age</text>

  <!-- Branches -->
  <line x1="200" y1="85" x2="120" y2="130" class="connection"/>
  <line x1="200" y1="85" x2="280" y2="130" class="connection"/>
  <text x="160" y="115" class="condition">< 30</text>
  <text x="240" y="115" class="condition">≥ 30</text>

  <!-- Child Nodes -->
  <circle cx="120" cy="160" r="20" class="node"/>
  <circle cx="280" cy="160" r="20" class="node"/>
  <text x="120" y="167" class="label">High</text>
  <text x="280" y="167" class="label">Low</text>

  <!-- Final Branches -->
  <line x1="120" y1="180" x2="80" y2="220" class="connection"/>
  <line x1="120" y1="180" x2="160" y2="220" class="connection"/>
  <line x1="280" y1="180" x2="240" y2="220" class="connection"/>
  <line x1="280" y1="180" x2="320" y2="220" class="connection"/>

  <!-- Leaf Nodes -->
  <circle cx="80" cy="240" r="15" fill="#ef4444"/>
  <circle cx="160" cy="240" r="15" fill="#22c55e"/>
  <circle cx="240" cy="240" r="15" fill="#ef4444"/>
  <circle cx="320" cy="240" r="15" fill="#22c55e"/>
  <text x="80" y="245" class="label">No</text>
  <text x="160" y="245" class="label">Yes</text>
  <text x="240" y="245" class="label">No</text>
  <text x="320" y="245" class="label">Yes</text>

  <!-- Explanatory Text -->
  <text x="200" y="280" class="info-text">
    <tspan x="200" dy="0">Decision trees split data based on features</tspan>
    <tspan x="200" dy="20">to make predictions at the leaves</tspan>
  </text>
</svg>'''
            }
        }

        # Default fallback
        return animations.get(topic, {
            "description": f"An interactive visualization of {topic}",
            "svg": self._generate_fallback_svg(topic)
        })

    def _generate_fallback_svg(self, topic):
        """Generate a basic fallback SVG animation for any concept."""
        return '''<svg width="400" height="300" viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
      @keyframes pulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.1); } }
      .fade-in { animation: fadeIn 2s ease-in; }
      .pulse { animation: pulse 1s infinite; }
      text { font-family: Arial, sans-serif; font-size: 14px; fill: #333; }
      .title { font-size: 18px; font-weight: bold; fill: #2563eb; }
    </style>
  </defs>

  <!-- Background -->
  <rect width="400" height="300" fill="#f8fafc" rx="10"/>

  <!-- Title -->
  <text x="200" y="40" text-anchor="middle" class="title fade-in">''' + topic + '''</text>

  <!-- Central Concept Circle -->
  <circle cx="200" cy="150" r="60" fill="#3b82f6" class="pulse" opacity="0.8"/>
  <text x="200" y="160" text-anchor="middle" fill="white" font-weight="bold">Concept</text>

  <!-- Explanation Text -->
  <text x="200" y="240" text-anchor="middle" class="fade-in">
    <tspan x="200" dy="0">Interactive visualization of</tspan>
    <tspan x="200" dy="20">''' + topic + ''' in action</tspan>
  </text>

  <!-- Interactive Hint -->
  <text x="200" y="280" text-anchor="middle" fill="#6b7280" font-size="12">
    Hover or click for more details
  </text>
</svg>'''

# Singleton instance
llm_service = LLMService()
llm_service = LLMService()
