from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .database import engine, Base, SessionLocal
from .models import User
from .auth import get_password_hash
from .routers import auth, reports, upload

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Initialize Database Tables
    Base.metadata.create_all(bind=engine)
    
    # 2. Seed Default Roles (Admin, Editor, Viewer) if no users exist
    db = SessionLocal()
    try:
        user_count = db.query(User).count()
        if user_count == 0:
            # Seed Administrator
            admin = User(
                username="admin",
                email="admin@example.com",
                hashed_password=get_password_hash("Password123"),
                role="administrator"
            )
            db.add(admin)
            
            # Seed Editor
            editor = User(
                username="editor",
                email="editor@example.com",
                hashed_password=get_password_hash("Password123"),
                role="editor"
            )
            db.add(editor)
            
            # Seed Viewer
            viewer = User(
                username="viewer",
                email="viewer@example.com",
                hashed_password=get_password_hash("Password123"),
                role="viewer"
            )
            db.add(viewer)
            
            db.commit()
            print("Database initialized and default users seeded successfully.")
            
        # 3. Seed RSP April 2026 sample data if not exists
        from .models import PlantProduction, TechnoEconomicParameter, ProductionSummary
        rsp_data_count = db.query(PlantProduction).filter(
            PlantProduction.plant_name == "RSP",
            PlantProduction.report_month == "2026-04"
        ).count()
        
        if rsp_data_count == 0:
            print("Seeding sample RSP production data for April 2026...")
            
            def calc_fulfillment(act, plan):
                return round((act / plan) * 100, 1) if plan and act else None
                
            def calc_growth(act, cply):
                return round(((act - cply) / cply) * 100, 1) if cply and act else None
                
            # A. Overall SAIL Summary (for Dashboard Overview)
            sail_items = [
                ("Hot Metal", 2000.0, 1950.0, 1900.0),
                ("Crude Steel", 1950.0, 1880.0, 1850.0),
                ("Saleable Steel", 1880.0, 1800.0, 1780.0),
                ("Finished Steel", 1650.0, 1600.0, 1580.0)
            ]
            for item, plan, act, cply in sail_items:
                summary = ProductionSummary(
                    report_month="2026-04",
                    item_name=item,
                    month_app=plan,
                    month_actual=act,
                    month_cply=cply,
                    month_fulfillment=calc_fulfillment(act, plan),
                    month_growth=calc_growth(act, cply)
                )
                db.add(summary)
                
            # B. RSP Plant-specific production details
            rsp_prod_items = [
                ("Oven Pushing(nos/d)", 360.0, 363.1, 350.0),
                ("Sinter (Tot)", 600.0, 611.259, 590.0),
                ("Hot Metal", 370.0, 362.203, 355.0),
                ("Crude Steel(Tot)", 350.0, 343.365, 340.0),
                ("Concast (Tot)", 350.0, 343.293, 340.0),
                ("Saleable Steel", 360.0, 361.801, 350.0),
                ("Finished Steel", 360.0, 361.801, 350.0),
                ("Pig Iron", 1.5, 1.322, 1.2)
            ]
            for item, plan, act, cply in rsp_prod_items:
                prod = PlantProduction(
                    report_month="2026-04",
                    plant_name="RSP",
                    item_name=item,
                    month_plan=plan,
                    month_actual=act,
                    month_cply=cply,
                    month_fulfillment=calc_fulfillment(act, plan),
                    month_growth=calc_growth(act, cply)
                )
                db.add(prod)
                
            # C. RSP Techno-Economic Parameters
            rsp_te_items = [
                ("Coke Rate", "kg/thm", 392.22, 396.0),
                ("CDI", "kg/thm", 144.94, 135.0),
                ("Fuel Rate", "kg/thm", 553.37, 545.0),
                ("BF Productivity", "t/m3/day", 2.50, 2.40),
                ("S.E.C.", "Gcal/tcs", 6.15, 6.25)
            ]
            for param, unit, act, cply_ytd in rsp_te_items:
                te = TechnoEconomicParameter(
                    report_month="2026-04",
                    plant_name="RSP",
                    parameter_name=param,
                    unit=unit,
                    month_actual=act,
                    ytd_actual=act,
                    ytd_cply=cply_ytd
                )
                db.add(te)
                
            db.commit()
            print("Successfully seeded RSP sample data for April 2026.")
    except Exception as e:
        print(f"Error seeding RSP sample data: {e}")
    finally:
        db.close()
        
    yield

app = FastAPI(
    title="OPR-MIS API Service",
    description="Backend API Service for Operations Monthly Informatics MIS System",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Configuration - allow access from local next.js frontend server
origins = [
    "http://127.0.0.1:3000",
    "http://localhost:3000",
    "http://127.0.0.1:3001",
    "http://localhost:3001",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(reports.router)
app.include_router(upload.router)

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "opr-mis-backend"}
