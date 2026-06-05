"""
Excel extractor dispatcher module.
Routes plant-specific Excel extractions to the appropriate extractor module.
"""
import logging
from sqlalchemy.orm import Session
from typing import Optional

logger = logging.getLogger("excel_extractor")

# Map of plant names to their specialized extractor modules
PLANT_EXTRACTORS = {
    "RSP": "excel_extractor_rsp"
}


def extract_and_save_excel(db: Session, file_path: str, report_month: str, plant: str) -> bool:
    """
    Routes Excel extraction to the appropriate plant-specific extractor.
    
    Args:
        db: Database session
        file_path: Path to the uploaded Excel file
        report_month: Report month in YYYY-MM format
        plant: Plant name (e.g., 'RSP', 'BSP', 'DSP', etc.)
    
    Returns:
        True if extraction successful, False otherwise
    
    Raises:
        ValueError: If plant is not supported or extraction fails
    """
    logger.info(f"Routing Excel extraction for plant: {plant}")
    
    # 1. Check if the Excel file is a Plan/Target spreadsheet
    from .excel_plan_extractor import is_plan_excel_file, extract_and_save_plan_excel
    if is_plan_excel_file(file_path):
        logger.info(f"Detected Plan/Target Excel file structure. Invoking Plan Extractor.")
        return extract_and_save_plan_excel(db, file_path, plant)
    
    # 2. Otherwise, route to the plant-specific actuals extractor
    extractor_module = PLANT_EXTRACTORS.get(plant)
    
    if not extractor_module:
        raise ValueError(
            f"Unsupported plant '{plant}' for Excel extraction. "
            f"Supported plants: {', '.join(PLANT_EXTRACTORS.keys())}"
        )
    
    try:
        # Dynamically import the plant-specific extractor
        if extractor_module == "excel_extractor_rsp":
            from .excel_extractor_rsp import extract_and_save_excel as extract_rsp
            logger.info(f"Using RSP Excel extractor for plant: {plant}")
            return extract_rsp(db, file_path, report_month)
        
    except ImportError as e:
        logger.error(f"Failed to import extractor module {extractor_module}: {e}")
        raise ValueError(f"Failed to load extractor for plant {plant}")
    except Exception as e:
        logger.error(f"Excel extraction failed for plant {plant}: {e}")
        raise

