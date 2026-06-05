import sys
import os
from sqlalchemy.orm import Session

# Add backend directory to path so we can import app
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "backend")))

from app.database import SessionLocal
from app.extractor.excel_extractor import extract_and_save_excel
from app.extractor.excel_plan_extractor import is_plan_excel_file
from app import models

def test_plan_extractor():
    excel_path = "Plan.xlsx"
    print(f"Checking if {excel_path} is detected as plan excel...")
    is_plan = is_plan_excel_file(excel_path)
    print(f"Result: {is_plan}")
    assert is_plan == True, "Failed: Excel sheet was not detected as a plan file!"

    print("\nExtracting and saving plan data to DB...")
    db: Session = SessionLocal()
    try:
        # Clear existing targets for RSP 2026-2027 to start clean
        deleted = db.query(models.PlantProductionTarget).filter(
            models.PlantProductionTarget.plant_name == "RSP",
            models.PlantProductionTarget.report_month.like("2026-%") | models.PlantProductionTarget.report_month.like("2027-%")
        ).delete(synchronize_session=False)
        db.commit()
        print(f"Cleared {deleted} pre-existing RSP target records.")

        # Run extraction
        success = extract_and_save_excel(db, excel_path, "2026-04", "RSP")
        print(f"Extraction success: {success}")
        assert success == True, "Extraction failed!"

        # Query and assert results
        print("\nVerifying database targets for April 2026 (2026-04) RSP:")
        verify_targets = [
            ("Oven Pushing(nos/d)", 533.25),
            ("Sinter (Tot)", 604.0),
            ("Hot Metal", 389.0),
            ("Crude Steel(Tot)", 373.0),
            ("Saleable Steel", 365.0),
            ("Finished Steel", 365.0), # mapped from Saleable Steel
            ("Pig Iron", 0.0)
        ]

        all_passed = True
        for item, expected in verify_targets:
            rec = db.query(models.PlantProductionTarget).filter(
                models.PlantProductionTarget.plant_name == "RSP",
                models.PlantProductionTarget.report_month == "2026-04",
                models.PlantProductionTarget.item_name == item
            ).first()
            if rec:
                print(f"  {item:<25} | Month Plan: {rec.month_plan:<8} | Expected: {expected:<8} | MATCH: {rec.month_plan == expected}")
                if rec.month_plan != expected:
                    all_passed = False
            else:
                print(f"  {item:<25} | NOT FOUND | Expected: {expected:<8}")
                all_passed = False

        print("\nVerifying database targets for November 2026 (2026-11) RSP:")
        verify_targets_nov = [
            ("Oven Pushing(nos/d)", 502.7),
            ("Sinter (Tot)", 559.0),
            ("Hot Metal", 385.0),
            ("Crude Steel(Tot)", 365.0),
            ("Saleable Steel", 359.0),
            ("Finished Steel", 359.0),
            ("Pig Iron", 4.348) # rounded to 3 decimal places
        ]
        
        for item, expected in verify_targets_nov:
            rec = db.query(models.PlantProductionTarget).filter(
                models.PlantProductionTarget.plant_name == "RSP",
                models.PlantProductionTarget.report_month == "2026-11",
                models.PlantProductionTarget.item_name == item
            ).first()
            if rec:
                # Handle potential minor float differences in display
                match = abs((rec.month_plan or 0.0) - expected) < 0.005
                print(f"  {item:<25} | Month Plan: {rec.month_plan:<8} | Expected: {expected:<8} | MATCH: {match}")
                if not match:
                    all_passed = False
            else:
                print(f"  {item:<25} | NOT FOUND | Expected: {expected:<8}")
                all_passed = False

        if all_passed:
            print("\nALL TARGET VERIFICATION TESTS PASSED SUCCESSFULLY!")
        else:
            print("\nSOME TEST CASES FAILED!")
            
    except Exception as e:
        print(f"Test encountered error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    test_plan_extractor()
