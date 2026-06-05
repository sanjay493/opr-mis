import openpyxl
import logging
from typing import Optional
from sqlalchemy.orm import Session
from .. import models

logger = logging.getLogger("excel_extractor")

def clean_val(val) -> Optional[float]:
    if val is None or str(val).strip().lower() in ("nan", "###", "-", "#div/0!"):
        return None
    try:
        return float(val)
    except ValueError:
        return None

def extract_and_save_excel(db: Session, file_path: str, report_month: str) -> bool:
    """
    Extracts data from Excel file. Supports custom coordinate-based sheets for RSP
    (page-9 for production, page 1-8 for techno-economic).
    """
    try:
        wb = openpyxl.load_workbook(file_path, data_only=True)
        sheet_names = wb.sheetnames
        logger.info(f"Loading Excel file. Sheets found: {sheet_names}")
        
        # Validation: Verify both required sheets exist
        if "page-9" not in sheet_names or "page 1-8" not in sheet_names:
            raise ValueError(
                "Uploaded Excel file is missing the required sheets 'page-9' and/or 'page 1-8'. "
                "Please upload the correct RSP Excel report."
            )
            
        logger.info("Detected RSP special Excel report layout. Running custom RSP coordinate-based parser...")
        
        # Extract month code (e.g. "04" from "2026-04")
        month_num = report_month.split("-")[1]
        
        # Map months to column letters for page-9
        col_map_p9 = {
            "04": "B", "05": "C", "06": "D", "07": "F", "08": "G", "09": "H",
            "10": "J", "11": "K", "12": "L", "01": "N", "02": "O", "03": "P"
        }
        
        # Map months to column letters for page 1-8
        col_map_p18 = {
            "04": "W", "05": "X", "06": "Y", "07": "AA", "08": "AB", "09": "AC",
            "10": "AE", "11": "AF", "12": "AG", "01": "AI", "02": "AJ", "03": "AK"
        }
        
        col_p9 = col_map_p9.get(month_num)
        col_p18 = col_map_p18.get(month_num)
        
        if not col_p9 or not col_p18:
            raise ValueError(f"Month column mapping not found for month code '{month_num}'.")
            
        vals_extracted = 0
            
        # --- Part 1: Parse Production Data from 'page-9' ---
        sheet_p9 = wb["page-9"]
        
        # Exact cell mappings as specified by the user
        production_cells = {
            "COB#6":f"{col_p9}6",
            "COB#1-5":f"{col_p9}7",
            "Oven Pushing(nos/d)": f"{col_p9}7",
            "SP-1":f"{col_p9}9",
            "SP-2":f"{col_p9}10",
            "SP-3":f"{col_p9}11",
             "Total Sinter": f"{col_p9}12",
            "BF-1":f"{col_p9}13",
            "BF-5":f"{col_p9}14",
             "Hot Metal": f"{col_p9}15",
              "Pig Iron": f"{col_p9}16",
              "SMS-1 CCM-1": f"{col_p9}19",
              "SMS-2 CCM-1&2": f"{col_p9}20",
              "SMS-2 CCM-3": f"{col_p9}21",
              "SMS-2 CCM-4": f"{col_p9}22",
            "Total Crude Steel": f"{col_p9}24",
            "HSM-2 Total HR Coil": f"{col_p9}26",
            "HSM-2 HR Coil (Sale)": f"{col_p9}27",
            "HSM-2 HR Plate": f"{col_p9}28",
            "OPM Plate": f"{col_p9}29",
            "NPM Plate": f"{col_p9}30",
            "CRNO Coils": f"{col_p9}31",
            "ERW Pipes": f"{col_p9}32",
            "SW Pipes": f"{col_p9}33",
            "Saleable Steel": f"{col_p9}34",
            "Finished Steel": f"{col_p9}34",
        }
        
        for db_item, cell_coord in production_cells.items():
            raw_val = sheet_p9[cell_coord].value
            val = clean_val(raw_val)
            
            if val is not None:
                vals_extracted += 1
                # Convert tonnes to '000 T where appropriate (all except Oven Pushing and COB items)
                if db_item not in ("Oven Pushing(nos/d)", "COB#6", "COB#1-5"):
                    val = round(val / 1000.0, 3)
                    
            # Update database for RSP
            prod = db.query(models.PlantProduction).filter(
                models.PlantProduction.report_month == report_month,
                models.PlantProduction.plant_name == "RSP",
                models.PlantProduction.item_name == db_item
            ).first()
            
            if not prod:
                prod = models.PlantProduction(
                    report_month=report_month,
                    plant_name="RSP",
                    item_name=db_item
                )
                db.add(prod)
                
            prod.month_actual = val
            
        # --- Part 2: Parse Techno-Economic Parameters from 'page 1-8' ---
        sheet_p18 = wb["page 1-8"]
        
        # Exact cell mappings based on coordinates in 'page 1-8'
        te_cells = {
            "Coal to Hot metal ratio": (f"{col_p18}113", "AM113"),
            "Coke Rate": (f"{col_p18}104", "AM104"),  # Coke Rate SHOP
            "Nut Coke Rate": (f"{col_p18}112", "AM112"),  # Nut Coke Rate SHOP
            "CDI": (f"{col_p18}108", "AM108"),        # PCI - Shop
            "Fuel Rate": (f"{col_p18}157", "AM157"),   # SHOP Fuel Rate
            "BF Productivity": (f"{col_p18}100", "AM100"),  # Productivity - (Shop)
            "Sinter% in Burden": (f"{col_p18}124", "AM124"),    # Sinter% in Burden
            "Pellet% in Burden": (f"{col_p18}125", "AM125"),     # Pellet% in Burden.
            "Energy consumption": (f"{col_p18}340", "AM340"),     # **Energy consumption.
            "SMS-1 HM consumption per ton of crude steel": (f"{col_p18}164", "AM164"),     # SMS-1 HM consumption per ton of crude steel
            "SMS-1 Scrap consumption per ton of crude steel": (f"{col_p18}165", "AM165"),     # Scrap consumption per ton of crude steel
            "SMS-2 HM consumption per ton of crude steel": (f"{col_p18}191", "AM191"),     # HM consumption per ton of crude steel
            "SMS-2 Scrap consumption per ton of crude steel": (f"{col_p18}192", "AM192")      # HM consumption per ton of crude steel
        }
        
        unit_map = {
            "Coal to Hot metal ratio": "--",
            "Coke Rate": "kg/thm",
            "Nut Coke Rate": "kg/thm",
            "CDI": "kg/thm",
            "Fuel Rate": "kg/thm",
            "BF Productivity": "t/m3/day",
            "Sinter% in Burden": "%",
            "Pellet% in Burden": "%",
            "Energy consumption": "Gcal/tcs",
            "SMS-1 HM consumption per ton of crude steel": "kg/tcs",
            "SMS-1 Scrap consumption per ton of crude steel": "kg/tcs",
            "SMS-2 HM consumption per ton of crude steel": "kg/tcs",
            "SMS-2 Scrap consumption per ton of crude steel": "kg/tcs",
        }
        
        for param, (month_cell, ytd_cell) in te_cells.items():
            raw_month_val = sheet_p18[month_cell].value
            month_val = clean_val(raw_month_val)
            
            raw_ytd_val = sheet_p18[ytd_cell].value
            ytd_val = clean_val(raw_ytd_val)
            
            if month_val is not None or ytd_val is not None:
                vals_extracted += 1
                
            unit = unit_map.get(param, "")
            
            # Update database for RSP
            te_param = db.query(models.TechnoEconomicParameter).filter(
                models.TechnoEconomicParameter.report_month == report_month,
                models.TechnoEconomicParameter.plant_name == "RSP",
                models.TechnoEconomicParameter.parameter_name == param
            ).first()
            
            if not te_param:
                te_param = models.TechnoEconomicParameter(
                    report_month=report_month,
                    plant_name="RSP",
                    parameter_name=param,
                    unit=unit
                )
                db.add(te_param)
                
            te_param.unit = unit
            te_param.month_actual = month_val
            te_param.ytd_actual = ytd_val
            
        # Validation: Verify that we extracted some numeric values
        if vals_extracted == 0:
            raise ValueError(
                "No numeric data could be extracted from the expected cell locations in "
                "sheets 'page-9' and 'page 1-8'. Please verify the contents of the Excel file."
            )
            
        db.commit()
        logger.info(f"Custom coordinate RSP Excel parsing completed successfully for month {report_month}!")
        return True
            
    except ValueError as ve:
        db.rollback()
        logger.error(f"Validation error parsing Excel file: {ve}")
        raise ve
    except Exception as e:
        db.rollback()
        logger.error(f"Error parsing Excel file: {e}")
        return False
