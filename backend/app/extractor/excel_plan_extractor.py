import logging
import re
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
import openpyxl
from .. import models

logger = logging.getLogger("excel_plan_extractor")

def clean_val(val) -> Optional[float]:
    """
    Cleans cell value and returns a float, or None if invalid/empty.
    """
    if val is None or str(val).strip().lower() in ("nan", "###", "-", "#div/0!", "none", ""):
        return None
    try:
        return float(val)
    except ValueError:
        return None

def parse_month_header(val) -> Optional[str]:
    """
    Parses column header to YYYY-MM format.
    Supports datetime objects, ISO strings, and standard month-year abbreviations like Apr-26.
    """
    if isinstance(val, datetime):
        return val.strftime("%Y-%m")
        
    val_str = str(val).strip()
    if not val_str:
        return None
        
    # Pattern 1: YYYY-MM-DD
    match_ymd = re.match(r"^(\d{4})-(\d{2})-\d{2}", val_str)
    if match_ymd:
        return f"{match_ymd.group(1)}-{match_ymd.group(2)}"
        
    # Pattern 2: YYYY-MM
    match_ym = re.match(r"^(\d{4})-(\d{2})$", val_str)
    if match_ym:
        return val_str

    # Pattern 3: Month-Year (e.g. Apr-26, April-2026, Apr 26)
    month_names = {
        "jan": "01", "feb": "02", "mar": "03", "apr": "04", "may": "05", "jun": "06",
        "jul": "07", "aug": "08", "sep": "09", "oct": "10", "nov": "11", "dec": "12",
        "january": "01", "february": "02", "march": "03", "april": "04", "june": "06",
        "july": "07", "august": "08", "september": "09", "october": "10", "november": "11", "december": "12"
    }
    
    match = re.search(r"([a-zA-Z]+)\s*[-/\s]\s*(\d{2,4})", val_str)
    if match:
        m_name = match.group(1).lower()
        year_str = match.group(2)
        
        m_num = month_names.get(m_name)
        if m_num:
            if len(year_str) == 2:
                # Default to 20xx for two digit years
                year_str = f"20{year_str}"
            return f"{year_str}-{m_num}"
            
    return None

def is_plan_excel_file(file_path: str) -> bool:
    """
    Analyzes an Excel workbook to check if it has the plan/target schema
    (headers containing 'Plant' and 'ITEM').
    """
    try:
        wb = openpyxl.load_workbook(file_path, read_only=True)
        for name in wb.sheetnames:
            ws = wb[name]
            first_row = next(ws.iter_rows(values_only=True), None)
            if not first_row:
                continue
            first_row_lower = [str(x).strip().lower() if x is not None else "" for x in first_row]
            if "plant" in first_row_lower and "item" in first_row_lower:
                return True
    except Exception as e:
        logger.error(f"Error checking if file is plan excel: {e}")
    return False

def extract_and_save_plan_excel(db: Session, file_path: str, selected_plant: str) -> bool:
    """
    Extracts month-wise production targets/plans from a plan Excel file
    and upserts them into plant_production_targets.
    """
    try:
        wb = openpyxl.load_workbook(file_path, data_only=True)
        parsed_any = False

        # Valid plants in the MIS system
        valid_plants = {"BSP", "DSP", "RSP", "BSL", "ISP", "SAIL", "ASP", "SSP", "VISL"}

        # Mapping items to expected DB target item names
        ITEM_MAPPING = {
            "Oven Pushing(nos/d)": ["Oven Pushing(nos/d)"],
            "Total Sinter": ["Sinter (Tot)"],
            "Sinter (Tot)": ["Sinter (Tot)"],
            "Hot Metal": ["Hot Metal"],
            "Total Crude Steel": ["Crude Steel(Tot)"],
            "Crude Steel(Tot)": ["Crude Steel(Tot)"],
            "Saleable Steel": ["Saleable Steel", "Finished Steel"],
            "Finished Steel": ["Finished Steel"],
            "Pig Iron": ["Pig Iron"],
        }

        for name in wb.sheetnames:
            ws = wb[name]
            rows_iter = ws.iter_rows(values_only=True)
            headers = next(rows_iter, None)
            if not headers:
                continue

            headers_lower = [str(h).strip().lower() if h is not None else "" for h in headers]
            if "plant" not in headers_lower or "item" not in headers_lower:
                continue

            plant_idx = headers_lower.index("plant")
            item_idx = headers_lower.index("item")

            # Match header columns to month strings (YYYY-MM)
            col_month_map = {}
            for idx, header in enumerate(headers):
                if idx == plant_idx or idx == item_idx or header is None:
                    continue
                month_str = parse_month_header(header)
                if month_str:
                    col_month_map[idx] = month_str

            if not col_month_map:
                continue

            # Process all data rows
            for row in rows_iter:
                if not row or len(row) <= max(plant_idx, item_idx):
                    continue

                plant_val = row[plant_idx]
                item_val = row[item_idx]
                if not plant_val or not item_val:
                    continue

                plant_name = str(plant_val).strip().upper()
                # Ensure the plant in row is valid in our system
                if plant_name not in valid_plants:
                    continue

                item_name = str(item_val).strip()
                db_item_names = ITEM_MAPPING.get(item_name, [item_name])

                for col_idx, month_str in col_month_map.items():
                    if col_idx >= len(row):
                        continue
                    val = row[col_idx]
                    plan_val = clean_val(val)

                    for db_item in db_item_names:
                        # Upsert target record
                        target_rec = db.query(models.PlantProductionTarget).filter(
                            models.PlantProductionTarget.report_month == month_str,
                            models.PlantProductionTarget.plant_name == plant_name,
                            models.PlantProductionTarget.item_name == db_item
                        ).first()

                        if not target_rec:
                            target_rec = models.PlantProductionTarget(
                                report_month=month_str,
                                plant_name=plant_name,
                                item_name=db_item
                            )
                            db.add(target_rec)

                        target_rec.month_plan = plan_val
                        parsed_any = True

        if parsed_any:
            db.commit()
            logger.info("Plan target Excel parsing completed successfully!")
            return True
            
        return False

    except Exception as e:
        db.rollback()
        logger.error(f"Error parsing plan target Excel file: {e}")
        return False
