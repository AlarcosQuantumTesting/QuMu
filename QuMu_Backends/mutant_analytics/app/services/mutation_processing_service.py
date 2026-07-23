"""
Mutation Processing Service
Handles CSV file processing and statistics calculation
"""

import tempfile
import os
from typing import Dict, Optional, Tuple
from fastapi import UploadFile, HTTPException
from .mutation_statistics_service import MutationStatistics


class MutationProcessingService:
    """Service for processing mutation testing data"""
    
    @staticmethod
    async def process_csv_file(
        file: UploadFile,
        threshold: float = 0.05
    ) -> Dict:
        """
        Process a CSV file and calculate all mutation statistics.
        
        Args:
            file: CSV file with the killing matrix
            threshold: Threshold for rarely killed mutants (default 0.05)
            
        Returns:
            Dictionary with all calculated statistics
            
        Raises:
            HTTPException: If there's an error processing the file
        """
        # Validate file is CSV
        if not file.filename.endswith('.csv'):
            raise HTTPException(
                status_code=400,
                detail="El archivo debe ser un CSV (.csv)"
            )
        
        tmp_path = None
        try:
            # Read file content
            content = await file.read()
            
            # Create temporary file with content
            with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.csv') as tmp_file:
                tmp_file.write(content)
                tmp_path = tmp_file.name
            
            # Process CSV
            stats = MutationStatistics(tmp_path)
            
            # Validate data was loaded
            if not stats.matrix:
                raise HTTPException(
                    status_code=400,
                    detail="El archivo CSV está vacío o no tiene el formato correcto"
                )
            
            # Calculate statistics
            operator_rankings = stats.operator_rankings()
            zombie_stats = stats.zombie_statistics()
            return {
                "mutation_score": stats.mutation_score(),
                "kill_rate_per_test": stats.kill_rate_per_test(),
                "kill_rate_per_mutant": stats.kill_rate_per_mutant(),
                "rarely_killed_mutants": stats.rarely_killed_mutants(threshold),
                "subsumed_mutants": stats.subsumed_mutants(),
                "tests_with_unique_kills": stats.tests_with_unique_kills(),
                "most_lethal_operators": operator_rankings["most_lethal_operators"],
                "innocuous_operators": operator_rankings["innocuous_operators"],
                "zombie_summary": zombie_stats["zombie_summary"],
                "unstable_operators": zombie_stats["unstable_operators"]
            }
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error procesando el archivo CSV: {str(e)}"
            )
        finally:
            # Delete temporary file
            if tmp_path and os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    @staticmethod
    def prepare_stats_for_analysis(stats_dict: Dict) -> Dict:
        """
        Prepare statistics dictionary for AI analysis by removing large data.
        
        Args:
            stats_dict: Statistics dictionary
            
        Returns:
            Cleaned statistics dictionary
        """
        # Create a copy to avoid modifying original
        cleaned_stats = stats_dict.copy()
        
        # Remove large data that's not needed for analysis
        if "kill_rate_per_mutant" in cleaned_stats:
            del cleaned_stats["kill_rate_per_mutant"]
        
        return cleaned_stats


class AIAnalysisService:
    """Service for AI-powered mutation analysis"""
    
    def __init__(self, analysis_service):
        """
        Initialize with a MutationAnalysisService instance.
        
        Args:
            analysis_service: Instance of MutationAnalysisService
        """
        self.analysis_service = analysis_service
    
    def start_analysis(self, stats_dict: Dict) -> Tuple[str, str]:
        """
        Start a new AI analysis session.
        
        Args:
            stats_dict: Statistics dictionary
            
        Returns:
            Tuple of (conversation_id, analysis)
        """
        # Prepare stats for analysis
        cleaned_stats = MutationProcessingService.prepare_stats_for_analysis(stats_dict)
        
        # Start analysis with AI service
        return self.analysis_service.start_analysis(cleaned_stats)
    
    def ask_question(self, conversation_id: str, question: str) -> str:
        """
        Ask a follow-up question in an existing conversation.
        
        Args:
            conversation_id: The conversation ID
            question: The question to ask
            
        Returns:
            The AI response
            
        Raises:
            ValueError: If conversation not found
        """
        return self.analysis_service.follow_up_question(conversation_id, question)
