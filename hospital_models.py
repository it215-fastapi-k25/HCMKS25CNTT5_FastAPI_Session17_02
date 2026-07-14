from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Date,
    ForeignKey,
    Table,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# ---------------------------------------------------------------------------
# Khoi tao Base va Engine (MySQL)
# ---------------------------------------------------------------------------
Base = declarative_base()

# Vi du chuoi ket noi MySQL (thay doi user/password/host/db cho phu hop)
# engine = create_engine("mysql+pymysql://user:password@localhost:3306/hospital_db")


# ---------------------------------------------------------------------------
# Bang trung gian (Association Table) cho quan he N-N: Patient <-> Medication
# Khong tao class rieng, chi khai bao bang Table thuan tuy voi khoa chinh
# phuc hop gom 2 khoa ngoai.
# ---------------------------------------------------------------------------
patient_medication = Table(
    "patient_medication",
    Base.metadata,
    Column("patient_id", Integer, ForeignKey("patients.id"), primary_key=True),
    Column("medication_id", Integer, ForeignKey("medications.id"), primary_key=True),
)


# ---------------------------------------------------------------------------
# Thuc the 1: Doctor (Bac si)
# Quan he: Mot Bac si co the tham kham va quan ly Nhieu Benh nhan (1-N)
# ---------------------------------------------------------------------------
class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    specialty = Column(String(100), nullable=False)

    # Phia "Mot" cua quan he 1-N: khong chua khoa ngoai
    patients = relationship(
        "Patient",
        back_populates="doctor",
        cascade="all, delete-orphan",
    )


# ---------------------------------------------------------------------------
# Thuc the 2: Patient (Benh nhan)
# Quan he:
#   - Thuoc su quan ly cua Mot Bac si duy nhat (N-1 voi Doctor)
#   - So huu Mot So bao hiem y te chi tiet duy nhat (1-1 voi Insurance)
#   - Duoc ke va su dung Nhieu Loai thuoc dieu tri (N-N voi Medication)
# ---------------------------------------------------------------------------
class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_code = Column(String(100), nullable=False, unique=True)

    # Khoa ngoai cua quan he 1-N nam o phia "Nhieu" (Patient)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False)

    # --- Quan he N-1 voi Doctor ---
    doctor = relationship("Doctor", back_populates="patients")

    # --- Quan he 1-1 voi Insurance ---
    # uselist=False de tra ve mot doi tuong don le thay vi danh sach
    insurance = relationship(
        "Insurance",
        back_populates="patient",
        uselist=False,
        cascade="all, delete-orphan",
    )

    # --- Quan he N-N voi Medication thong qua bang trung gian patient_medication ---
    medications = relationship(
        "Medication",
        secondary=patient_medication,
        back_populates="patients",
    )


# ---------------------------------------------------------------------------
# Thuc the 3: Insurance (So bao hiem y te)
# Quan he: Tuong ung 1-1 voi Patient
# ---------------------------------------------------------------------------
class Insurance(Base):
    __tablename__ = "insurances"

    id = Column(Integer, primary_key=True, autoincrement=True)
    insurance_number = Column(String(100), nullable=False)
    expiry_date = Column(Date, nullable=False)

    # Khoa ngoai cua quan he 1-1 phai co unique=True o bang phu (Insurance)
    patient_id = Column(
        Integer, ForeignKey("patients.id"), nullable=False, unique=True
    )

    # --- Quan he 1-1 voi Patient ---
    patient = relationship("Patient", back_populates="insurance")


# ---------------------------------------------------------------------------
# Thuc the 4: Medication (Thuoc dieu tri)
# Quan he: Mot Loai thuoc co the duoc ke cho Nhieu Benh nhan khac nhau (N-N)
# ---------------------------------------------------------------------------
class Medication(Base):
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)

    # --- Quan he N-N voi Patient thong qua bang trung gian patient_medication ---
    patients = relationship(
        "Patient",
        secondary=patient_medication,
        back_populates="medications",
    )


# ---------------------------------------------------------------------------
# Vi du khoi tao va tao bang trong CSDL (chi chay khi thuc thi truc tiep file)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Thay doi thong tin ket noi cho phu hop voi moi truong thuc te
    engine = create_engine(
        "mysql+pymysql://user:password@localhost:3306/hospital_db",
        echo=True,
    )

    # Tao toan bo bang dua tren cac model da khai bao o tren
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    # ---- Vi du su dung ----
    # 1) Tao mot Bac si
    doc = Doctor(name="BS. Nguyen Van A", specialty="Noi khoa")

    # 2) Tao Benh nhan thuoc su quan ly cua Bac si tren (quan he 1-N)
    patient = Patient(patient_code="BN001", doctor=doc)

    # 3) Tao So bao hiem gan voi Benh nhan (quan he 1-1)
    from datetime import date

    ins = Insurance(
        insurance_number="BH123456789",
        expiry_date=date(2027, 12, 31),
        patient=patient,
    )

    # 4) Tao Thuoc dieu tri va gan cho Benh nhan (quan he N-N)
    med1 = Medication(name="Paracetamol")
    med2 = Medication(name="Amoxicillin")
    patient.medications.extend([med1, med2])

    session.add(doc)
    session.commit()
    session.close()
