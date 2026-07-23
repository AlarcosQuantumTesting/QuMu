import uuid
import json
import os
from typing import Dict, Tuple, Optional, List
from google import genai
from google.genai import types

class MutationAnalysisService:
    # Simulación de persistencia
    _storage = {} 

    def __init__(self, api_key: str = None, prompt_template_path: str = None):
        # 1. Inicialización del Cliente (Solo si se proporciona API key)
        self.api_key = api_key
        self.client = genai.Client(api_key=api_key) if api_key else None
        
        # Modelo a usar
        self.model_name = "gemini-2.5-flash"
        
        # Ruta del template del prompt - usar ruta relativa al módulo si no se especifica
        if prompt_template_path is None:
            # Obtener la ruta del directorio donde está este archivo
            current_dir = os.path.dirname(os.path.abspath(__file__))
            prompt_template_path = os.path.join(current_dir, "system_prompt.txt")
        
        self.prompt_template_path = prompt_template_path

    def _save_session(self, conversation_id: str, system_instruction: str, history: list):
        """Guarda el contexto."""
        self._storage[conversation_id] = {
            "system": system_instruction,
            "history": history
        }

    def _get_session(self, conversation_id: str) -> Optional[Dict]:
        return self._storage.get(conversation_id)

    def _load_prompt_template(self) -> str:
        """Carga el template del prompt desde el archivo."""
        if not os.path.exists(self.prompt_template_path):
            raise FileNotFoundError(f"No se encontró el archivo de template: {self.prompt_template_path}")
        
        with open(self.prompt_template_path, 'r', encoding='utf-8') as f:
            return f.read()

    def _map_history_to_genai(self, stored_history: List[Dict]) -> List[types.Content]:
        """
        Convierte el historial guardado al formato del nuevo SDK.
        Entrada: [{'role': 'user', 'content': 'hola'}, ...]
        Salida: [types.Content(role='user', parts=[types.Part(text='hola')]), ...]
        """
        genai_history = []
        for msg in stored_history:
            # Mapeo de roles: 'assistant' -> 'model'
            role = "model" if msg["role"] == "assistant" else "user"
            
            genai_history.append(types.Content(
                role=role,
                parts=[types.Part(text=msg["content"])]
            ))
        return genai_history

    def start_analysis(self, statistics: Dict) -> Tuple[str, str]:
        """
        Inicia el análisis (sin historial previo).
        """
        conversation_id = str(uuid.uuid4())

        # 1. Preparar System Prompt desde el template
        stats_str = json.dumps(statistics, indent=2)
        prompt_template = self._load_prompt_template()
        system_prompt = prompt_template.format(stats_str=stats_str)
        
        prompt_usuario = "Por favor, analiza estos resultados y dame tus conclusiones."

        try:
            # 2. Llamada a generate_content (Nueva API)
            # Pasamos las instrucciones de sistema en el 'config'
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt_usuario,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.7
                )
            )
            
            initial_response = response.text

            # 3. Guardar sesión (formato agnóstico)
            initial_history = [
                {"role": "user", "content": prompt_usuario},
                {"role": "assistant", "content": initial_response}
            ]
            self._save_session(conversation_id, system_prompt, initial_history)

            return conversation_id, initial_response

        except Exception as e:
            print(f"Error en Gemini Start: {e}")
            raise e

    def follow_up_question(self, conversation_id: str, question: str) -> str:
        """
        Continúa la conversación recuperando el historial.
        """
        session_data = self._get_session(conversation_id)
        if not session_data:
            raise ValueError(f"Conversación no encontrada: {conversation_id}")

        system_instruction = session_data["system"]
        stored_history = session_data["history"]

        try:
            # 1. Convertir historial al formato del nuevo SDK
            history_objs = self._map_history_to_genai(stored_history)

            # 2. Crear instancia de Chat
            chat = self.client.chats.create(
                model=self.model_name,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction
                ),
                history=history_objs
            )

            # 3. Enviar mensaje
            response = chat.send_message(question)
            answer = response.text

            # 4. Actualizar almacenamiento
            stored_history.append({"role": "user", "content": question})
            stored_history.append({"role": "assistant", "content": answer})
            self._save_session(conversation_id, system_instruction, stored_history)

            return answer

        except Exception as e:
            print(f"Error en Gemini Follow-up: {e}")
            raise e