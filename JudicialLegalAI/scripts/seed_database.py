"""
Mock Dataset Generator - Creates 1000 realistic Indian legal cases
"""

import json
import random
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/judicial_ai")
SQLITE_FALLBACK_URL = os.getenv("SQLITE_FALLBACK_URL", "sqlite:///./judicial_ai.db")

CRIME_TYPES = ["Murder", "Theft", "Fraud", "Assault", "Rape", "Robbery", "Kidnapping", "Cybercrime", "Dowry", "Extortion", "Forgery", "Narcotics", "Corruption", "Dacoity"]

JURISDICTIONS = ["Delhi High Court", "Mumbai High Court", "Chennai High Court", "Kolkata High Court",
                 "Bangalore High Court", "Hyderabad High Court", "Allahabad High Court", "Punjab & Haryana High Court",
                 "Supreme Court of India", "Rajasthan High Court", "Gujarat High Court", "Kerala High Court"]

VERDICTS = ["Convicted", "Acquitted", "Partially Convicted", "Pending", "Appeal Dismissed", "Remanded"]

IPC_MAP = {
    "Murder": ["IPC 302", "IPC 34", "IPC 120B", "IPC 201"],
    "Theft": ["IPC 379", "IPC 380", "IPC 411", "IPC 34"],
    "Fraud": ["IPC 420", "IPC 406", "IPC 465", "IPC 468", "IPC 471"],
    "Assault": ["IPC 323", "IPC 324", "IPC 326", "IPC 34"],
    "Rape": ["IPC 376", "IPC 354", "IPC 34", "IPC 120B"],
    "Robbery": ["IPC 392", "IPC 395", "IPC 397", "IPC 34"],
    "Kidnapping": ["IPC 363", "IPC 364", "IPC 366", "IPC 34"],
    "Cybercrime": ["IPC 420", "IPC 66 IT Act", "IPC 43 IT Act", "IPC 465"],
    "Dowry": ["IPC 498A", "IPC 304B", "IPC 34", "IPC 406"],
    "Extortion": ["IPC 384", "IPC 385", "IPC 386", "IPC 506"],
    "Forgery": ["IPC 465", "IPC 468", "IPC 471", "IPC 420"],
    "Narcotics": ["NDPS Act S.20", "NDPS Act S.21", "NDPS Act S.29", "IPC 34"],
    "Corruption": ["PC Act S.7", "PC Act S.13", "IPC 409", "IPC 120B"],
    "Dacoity": ["IPC 395", "IPC 396", "IPC 397", "IPC 34"],
}

SENTENCES = {
    "Murder": ["Life imprisonment", "Death penalty", "Life imprisonment with fine of Rs. 50,000"],
    "Theft": ["3 years RI with fine", "2 years imprisonment", "1 year + fine Rs. 10,000"],
    "Fraud": ["7 years RI with fine", "5 years imprisonment + restitution", "3 years + fine"],
    "Assault": ["1 year imprisonment", "6 months + fine", "2 years RI"],
    "Rape": ["10 years RI", "Life imprisonment", "20 years RI with fine"],
    "Robbery": ["10 years RI", "7 years imprisonment", "Life imprisonment"],
    "Kidnapping": ["7 years RI", "10 years imprisonment", "Life imprisonment"],
    "Cybercrime": ["3 years + fine", "5 years imprisonment", "2 years + Rs. 5 lakh fine"],
    "Dowry": ["3 years RI + fine", "2 years imprisonment", "7 years RI (304B)"],
    "Extortion": ["3 years RI", "7 years + fine", "10 years RI"],
    "Forgery": ["2 years + fine", "7 years imprisonment", "3 years RI"],
    "Narcotics": ["10 years RI + fine", "Life imprisonment", "6 months to 20 years depending on quantity"],
    "Corruption": ["5 years RI + fine", "7 years imprisonment", "3 years + disqualification"],
    "Dacoity": ["Life imprisonment", "10 years RI", "Death penalty"],
}

FIRST_NAMES = ["Rajesh", "Suresh", "Amit", "Priya", "Sunita", "Rahul", "Anita", "Vikram", "Meera", "Sanjay",
               "Deepak", "Kavita", "Ashok", "Pooja", "Ramesh", "Nisha", "Arun", "Geeta", "Vinod", "Rekha",
               "Mahesh", "Seema", "Dinesh", "Kiran", "Naresh", "Usha", "Girish", "Lata", "Sunil", "Asha"]

LAST_NAMES = ["Sharma", "Verma", "Singh", "Kumar", "Gupta", "Patel", "Joshi", "Yadav", "Mishra", "Tiwari",
              "Shah", "Mehta", "Pandey", "Chauhan", "Reddy", "Nair", "Iyer", "Pillai", "Das", "Bose",
              "Chatterjee", "Mukherjee", "Banerjee", "Ghosh", "Roy", "Sen", "Jain", "Agarwal", "Kapoor", "Malhotra"]

SUMMARIES = {
    "Murder": [
        "The accused {accused} was charged with the murder of {victim}. The prosecution alleged that on {date}, the accused attacked the deceased with {weapon} following a dispute over {reason}. Post-mortem confirmed cause of death as {cause}. Eye witnesses {witness1} and {witness2} testified to having seen the accused at the scene.",
        "FIR lodged by {complainant} alleged that {accused} deliberately killed {victim} by {method}. Medical evidence corroborated the prosecution story. The Sessions Court found the accused guilty beyond reasonable doubt based on circumstantial and direct evidence.",
    ],
    "Theft": [
        "Complainant {complainant} reported theft of {item} valued at Rs. {amount} from {location}. The accused {accused} was apprehended near the scene with the stolen property. CCTV footage and witness testimony established the accused's presence.",
        "The accused {accused} was caught red-handed stealing {item} from {location}. Police recovered the stolen goods from the accused's possession. The accused had prior record of similar offences.",
    ],
    "Fraud": [
        "Complainant {complainant} alleged that accused {accused} fraudulently induced him to invest Rs. {amount} in a fictitious scheme. The accused had made false representations about {scheme}. Financial records showed diversion of funds by accused.",
        "The accused {accused} forged {documents} to fraudulently obtain Rs. {amount} from {organization}. Handwriting expert confirmed the forgery. Victim {victim} suffered total financial loss.",
    ],
    "Assault": [
        "Complainant {complainant} alleged that accused {accused} attacked him with {weapon} at {location} on {date}. Medical certificate confirmed injuries on the person of complainant. Two independent witnesses corroborated the prosecution version.",
        "The accused {accused} assaulted {victim} during a dispute regarding {reason}. Medical evidence documented grievous injuries. The accused pleaded self-defence which was rejected by the court.",
    ],
}

def random_name():
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"

def random_date():
    year = random.randint(2010, 2023)
    month = random.randint(1, 12)
    day = random.randint(1, 28)
    return f"{day:02d}/{month:02d}/{year}"

def generate_case(index: int) -> dict:
    crime_type = random.choice(CRIME_TYPES)
    year = random.randint(2010, 2024)
    jurisdiction = random.choice(JURISDICTIONS)
    verdict = random.choices(VERDICTS, weights=[40, 25, 15, 10, 7, 3])[0]
    accused = random_name()
    victim = random_name()
    complainant = random_name()
    ipc_sections = random.sample(IPC_MAP.get(crime_type, ["IPC 302"]), min(3, len(IPC_MAP.get(crime_type, ["IPC 302"]))))
    sentence = random.choice(SENTENCES.get(crime_type, ["Imprisonment as per court order"])) if verdict in ["Convicted", "Partially Convicted"] else "N/A"

    templates = SUMMARIES.get(crime_type, SUMMARIES["Assault"])
    template = random.choice(templates)

    summary = template.format(
        accused=accused, victim=victim, complainant=complainant,
        date=random_date(), weapon=random.choice(["a knife", "an iron rod", "a firearm", "a blunt object"]),
        reason=random.choice(["property dispute", "personal enmity", "business rivalry", "domestic dispute"]),
        cause=random.choice(["stab wounds", "gunshot injuries", "blunt force trauma"]),
        witness1=random_name(), witness2=random_name(),
        item=random.choice(["gold jewellery", "mobile phone", "cash", "laptop", "vehicle"]),
        amount=random.choice(["50,000", "1,00,000", "5,00,000", "25,000", "10,00,000"]),
        location=random.choice(["the complainant's residence", "a public place", "the accused's shop", "railway station"]),
        method=random.choice(["strangulation", "repeated stabbing", "poisoning", "blunt force"]),
        scheme=random.choice(["real estate project", "stock trading scheme", "insurance policy", "cooperative society"]),
        documents=random.choice(["sale deeds", "bank documents", "identity certificates", "property papers"]),
        organization=random.choice(["State Bank of India", "the complainant's firm", "a government office"]),
    )

    full_judgment = f"""IN THE {jurisdiction.upper()}
CRIMINAL CASE NO. {index:04d} OF {year}

STATE vs. {accused.upper()}

JUDGMENT

This case was filed on {random_date()} wherein the accused {accused} stands charged under {', '.join(ipc_sections)} of the Indian Penal Code.

FACTS OF THE CASE:
{summary}

PROSECUTION EVIDENCE:
The prosecution examined {random.randint(3, 8)} witnesses and exhibited {random.randint(5, 15)} documents. Key evidence included forensic reports, witness testimonies, and documentary evidence.

DEFENCE:
The accused denied all allegations and pleaded not guilty. Defence counsel argued lack of direct evidence and sought benefit of doubt.

FINDING:
Upon careful examination of evidence, this court finds that the prosecution has {'established the guilt of the accused beyond reasonable doubt' if verdict == 'Convicted' else 'failed to prove the case beyond reasonable doubt'}.

JUDGMENT:
The accused is hereby {verdict.upper()}.
{'Sentence: ' + sentence if verdict in ['Convicted', 'Partially Convicted'] else 'Released forthwith.'}

Date: {random_date()}
Presiding Judge: Hon'ble Justice {random_name()}
"""

    return {
        "case_id": f"CASE-{year}-{index:05d}",
        "title": f"State vs. {accused} ({crime_type} Case {year})",
        "year": year,
        "jurisdiction": jurisdiction,
        "crime_type": crime_type,
        "ipc_sections": ipc_sections,
        "summary": summary[:500],
        "full_judgment": full_judgment,
        "parties": {"accused": accused, "victim": victim, "complainant": complainant},
        "evidence": f"Witness testimonies, forensic reports, CCTV footage, medical records",
        "verdict": verdict,
        "sentence": sentence,
    }


def _generate_embedding(case: dict) -> list:
    try:
        from app.ml.search_engine import get_embedding

        text = f"{case['title']} {case['summary']} {case['crime_type']} {' '.join(case['ipc_sections'])}"
        embedding = get_embedding(text)
        if embedding:
          return embedding
    except Exception:
        pass
    return []


def _build_engine():
    try:
        engine = create_engine(DATABASE_URL, pool_pre_ping=True)
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return engine
    except SQLAlchemyError:
        return create_engine(
            SQLITE_FALLBACK_URL,
            connect_args={"check_same_thread": False},
        )

def seed_database(num_cases: int = 1000):
    from app.core.database import Base
    from app.models.models import Case, User
    from app.core.security import hash_password

    engine = _build_engine()
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    # Seed users
    users = [
        User(username="judge_sharma", email="judge@court.in", hashed_password=hash_password("judge123"), role="judge"),
        User(username="lawyer_verma", email="lawyer@court.in", hashed_password=hash_password("lawyer123"), role="lawyer"),
        User(username="admin", email="admin@court.in", hashed_password=hash_password("admin123"), role="admin"),
    ]
    for u in users:
        if not db.query(User).filter(User.username == u.username).first():
            db.add(u)

    # Seed cases
    existing = db.query(Case).count()
    print(f"Existing cases: {existing}. Generating {num_cases - existing} more...")

    for i in range(existing + 1, num_cases + 1):
        case_data = generate_case(i)
        case_data["embedding"] = _generate_embedding(case_data)
        case = Case(**case_data)
        db.add(case)
        if i % 100 == 0:
            db.commit()
            print(f"Inserted {i} cases...")

    db.commit()
    db.close()
    print(f"✅ Database seeded with {num_cases} cases!")

if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    seed_database(count)
