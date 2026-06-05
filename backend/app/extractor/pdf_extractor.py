import pypdf
import re
import logging
from typing import Optional
from sqlalchemy.orm import Session
from .. import models

logger = logging.getLogger("pdf_extractor")

def clean_value(val: str) -> Optional[float]:
    val = val.strip()
    if val in ("###", "-", "#DIV/0!", "", "#####", "####"):
        return None
    try:
        # Remove commas if any
        val = val.replace(",", "")
        return float(val)
    except ValueError:
        return None

def extract_omi_page_4_pdf(text: str, db: Session, report_month: str) -> bool:
    import re
    try:
        items_plants = [
            ("Oven Pushing(nos/d)", ["BSP", "DSP", "RSP", "BSL", "ISP"]),
            ("Sinter (Tot)", ["BSP", "DSP", "RSP", "BSL", "ISP"]),
            ("Hot Metal", ["BSP", "DSP", "RSP", "BSL", "ISP", "VISL"]),
            ("Crude Steel(Tot)", ["BSP", "DSP", "RSP", "BSL", "ISP", "ASP", "SSP", "VISL"]),
            ("Saleable Steel", ["BSP", "DSP", "RSP", "BSL", "ISP", "ASP", "SSP", "VISL"]),
            ("Pig Iron", ["BSP", "DSP", "RSP", "BSL", "ISP", "VISL"]),
            ("Finished Steel", ["BSP", "DSP", "RSP", "BSL", "ISP", "ASP", "SSP", "VISL"])
        ]
        
        # Regex to match a plant name and its 13 values
        val_pattern = r"((?!(?:BSP|DSP|RSP|BSL|ISP|ASP|SSP|VISL|SAIL))\S+)"
        regex = re.compile(
            r"(BSP|DSP|RSP|BSL|ISP|ASP|SSP|VISL)\s*" + r"\s+".join([val_pattern] * 13)
        )
        
        # Delete existing data for report_month
        db.query(models.PlantProduction).filter(
            models.PlantProduction.report_month == report_month
        ).delete()
        
        # Delete existing targets for the fiscal year of report_month
        try:
            year, month = map(int, report_month.split("-"))
        except ValueError:
            return False
            
        if month >= 4:
            months_to_clear = [f"{year}-{m:02d}" for m in range(4, 13)] + [f"{year+1}-{m:02d}" for m in range(1, 4)]
        else:
            months_to_clear = [f"{year-1}-{m:02d}" for m in range(4, 13)] + [f"{year}-{m:02d}" for m in range(1, 4)]
            
        db.query(models.PlantProductionTarget).filter(
            models.PlantProductionTarget.report_month.in_(months_to_clear)
        ).delete()
        db.commit()

        # Split concatenated plant names (e.g. '4DSP' -> '4 DSP')
        for plant in ["BSP", "DSP", "RSP", "BSL", "ISP", "ASP", "SSP", "VISL", "SAIL"]:
            text = re.sub(rf"([-\d]){plant}", rf"\1 {plant}", text)

        item_idx = 0
        plant_idx = 0
        
        matches = list(regex.finditer(text))
        for match in matches:
            plant = match.group(1)
            while item_idx < len(items_plants):
                item_name, plants = items_plants[item_idx]
                if plant_idx < len(plants) and plants[plant_idx] == plant:
                    # Extract 13 values
                    groups = match.groups()
                    values = [clean_value(v) for v in groups[1:]]
                    
                    annual_tgt = values[0]
                    month_tgt = values[1]
                    m_act = values[2]
                    m_cply = values[5]
                    m_gr = values[6]
                    ytd_tgt = values[7]
                    y_act = values[8]
                    y_cply = values[11]
                    y_gr = values[12]
                    
                    # Save to plant_productions
                    prod = models.PlantProduction(
                        report_month=report_month,
                        plant_name=plant,
                        item_name=item_name,
                        month_actual=m_act,
                        month_cply=m_cply,
                        month_growth=m_gr,
                        ytd_actual=y_act,
                        ytd_cply=y_cply,
                        ytd_growth=y_gr
                    )
                    db.add(prod)
                    
                    # Save to plant_production_targets
                    # Selected Month
                    t_curr = models.PlantProductionTarget(
                        report_month=report_month,
                        plant_name=plant,
                        item_name=item_name,
                        month_plan=month_tgt
                    )
                    db.add(t_curr)
                    
                    # Apr to Oct
                    if ytd_tgt is not None and month_tgt is not None:
                        val_prev = round((ytd_tgt - month_tgt) / 7.0, 3)
                        # Get correct start year
                        start_year = year if month >= 4 else year - 1
                        for m in range(4, 11):
                            t_prev = models.PlantProductionTarget(
                                report_month=f"{start_year}-{m:02d}",
                                plant_name=plant,
                                item_name=item_name,
                                month_plan=val_prev
                            )
                            db.add(t_prev)
                            
                    # Dec to Mar
                    if annual_tgt is not None and ytd_tgt is not None:
                        val_next = round((annual_tgt - ytd_tgt) / 4.0, 3)
                        start_year = year if month >= 4 else year - 1
                        for m in [12, 1, 2, 3]:
                            y_str = str(start_year) if m == 12 else str(start_year + 1)
                            t_next = models.PlantProductionTarget(
                                report_month=f"{y_str}-{m:02d}",
                                plant_name=plant,
                                item_name=item_name,
                                month_plan=val_next
                            )
                            db.add(t_next)
                            
                    plant_idx += 1
                    if plant_idx >= len(plants):
                        plant_idx = 0
                        item_idx += 1
                    break
                else:
                    plant_idx += 1
                    if plant_idx >= len(plants):
                        plant_idx = 0
                        item_idx += 1
                        
        db.commit()
        return True
    except Exception as e:
        db.rollback()
        logger.error(f"Error parsing Page 4 PDF: {e}")
        return False

def extract_and_save_pdf(db: Session, file_path: str, report_month: str) -> bool:
    """
    Extracts data from the OMI PDF report and stores it in the database.
    report_month format: YYYY-MM
    """
    try:
        reader = pypdf.PdfReader(file_path)
        
        # --- Check if the PDF has the OMI Page 4 Production Performance table ---
        for page in reader.pages:
            text = page.extract_text()
            if "Production Performance" in text and "BSP" in text:
                logger.info("Found Production Performance table. Parsing Page 4 layout...")
                return extract_omi_page_4_pdf(text, db, report_month)
        
        # --- 1. Extract SAIL Summary (Page 3 - 0-indexed page 2) ---
        page3_text = reader.pages[2].extract_text()
        
        # Clean text line breaks inside key phrases
        page3_clean = re.sub(r"\s+", " ", page3_text)
        
        # Extract SAIL overall production summary
        prod_items = {
            "Hot Metal": "Hot Metal",
            "Crude Steel": "Crude Steel",
            "Saleable Steel": "Saleable Steel",
            "Finished Steel": "Finished Steel"
        }
        
        for display_name, regex_name in prod_items.items():
            pattern = re.escape(regex_name) + r"\*?\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(-?\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(-?\d+)"
            match = re.search(pattern, page3_clean)
            if match:
                groups = match.groups()
                # Create or update ProductionSummary
                summary = db.query(models.ProductionSummary).filter(
                    models.ProductionSummary.report_month == report_month,
                    models.ProductionSummary.item_name == display_name
                ).first()
                
                if not summary:
                    summary = models.ProductionSummary(
                        report_month=report_month,
                        item_name=display_name
                    )
                    db.add(summary)
                
                summary.month_app = clean_value(groups[0])
                summary.month_actual = clean_value(groups[1])
                summary.month_fulfillment = clean_value(groups[2])
                summary.month_cply = clean_value(groups[3])
                summary.month_growth = clean_value(groups[4])
                summary.ytd_app = clean_value(groups[5])
                summary.ytd_actual = clean_value(groups[6])
                summary.ytd_fulfillment = clean_value(groups[7])
                summary.ytd_cply = clean_value(groups[8])
                summary.ytd_growth = clean_value(groups[9])
                
        # Extract Techno-Economic parameters
        te_items = [
            ("Coke Rate", "kg/thm"),
            ("CDI", "kg/thm"),
            ("Fuel Rate", "kg/thm"),
            ("BF Productivity", "t/m3/day"),
            ("S.E.C.", "Gcal/tcs")
        ]
        
        for param, unit in te_items:
            # We construct a flexible pattern because of layout line breaks (like BF Produ\nctivity)
            # and potential variations. Let's do fuzzy lookup on normalized page3 text.
            param_regex = re.escape(param).replace(r"\ ", r"\s+").replace(r"Produ\ctivity", r"Produ\s*ctivity")
            unit_regex = re.escape(unit)
            pattern = param_regex + r"\s+" + unit_regex + r"\s+(\d+\.?\d*)\s+(\d+\.?\d*)\s+(\d+\.?\d*)\s+(\d+\.?\d*)\s+(\d+\.?\d*)"
            
            match = re.search(pattern, page3_clean)
            if not match:
                # Fallback fuzzy pattern without unit
                pattern_fuzzy = param_regex + r"\s+.*?\s+(\d+\.?\d*)\s+(\d+\.?\d*)\s+(\d+\.?\d*)\s+(\d+\.?\d*)\s+(\d+\.?\d*)"
                match = re.search(pattern_fuzzy, page3_clean)
                
            if match:
                groups = match.groups()
                # Create or update TechnoEconomicParameter
                te_param = db.query(models.TechnoEconomicParameter).filter(
                    models.TechnoEconomicParameter.report_month == report_month,
                    models.TechnoEconomicParameter.plant_name == "SAIL",
                    models.TechnoEconomicParameter.parameter_name == param
                ).first()
                
                if not te_param:
                    te_param = models.TechnoEconomicParameter(
                        report_month=report_month,
                        plant_name="SAIL",
                        parameter_name=param,
                        unit=unit
                    )
                    db.add(te_param)
                
                te_param.target = clean_value(groups[0])
                te_param.month_actual = clean_value(groups[1])
                te_param.month_cply = clean_value(groups[2])
                te_param.ytd_actual = clean_value(groups[3])
                te_param.ytd_cply = clean_value(groups[4])
                
        # --- 2. Extract Plant-Wise Production Details (Page 5-6 - 0-indexed pages 4 & 5) ---
        pages_to_parse = [4, 5]
        plants = ["SAIL", "BSP", "DSP", "RSP", "BSL", "ISP", "ASP", "SSP", "VISP"]
        value_pattern = r"(-?\d+\.?\d*|###|-|#DIV/0!)"
        row_regex = re.compile(
            r"^(.*?)\s+" + r"\s+".join([value_pattern] * 11) + r"\s*$"
        )
        
        current_plant = "SAIL"
        
        for page_idx in pages_to_parse:
            if page_idx >= len(reader.pages):
                continue
                
            text = reader.pages[page_idx].extract_text()
            
            # Normalize common split strings in pypdf extraction
            text = text.replace("Semi-f\ninished steel", "Semi-finished steel")
            text = text.replace("Semi-f\nished steel", "Semi-finished steel")
            text = text.replace("HR Coils\nrolling (Tot)", "HR Coils rolling (Tot)")
            text = text.replace("Crude\nSteel (Total)", "Crude Steel (Total)")
            text = text.replace("Crude Steel\n(Tot)", "Crude Steel (Tot)")
            text = text.replace("Saleable\nSteel", "Saleable Steel")
            text = text.replace("Finished\nSteel", "Finished Steel")
            
            lines = text.split("\n")
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Check for plant prefix
                for plant in plants:
                    if line.startswith(plant + " "):
                        current_plant = plant
                        line_for_match = line[len(plant):].strip()
                        break
                else:
                    line_for_match = line
                
                match = row_regex.match(line_for_match)
                if match:
                    item_name = match.group(1).strip()
                    groups = match.groups()
                    values = [clean_value(v) for v in groups[1:]]
                    
                    # Create or update PlantProduction
                    prod = db.query(models.PlantProduction).filter(
                        models.PlantProduction.report_month == report_month,
                        models.PlantProduction.plant_name == current_plant,
                        models.PlantProduction.item_name == item_name
                    ).first()
                    
                    if not prod:
                        prod = models.PlantProduction(
                            report_month=report_month,
                            plant_name=current_plant,
                            item_name=item_name
                        )
                        db.add(prod)
                        
                    prod.month_plan = values[0]
                    prod.month_actual = values[1]
                    prod.month_fulfillment = values[2]
                    prod.month_cply = values[3]
                    prod.month_growth = values[4]
                    prod.ytd_plan = values[5]
                    prod.ytd_actual = values[6]
                    prod.ytd_fulfillment = values[7]
                    prod.ytd_cply = values[8]
                    prod.ytd_growth = values[9]
                    # Index 10 is the ytd growth w.r.t CPLY or target, which we can ignore or map as ytd_growth
                    
        db.commit()
        logger.info(f"Successfully processed PDF report for {report_month}")
        return True
    except Exception as e:
        db.rollback()
        logger.error(f"Error parsing PDF report: {e}")
        return False
