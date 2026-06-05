import sys
import os
sys.path.append("/home/kumar/opr-mis")

from backend.app.database import SessionLocal, engine, Base
from backend.app import models

def seed():
    # Make sure all tables exist
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Delete existing data for 2025-11 in plant_productions
        db.query(models.PlantProduction).filter(
            models.PlantProduction.report_month == "2025-11"
        ).delete()
        
        # Delete existing targets for the 2025-26 financial year (2025-04 to 2026-03)
        months_to_clear = [f"2025-{m:02d}" for m in range(4, 13)] + [f"2026-{m:02d}" for m in range(1, 4)]
        db.query(models.PlantProductionTarget).filter(
            models.PlantProductionTarget.report_month.in_(months_to_clear)
        ).delete()
        db.commit()

        # Data structure:
        # (item_name, plant_name, annual_target, month_target, ytd_target, month_actual, month_cply, month_growth, ytd_actual, ytd_cply, ytd_growth)
        seed_data = [
            # OVEN PUSHING (Nos./day)
            ("Oven Pushing(nos/d)", "BSP", 750.0, 745.0, 747.0, 762.0, 750.0, 2.0, 739.0, 749.0, -1.0),
            ("Oven Pushing(nos/d)", "DSP", 315.0, 320.0, 314.0, 327.0, 336.0, -3.0, 316.0, 334.0, -5.0),
            ("Oven Pushing(nos/d)", "RSP", 543.0, 548.0, 544.0, 515.0, 491.0, 5.0, 512.0, 494.0, 4.0),
            ("Oven Pushing(nos/d)", "BSL", 510.0, 510.0, 508.0, 514.0, 469.0, 10.0, 474.0, 483.0, -2.0),
            ("Oven Pushing(nos/d)", "ISP", 274.0, 274.0, 274.0, 275.0, 267.0, 3.0, 277.0, 277.0, 0.0),
            
            # SINTER
            ("Sinter (Tot)", "BSP", 9200.0, 777.0, 6065.0, 750.0, 751.0, 0.0, 5789.0, 5559.0, 4.0),
            ("Sinter (Tot)", "DSP", 3660.0, 320.0, 2377.0, 271.0, 303.0, -10.0, 2308.0, 2441.0, -5.0),
            ("Sinter (Tot)", "RSP", 7200.0, 555.0, 4791.0, 526.0, 506.0, 4.0, 4624.0, 4443.0, 4.0),
            ("Sinter (Tot)", "BSL", 5740.0, 446.0, 3792.0, 527.0, 483.0, 9.0, 4045.0, 4162.0, -3.0),
            ("Sinter (Tot)", "ISP", 4363.0, 376.0, 2848.0, 366.0, 24.0, 1400.0, 2877.0, 2497.0, 15.0),
            
            # HOT METAL
            ("Hot Metal", "BSP", 6600.0, 542.0, 4386.0, 512.0, 486.0, 5.0, 3985.0, 3810.0, 5.0),
            ("Hot Metal", "DSP", 2600.0, 230.0, 1691.0, 187.0, 209.0, -10.0, 1546.0, 1681.0, -8.0),
            ("Hot Metal", "RSP", 4730.0, 375.0, 3139.0, 330.0, 325.0, 1.0, 2855.0, 2886.0, -1.0),
            ("Hot Metal", "BSL", 5145.0, 360.0, 3290.0, 408.0, 364.0, 12.0, 3039.0, 3236.0, -6.0),
            ("Hot Metal", "ISP", 2950.0, 252.0, 1926.0, 244.0, 8.0, 2861.0, 1955.0, 1600.0, 22.0),
            ("Hot Metal", "VISL", 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
            
            # CRUDE STEEL
            ("Crude Steel(Tot)", "BSP", 6415.0, 527.0, 4263.0, 490.0, 473.0, 4.0, 3829.0, 3655.0, 5.0),
            ("Crude Steel(Tot)", "DSP", 2400.0, 212.0, 1562.0, 173.0, 189.0, -8.0, 1429.0, 1510.0, -5.0),
            ("Crude Steel(Tot)", "RSP", 4390.0, 350.0, 2917.0, 309.0, 310.0, 0.0, 2653.0, 2667.0, -1.0),
            ("Crude Steel(Tot)", "BSL", 4885.0, 346.0, 3135.0, 374.0, 325.0, 15.0, 2758.0, 2901.0, -5.0),
            ("Crude Steel(Tot)", "ISP", 2770.0, 237.0, 1806.0, 230.0, 8.0, 2792.0, 1814.0, 1490.0, 22.0),
            ("Crude Steel(Tot)", "ASP", 138.0, 11.447, 91.624, 9.0, 10.0, -3.0, 87.0, 70.0, 25.0),
            ("Crude Steel(Tot)", "SSP", 180.0, 15.000, 120.000, 14.0, 15.0, -8.0, 104.0, 101.0, 3.0),
            ("Crude Steel(Tot)", "VISL", 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),

            # SALEABLE STEEL
            ("Saleable Steel", "BSP", 5900.0, 465.0, 3880.0, 444.0, 428.0, 4.0, 3611.0, 3403.0, 6.0),
            ("Saleable Steel", "DSP", 2289.0, 201.0, 1492.0, 170.0, 180.0, -6.0, 1368.0, 1439.0, -5.0),
            ("Saleable Steel", "RSP", 4400.0, 354.0, 2893.0, 305.0, 290.0, 5.0, 2719.0, 2713.0, 0.0),
            ("Saleable Steel", "BSL", 4745.0, 395.0, 3132.0, 358.0, 333.0, 7.0, 2977.0, 2457.0, 21.0),
            ("Saleable Steel", "ISP", 2675.0, 229.0, 1744.0, 214.0, 40.0, 432.0, 1731.0, 1418.0, 22.0),
            ("Saleable Steel", "ASP", 140.0, 11.716, 92.921, 9.330, 10.138, -8.0, 82.850, 75.366, 10.0),
            ("Saleable Steel", "SSP", 320.0, 26.700, 211.900, 13.355, 16.942, -21.0, 128.251, 139.153, -8.0),
            ("Saleable Steel", "VISL", 55.0, 4.510, 36.780, 2.482, 1.430, 74.0, 21.182, 15.734, 35.0),

            # PIG IRON
            ("Pig Iron", "BSP", 0.0, 0.0, 0.0, 0.0, 1.0, -76.0, 13.0, 28.0, -54.0),
            ("Pig Iron", "DSP", 16.0, 2.0, 9.0, 4.0, 5.0, -26.0, 19.0, 44.0, -57.0),
            ("Pig Iron", "RSP", 133.0, 8.0, 84.0, 8.0, 4.0, 125.0, 66.0, 89.0, -26.0),
            ("Pig Iron", "BSL", 54.0, 0.0, 25.0, 11.0, 21.0, -48.0, 120.0, 142.0, -16.0),
            ("Pig Iron", "ISP", 14.0, 1.0, 11.0, 0.0, 2.0, -91.0, 18.0, 14.0, 32.0),
            ("Pig Iron", "VISL", 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),

            # Finished Steel
            ("Finished Steel", "BSP", 5410.0, 411.0, 3548.0, 402.0, 388.0, 4.0, 3152.0, 3118.0, 1.0),
            ("Finished Steel", "DSP", 1422.0, 130.0, 909.0, 90.0, 94.0, -4.0, 771.0, 755.0, 2.0),
            ("Finished Steel", "RSP", 4400.0, 354.0, 2893.0, 305.0, 290.0, 5.0, 2719.0, 2713.0, 0.0),
            ("Finished Steel", "BSL", 4345.0, 363.0, 2867.0, 355.0, 314.0, 13.0, 2716.0, 2197.0, 24.0),
            ("Finished Steel", "ISP", 2150.0, 184.0, 1403.0, 153.0, 32.0, 382.0, 1279.0, 1062.0, 20.0),
            ("Finished Steel", "ASP", 7.0, 0.615, 4.750, 0.458, 0.410, 12.0, 3.689, 2.335, 58.0),
            ("Finished Steel", "SSP", 320.0, 26.700, 211.900, 13.355, 16.942, -21.0, 128.251, 139.153, -8.0),
            ("Finished Steel", "VISL", 55.0, 4.510, 36.780, 2.482, 1.430, 74.0, 21.182, 15.734, 35.0),
        ]

        print("Seeding plant_productions and plant_production_targets...")
        for row in seed_data:
            item, plant, annual_tgt, month_tgt, ytd_tgt, m_act, m_cply, m_gr, y_act, y_cply, y_gr = row
            
            # 1. Insert Actuals into plant_productions for 2025-11
            prod = models.PlantProduction(
                report_month="2025-11",
                plant_name=plant,
                item_name=item,
                month_actual=m_act,
                month_cply=m_cply,
                month_growth=m_gr,
                ytd_actual=y_act,
                ytd_cply=y_cply,
                ytd_growth=y_gr
            )
            db.add(prod)
            
            # 2. Insert Targets into plant_production_targets distributed across months
            # Month 11 (2025-11)
            t_nov = models.PlantProductionTarget(
                report_month="2025-11",
                plant_name=plant,
                item_name=item,
                month_plan=month_tgt
            )
            db.add(t_nov)
            
            # Apr to Oct (7 months)
            # Sum of Apr-Nov plans is ytd_tgt, so Apr-Oct plans must sum to (ytd_tgt - month_tgt)
            if ytd_tgt is not None and month_tgt is not None:
                val_prev = round((ytd_tgt - month_tgt) / 7.0, 3)
                for m in range(4, 11):
                    t_prev = models.PlantProductionTarget(
                        report_month=f"2025-{m:02d}",
                        plant_name=plant,
                        item_name=item,
                        month_plan=val_prev
                    )
                    db.add(t_prev)
            
            # Dec to Mar (4 months)
            # Sum of Apr-Mar plans is annual_tgt, so Dec-Mar plans must sum to (annual_tgt - ytd_tgt)
            if annual_tgt is not None and ytd_tgt is not None:
                val_next = round((annual_tgt - ytd_tgt) / 4.0, 3)
                for m in [12, 1, 2, 3]:
                    year_str = "2025" if m == 12 else "2026"
                    t_next = models.PlantProductionTarget(
                        report_month=f"{year_str}-{m:02d}",
                        plant_name=plant,
                        item_name=item,
                        month_plan=val_next
                    )
                    db.add(t_next)

        db.commit()
        print("Successfully seeded 2025-11 actuals and plans!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding data: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
