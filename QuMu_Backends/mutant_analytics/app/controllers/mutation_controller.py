from fastapi import APIRouter, HTTPException, File, UploadFile, Form
from typing import Optional
from ..models import StatisticsResponse, AnalysisResponse, ChatRequest, ChatResponse
from ..services import MutationProcessingService, AIAnalysisService


class MutationController:
    """Controller for mutation testing endpoints"""
    
    def __init__(self, ai_analysis_service: AIAnalysisService):
        
        self.router = APIRouter( tags=["Mutation Testing"])
        self.ai_service = ai_analysis_service
        self.processing_service = MutationProcessingService()
        
        # Register routes
        self._register_routes()
    
    def _register_routes(self):
        """Register all routes for this controller"""
        
        @self.router.post("/calculateStatistics", response_model=StatisticsResponse)
        async def calculate_statistics(
            file: UploadFile = File(..., description="Archivo CSV con la killing matrix"),
            threshold: Optional[float] = Form(0.05, description="Umbral para mutantes raramente matados")
        ):
            """
            Calcula estadísticas de mutation testing a partir de un archivo CSV.
            
            Args:
                file: Archivo CSV con la killing matrix
                threshold: Umbral para identificar mutantes raramente matados (por defecto 0.05)
                
            Returns:
                Objeto con todas las estadísticas calculadas
                
            Raises:
                HTTPException: Si hay un error procesando el archivo
            """
            stats_dict = await self.processing_service.process_csv_file(file, threshold)
            return StatisticsResponse(**stats_dict)
        
        @self.router.post("/uploadResults", response_model=AnalysisResponse)
        def upload_results(stats_json: StatisticsResponse):
            """
            Recibe las estadísticas calculadas e inicia un análisis con IA.
            
            Args:
                stats_json: Estadísticas de mutation testing
                
            Returns:
                ID de conversación y análisis inicial
            """
            stats_dict = stats_json.model_dump()
            conv_id, analisis = self.ai_service.start_analysis(stats_dict)
            
            return AnalysisResponse(
                conversation_id=conv_id,
                analysis=analisis
            )
        
        @self.router.post("/chatQuestion", response_model=ChatResponse)
        def chat_question(payload: ChatRequest):
            """
            Realiza una pregunta de seguimiento sobre un análisis previo.
            
            Args:
                payload: Objeto con conversation_id y question
                
            Returns:
                Respuesta del asistente de IA
                
            Raises:
                HTTPException: Si la conversación no existe
            """
            try:
                respuesta = self.ai_service.ask_question(
                    payload.conversation_id,
                    payload.question
                )
                return ChatResponse(response=respuesta)
            except ValueError as e:
                raise HTTPException(
                    status_code=404,
                    detail="Conversación expirada o no encontrada"
                )
