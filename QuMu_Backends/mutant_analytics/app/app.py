from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .controllers import MutationController
from .services import MutationAnalysisService, AIAnalysisService
import os


def create_app() -> FastAPI:

    # Create FastAPI app
    app = FastAPI(
        title="Mutation Analytics API",
        version="1.0.0",
        description="API para análisis y estadísticas de mutation testing con capacidades de IA"
    )
    
    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Initialize services
    gemini_api_key = os.getenv(
        "GEMINI_API_KEY"
    )
    mutation_analysis_service = MutationAnalysisService(api_key=gemini_api_key)
    ai_service = AIAnalysisService(mutation_analysis_service)
    
    # Initialize controllers
    mutation_controller = MutationController(ai_service)
    
    # Register routers
    app.include_router(mutation_controller.router)

    
    return app


# Create app instance
app = create_app()
