from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from .. import models, schemas, auth

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/months", response_model=List[str], dependencies=[Depends(auth.require_viewer)])
def get_available_months(db: Session = Depends(get_db)):
    # Find unique report months from plant production table
    months_query = db.query(models.PlantProduction.report_month).distinct().all()
    # Also look in production summaries in case they are populated separately
    summary_months = db.query(models.ProductionSummary.report_month).distinct().all()
    
    unique_months = sorted(list(set([m[0] for m in months_query if m[0]] + [m[0] for m in summary_months if m[0]])), reverse=True)
    return unique_months

@router.get("/summary/{month}", response_model=List[schemas.ProductionSummaryResponse], dependencies=[Depends(auth.require_viewer)])
def get_production_summary(month: str, db: Session = Depends(get_db)):
    # Validate format YYYY-MM
    if not isinstance(month, str) or len(month) != 7 or month[4] != '-':
        raise HTTPException(status_code=400, detail="Invalid month format. Expected YYYY-MM")
        
    summaries = db.query(models.ProductionSummary).filter(
        models.ProductionSummary.report_month == month
    ).all()
    return summaries

@router.get("/plants/{month}", response_model=List[schemas.PlantProductionResponse], dependencies=[Depends(auth.require_viewer)])
def get_plant_production(
    month: str, 
    plant: Optional[str] = Query(None, description="Filter by plant name, e.g., BSP, DSP"),
    db: Session = Depends(get_db)
):
    if not isinstance(month, str) or len(month) != 7 or month[4] != '-':
        raise HTTPException(status_code=400, detail="Invalid month format. Expected YYYY-MM")
        
    query = db.query(models.PlantProduction).filter(models.PlantProduction.report_month == month)
    
    if plant:
        query = query.filter(models.PlantProduction.plant_name == plant.upper())
        
    results = query.all()
    return results

@router.get("/techno-economic/{month}", response_model=List[schemas.TechnoEconomicParameterResponse], dependencies=[Depends(auth.require_viewer)])
def get_techno_economic_parameters(
    month: str,
    plant: Optional[str] = Query(None, description="Filter by plant name"),
    db: Session = Depends(get_db)
):
    if not isinstance(month, str) or len(month) != 7 or month[4] != '-':
        raise HTTPException(status_code=400, detail="Invalid month format. Expected YYYY-MM")
        
    query = db.query(models.TechnoEconomicParameter).filter(models.TechnoEconomicParameter.report_month == month)
    
    if plant:
        query = query.filter(models.TechnoEconomicParameter.plant_name == plant.upper())
        
    results = query.all()
    return results

@router.get("/omi-page-4/{month}", dependencies=[Depends(auth.require_viewer)])
def get_omi_page_4(month: str, db: Session = Depends(get_db)):
    if not isinstance(month, str) or len(month) != 7 or month[4] != '-':
        raise HTTPException(status_code=400, detail="Invalid month format. Expected YYYY-MM")
        
    try:
        yr, mn = map(int, month.split("-"))
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid month format")
        
    # Calculate financial year month boundaries
    if mn >= 4:
        ytd_months = [f"{yr}-{m:02d}" for m in range(4, mn + 1)]
        annual_months = [f"{yr}-{m:02d}" for m in range(4, 13)] + [f"{yr+1}-{m:02d}" for m in range(1, 4)]
        ytd_cply_months = [f"{yr-1}-{m:02d}" for m in range(4, mn + 1)]
    else:
        ytd_months = [f"{yr-1}-{m:02d}" for m in range(4, 13)] + [f"{yr}-{m:02d}" for m in range(1, mn + 1)]
        annual_months = [f"{yr-1}-{m:02d}" for m in range(4, 13)] + [f"{yr}-{m:02d}" for m in range(1, 4)]
        ytd_cply_months = [f"{yr-2}-{m:02d}" for m in range(4, 13)] + [f"{yr-1}-{m:02d}" for m in range(1, mn + 1)]
        
    last_year_month = f"{yr-1}-{mn:02d}"

    # Fetch targets
    targets = db.query(models.PlantProductionTarget).filter(
        models.PlantProductionTarget.report_month.in_(annual_months)
    ).all()
    
    # Fetch actuals for current year YTD and last year YTD
    all_actual_months = list(set(ytd_months + ytd_cply_months))
    actuals = db.query(models.PlantProduction).filter(
        models.PlantProduction.report_month.in_(all_actual_months)
    ).all()
    
    from collections import defaultdict
    targets_map = defaultdict(list)
    for t in targets:
        targets_map[(t.item_name, t.plant_name)].append(t)
        
    actuals_map = {}
    for a in actuals:
        actuals_map[(a.item_name, a.plant_name, a.report_month)] = a
        
    items_def = [
        {"db_name": "Oven Pushing(nos/d)", "display_name": "OVEN PUSHING (Nos./day)", "plants": ["BSP", "DSP", "RSP", "BSL", "ISP"], "has_subplants": False, "subplants": []},
        {"db_name": "Sinter (Tot)", "display_name": "SINTER", "plants": ["BSP", "DSP", "RSP", "BSL", "ISP"], "has_subplants": False, "subplants": []},
        {"db_name": "Hot Metal", "display_name": "HOT METAL", "plants": ["BSP", "DSP", "RSP", "BSL", "ISP"], "has_subplants": True, "subplants": ["VISL"]},
        {"db_name": "Crude Steel(Tot)", "display_name": "CRUDE STEEL", "plants": ["BSP", "DSP", "RSP", "BSL", "ISP"], "has_subplants": True, "subplants": ["ASP", "SSP", "VISL"]},
        {"db_name": "Saleable Steel", "display_name": "SALEABLE STEEL", "plants": ["BSP", "DSP", "RSP", "BSL", "ISP"], "has_subplants": True, "subplants": ["ASP", "SSP", "VISL"]},
        {"db_name": "Pig Iron", "display_name": "PIG IRON", "plants": ["BSP", "DSP", "RSP", "BSL", "ISP"], "has_subplants": True, "subplants": ["VISL"]},
        {"db_name": "Finished Steel", "display_name": "Finished Steel", "plants": ["BSP", "DSP", "RSP", "BSL", "ISP"], "has_subplants": True, "subplants": ["ASP", "SSP", "VISL"]}
    ]
    
    def make_row(plant_name, item_db_name, actual_obj, target_list):
        month_plan = None
        for t in target_list:
            if t.report_month == month:
                month_plan = t.month_plan
                break
                
        ytd_plan = sum(t.month_plan for t in target_list if t.report_month in ytd_months and t.month_plan is not None)
        if not any(t.month_plan is not None for t in target_list if t.report_month in ytd_months):
            ytd_plan = None
            
        annual_plan = sum(t.month_plan for t in target_list if t.report_month in annual_months and t.month_plan is not None)
        if not any(t.month_plan is not None for t in target_list if t.report_month in annual_months):
            annual_plan = None
            
        month_actual = actual_obj.month_actual if actual_obj else None
        
        # 1. month_cply (from previous year same month)
        cply_obj = actuals_map.get((item_db_name, plant_name, last_year_month))
        month_cply = cply_obj.month_actual if cply_obj else None
        
        # 2. month_growth (percentage)
        month_growth = None
        if month_actual is not None and month_cply:
            month_growth = round((month_actual - month_cply) / month_cply * 100, 1)
            
        # 3. ytd_actual (sum of month_actual for ytd_months)
        ytd_actual_vals = [
            actuals_map.get((item_db_name, plant_name, m)).month_actual
            for m in ytd_months
            if actuals_map.get((item_db_name, plant_name, m)) is not None
        ]
        ytd_actual_vals = [v for v in ytd_actual_vals if v is not None]
        ytd_actual = sum(ytd_actual_vals) if ytd_actual_vals else None
        
        # 4. ytd_cply (sum of month_actual for ytd_cply_months)
        ytd_cply_vals = [
            actuals_map.get((item_db_name, plant_name, m)).month_actual
            for m in ytd_cply_months
            if actuals_map.get((item_db_name, plant_name, m)) is not None
        ]
        ytd_cply_vals = [v for v in ytd_cply_vals if v is not None]
        ytd_cply = sum(ytd_cply_vals) if ytd_cply_vals else None
        
        # 5. ytd_growth (percentage)
        ytd_growth = None
        if ytd_actual is not None and ytd_cply:
            ytd_growth = round((ytd_actual - ytd_cply) / ytd_cply * 100, 1)
            
        month_variance = (month_actual - month_plan) if (month_actual is not None and month_plan is not None) else None
        month_fulfillment = (month_actual / month_plan * 100) if (month_actual is not None and month_plan) else None
        if month_fulfillment is not None:
            month_fulfillment = round(month_fulfillment, 1)
        if month_variance is not None:
            month_variance = round(month_variance, 3)
            
        ytd_variance = (ytd_actual - ytd_plan) if (ytd_actual is not None and ytd_plan is not None) else None
        ytd_fulfillment = (ytd_actual / ytd_plan * 100) if (ytd_actual is not None and ytd_plan) else None
        if ytd_fulfillment is not None:
            ytd_fulfillment = round(ytd_fulfillment, 1)
        if ytd_variance is not None:
            ytd_variance = round(ytd_variance, 3)
            
        return {
            "plant_name": plant_name,
            "annual_plan": annual_plan,
            "month_plan": month_plan,
            "month_actual": month_actual,
            "month_variance": month_variance,
            "month_fulfillment": month_fulfillment,
            "month_cply": month_cply,
            "month_growth": month_growth,
            "ytd_plan": ytd_plan,
            "ytd_actual": ytd_actual,
            "ytd_variance": ytd_variance,
            "ytd_fulfillment": ytd_fulfillment,
            "ytd_cply": ytd_cply,
            "ytd_growth": ytd_growth
        }
        
    def sum_rows(label, rows_list):
        keys_to_sum = ["annual_plan", "month_plan", "month_actual", "month_cply", "ytd_plan", "ytd_actual", "ytd_cply"]
        sums = {k: 0.0 for k in keys_to_sum}
        has_values = {k: False for k in keys_to_sum}
        
        for r in rows_list:
            for k in keys_to_sum:
                if r[k] is not None:
                    sums[k] += r[k]
                    has_values[k] = True
                    
        result = {"plant_name": label}
        for k in keys_to_sum:
            result[k] = round(sums[k], 3) if has_values[k] else None
            
        # Monthly computed metrics
        if result["month_actual"] is not None and result["month_plan"] is not None:
            result["month_variance"] = round(result["month_actual"] - result["month_plan"], 3)
            result["month_fulfillment"] = round((result["month_actual"] / result["month_plan"] * 100), 1) if result["month_plan"] else None
        else:
            result["month_variance"] = None
            result["month_fulfillment"] = None
            
        if result["month_actual"] is not None and result["month_cply"] is not None:
            diff = result["month_actual"] - result["month_cply"]
            result["month_growth"] = round((diff / result["month_cply"] * 100), 1) if result["month_cply"] else None
        else:
            result["month_growth"] = None
            
        # YTD computed metrics
        if result["ytd_actual"] is not None and result["ytd_plan"] is not None:
            result["ytd_variance"] = round(result["ytd_actual"] - result["ytd_plan"], 3)
            result["ytd_fulfillment"] = round((result["ytd_actual"] / result["ytd_plan"] * 100), 1) if result["ytd_plan"] else None
        else:
            result["ytd_variance"] = None
            result["ytd_fulfillment"] = None
            
        if result["ytd_actual"] is not None and result["ytd_cply"] is not None:
            diff = result["ytd_actual"] - result["ytd_cply"]
            result["ytd_growth"] = round((diff / result["ytd_cply"] * 100), 1) if result["ytd_cply"] else None
        else:
            result["ytd_growth"] = None
            
        return result
        
    items_output = []
    for item in items_def:
        db_name = item["db_name"]
        disp_name = item["display_name"]
        
        # 1. Main integrated plants
        plant_rows = []
        for p in item["plants"]:
            p_actual = actuals_map.get((db_name, p, month))
            p_targets = targets_map.get((db_name, p), [])
            plant_rows.append(make_row(p, db_name, p_actual, p_targets))
            
        # 2. Alloy/Sub-plants
        subplant_rows = []
        for sp in item["subplants"]:
            sp_actual = actuals_map.get((db_name, sp, month))
            sp_targets = targets_map.get((db_name, sp), [])
            subplant_rows.append(make_row(sp, db_name, sp_actual, sp_targets))
            
        # 3. Dynamic sums
        if item["has_subplants"]:
            five_plants_row = sum_rows("5 Plants", plant_rows)
            # SAIL is 5 Plants + subplants
            sail_row = sum_rows("SAIL", [five_plants_row] + subplant_rows)
            
            # Combine final rows
            all_rows = plant_rows + [five_plants_row] + subplant_rows + [sail_row]
        else:
            sail_row = sum_rows("SAIL", plant_rows)
            all_rows = plant_rows + [sail_row]
            
        items_output.append({
            "db_name": db_name,
            "display_name": disp_name,
            "plants": all_rows
        })
        
    return {
        "report_month": month,
        "items": items_output
    }

@router.get("/omi-page-4/{month}/excel", dependencies=[Depends(auth.require_viewer)])
def export_omi_page_4_excel(month: str, db: Session = Depends(get_db)):
    import io
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    from fastapi.responses import StreamingResponse
    
    data = get_omi_page_4(month, db)
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Production Perf {month}"
    
    # Grid lines visible
    ws.views.sheetView[0].showGridLines = True
    
    # Typography & Palettes
    font_title = Font(name="Calibri", size=14, bold=True, color="1E3A8A")
    font_subtitle = Font(name="Calibri", size=10, italic=True, color="475569")
    font_header = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    font_data = Font(name="Calibri", size=10)
    font_total = Font(name="Calibri", size=10, bold=True)
    
    fill_header = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
    fill_sub_header = PatternFill(start_color="3B82F6", end_color="3B82F6", fill_type="solid")
    fill_total = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    fill_sail = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
    
    border_thin = Border(
        left=Side(style='thin', color='CBD5E1'),
        right=Side(style='thin', color='CBD5E1'),
        top=Side(style='thin', color='CBD5E1'),
        bottom=Side(style='thin', color='CBD5E1')
    )
    border_total = Border(
        top=Side(style='thin', color='1E3A8A'),
        bottom=Side(style='double', color='1E3A8A')
    )
    
    # Title Block
    ws.cell(row=1, column=1, value=f"SAIL: Production Performance during {month}").font = font_title
    ws.cell(row=2, column=1, value="Unit: '000 T (except Oven Pushing in Nos./day)").font = font_subtitle
    
    headers_r4 = [
        "Items", "Plant", "APP 2025-26", 
        f"Month: {month}", "", "", "", "", "",
        "YTD Performance", "", "", "", "", ""
    ]
    headers_r5 = [
        "", "", "",
        "APP", "Actual", "Var", "% Ful.", "CPLY", "% Gr.",
        "APP", "Actual", "Var", "% Ful.", "CPLY", "% Gr."
    ]
    
    ws.append([]) # row 3 empty
    ws.append(headers_r4) # row 4
    ws.append(headers_r5) # row 5
    
    ws.merge_cells("A4:A5")
    ws.merge_cells("B4:B5")
    ws.merge_cells("C4:C5")
    ws.merge_cells("D4:I4")
    ws.merge_cells("J4:O4")
    
    for r in [4, 5]:
        for c in range(1, 16):
            cell = ws.cell(row=r, column=c)
            cell.font = font_header
            cell.fill = fill_header if r == 4 else fill_sub_header
            cell.alignment = Alignment(horizontal="center", vertical="center")
            
    curr_row = 6
    for item in data["items"]:
        item_name = item["display_name"]
        num_rows = len(item["plants"])
        
        # Merge item cells
        ws.merge_cells(start_row=curr_row, start_column=1, end_row=curr_row + num_rows - 1, end_column=1)
        ws.cell(row=curr_row, column=1, value=item_name).font = font_total
        ws.cell(row=curr_row, column=1).alignment = Alignment(vertical="center", horizontal="center", wrap_text=True)
        
        # Format left border for the merged cell block
        for r_offset in range(num_rows):
            ws.cell(row=curr_row + r_offset, column=1).border = Border(left=Side(style='thin', color='CBD5E1'))
            
        for plant_data in item["plants"]:
            p_name = plant_data["plant_name"]
            is_total = p_name in ("5 Plants", "SAIL")
            
            row_vals = [
                "", # item_name merged
                p_name,
                plant_data["annual_plan"],
                plant_data["month_plan"],
                plant_data["month_actual"],
                plant_data["month_variance"],
                plant_data["month_fulfillment"],
                plant_data["month_cply"],
                plant_data["month_growth"],
                plant_data["ytd_plan"],
                plant_data["ytd_actual"],
                plant_data["ytd_variance"],
                plant_data["ytd_fulfillment"],
                plant_data["ytd_cply"],
                plant_data["ytd_growth"]
            ]
            
            for col_idx, val in enumerate(row_vals, 1):
                if col_idx == 1:
                    continue
                cell = ws.cell(row=curr_row, column=col_idx, value=val)
                
                if is_total:
                    cell.font = font_total
                    cell.fill = fill_sail if p_name == "SAIL" else fill_total
                    cell.border = border_total
                else:
                    cell.font = font_data
                    cell.border = border_thin
                    
                if col_idx == 2:
                    cell.alignment = Alignment(horizontal="left")
                else:
                    cell.alignment = Alignment(horizontal="right")
                    if val is not None and isinstance(val, (int, float)):
                        if col_idx in (7, 13, 9, 15):
                            cell.number_format = '0.0"%"'
                        else:
                            cell.number_format = '#,##0.0' if isinstance(val, float) and (val % 1 != 0) else '#,##0'
                            
            curr_row += 1
            
    # Auto column widths
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.coordinate in ws.merged_cells:
                continue
            if cell.value is not None:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max(max_len + 3, 10)
        
    ws.column_dimensions["A"].width = 24
    
    file_stream = io.BytesIO()
    wb.save(file_stream)
    file_stream.seek(0)
    
    return StreamingResponse(
        file_stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=SAIL_Production_Performance_{month}.xlsx"}
    )
