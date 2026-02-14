"""
Scheduler service - orchestrates the scheduling workflow
Handles:
1. Generate instance JSON from scheduling parameters and YouTube streams
2. Save to input directory
3. Execute Python algorithm
4. Read and return results
"""

import json
import subprocess
from pathlib import Path
from typing import Dict, Any
from app.services.instance_generator import InstanceGenerator
from app.utils.file_handler import save_json, load_json
from app.utils.config import DATA_INPUT_DIR, DATA_OUTPUT_DIR, ALGORITHM_SCRIPT, MAX_EXECUTION_TIME


class SchedulerService:
    """Service for orchestrating scheduling operations"""
    
    def __init__(self):
        self.input_dir = DATA_INPUT_DIR
        self.output_dir = DATA_OUTPUT_DIR
        self.instance_generator = InstanceGenerator()
    
    def generate_instance(self, scheduling_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate complete instance JSON from scheduling parameters
        Uses YouTube streams stored in backend + user parameters
        
        Args:
            scheduling_params: Scheduling parameters from frontend
        
        Returns:
            Complete instance dictionary ready for algorithm
        """
        instance = self.instance_generator.generate_instance(scheduling_params)
        return instance
    
    def save_instance(self, instance: Dict[str, Any]) -> Path:
        """
        Save instance to JSON file in input directory
        
        Args:
            instance: Instance dictionary to save
        
        Returns:
            Path to saved file
        """
        filepath = save_json(instance, self.input_dir, filename=None)
        return filepath
    
    def execute_algorithm(self, instance_file: str) -> Dict[str, Any]:
        """
        Execute Python algorithm on the instance file
        
        Args:
            instance_file: Path to input instance JSON file
        
        Returns:
            Execution result with status and output path
        """
        try:
            # Call Python algorithm
            result = subprocess.run(
                ["python", str(ALGORITHM_SCRIPT), str(instance_file)],
                capture_output=True,
                text=True,
                timeout=MAX_EXECUTION_TIME
            )
            
            if result.returncode != 0:
                return {
                    "status": "error",
                    "message": f"Algorithm execution failed: {result.stderr}"
                }
            
            return {
                "status": "success",
                "message": "Algorithm executed successfully"
            }
        
        except subprocess.TimeoutExpired:
            return {
                "status": "error",
                "message": f"Algorithm execution timed out after {MAX_EXECUTION_TIME}s"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Algorithm execution error: {str(e)}"
            }
    
    def get_result(self, request_id: str) -> Dict[str, Any]:
        """
        TODO: Retrieve scheduling result
        - Read output JSON
        - Format response
        - Return schedule
        """
        pass
    
    def get_result(self, request_id: str) -> Dict[str, Any]:
        """
        TODO: Retrieve scheduling result
        - Read output JSON
        - Format response
        - Return schedule
        """
        pass
