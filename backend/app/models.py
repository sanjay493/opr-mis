from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.sql import func
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="viewer", nullable=False)  # administrator, editor, viewer

class ProductionSummary(Base):
    __tablename__ = "production_summaries"

    id = Column(Integer, primary_key=True, index=True)
    report_month = Column(String, index=True, nullable=False)  # Format: YYYY-MM
    item_name = Column(String, nullable=False)  # Hot Metal, Crude Steel, Saleable Steel, Finished Steel
    month_app = Column(Float, nullable=True)
    month_actual = Column(Float, nullable=True)
    month_fulfillment = Column(Float, nullable=True)
    month_cply = Column(Float, nullable=True)
    month_growth = Column(Float, nullable=True)
    ytd_app = Column(Float, nullable=True)
    ytd_actual = Column(Float, nullable=True)
    ytd_fulfillment = Column(Float, nullable=True)
    ytd_cply = Column(Float, nullable=True)
    ytd_growth = Column(Float, nullable=True)

class PlantProduction(Base):
    __tablename__ = "plant_productions"

    id = Column(Integer, primary_key=True, index=True)
    report_month = Column(String, index=True, nullable=False)  # Format: YYYY-MM
    plant_name = Column(String, index=True, nullable=False)  # BSP, DSP, RSP, BSL, ISP, SAIL
    item_name = Column(String, nullable=False)  # Oven Pushing, Sinter, Hot Metal, etc.
    month_plan = Column(Float, nullable=True)
    month_actual = Column(Float, nullable=True)
    month_fulfillment = Column(Float, nullable=True)
    month_cply = Column(Float, nullable=True)
    month_growth = Column(Float, nullable=True)
    ytd_plan = Column(Float, nullable=True)
    ytd_actual = Column(Float, nullable=True)
    ytd_fulfillment = Column(Float, nullable=True)
    ytd_cply = Column(Float, nullable=True)
    ytd_growth = Column(Float, nullable=True)

class TechnoEconomicParameter(Base):
    __tablename__ = "techno_economic_parameters"

    id = Column(Integer, primary_key=True, index=True)
    report_month = Column(String, index=True, nullable=False)  # Format: YYYY-MM
    plant_name = Column(String, index=True, nullable=False)  # SAIL, BSP, DSP, RSP, BSL, ISP
    parameter_name = Column(String, nullable=False)  # Coke Rate, CDI, Fuel Rate, BF Productivity, S.E.C.
    unit = Column(String, nullable=False)  # kg/thm, t/m3/day, Gcal/tcs
    month_actual = Column(Float, nullable=True)
    ytd_actual = Column(Float, nullable=True)
    ytd_cply = Column(Float, nullable=True)

class PlantProductionTarget(Base):
    __tablename__ = "plant_production_targets"

    id = Column(Integer, primary_key=True, index=True)
    report_month = Column(String, index=True, nullable=False)  # Format: YYYY-MM
    plant_name = Column(String, index=True, nullable=False)    # BSP, DSP, RSP, BSL, ISP, ASP, SSP, VISL
    item_name = Column(String, nullable=False)                 # Oven Pushing, Sinter, Hot Metal, etc.
    month_plan = Column(Float, nullable=True)


class UploadedFile(Base):
    __tablename__ = "uploaded_files"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # pdf, excel
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    uploaded_by = Column(String, nullable=False)  # username
    status = Column(String, nullable=False)  # success, failed
    error_message = Column(String, nullable=True)
