import re
import json
from pathlib import Path
from PyPDF2 import PdfReader


class AcordClaimsAgent:
    def __init__(self, pdf_path: Path):
        self.pdf_path = pdf_path

    # --------------------------------------------------
    # PDF TEXT EXTRACTION
    # --------------------------------------------------
    def extract_text_from_pdf(self) -> str:
        reader = PdfReader(self.pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text

    # --------------------------------------------------
    # FIELD EXTRACTION (SAFE: returns strings or None)
    # --------------------------------------------------
    def extract_fields(self, text: str) -> dict:
        def find(pattern):
            match = re.search(pattern, text, re.IGNORECASE)
            return match.group(1).strip() if match else None

        fields = {
            "policy_number": find(r"POLICY NUMBER[:\s]*([A-Z0-9\-]+)"),
            "policyholder_name": find(r"INSURED NAME[:\s]*([A-Za-z ,]+)"),
            "date_of_loss": find(r"DATE OF LOSS[:\s]*([\d/]+)"),
            "time_of_loss": find(r"TIME[:\s]*([\d: ]+(?:AM|PM)?)"),
            "location_of_loss": find(r"LOCATION OF LOSS[:\s]*([^\n]+)"),
            "vehicle_year": find(r"YEAR[:\s]*(\d{4})"),
            "vehicle_make": find(r"MAKE[:\s]*([A-Za-z]+)"),
            "vehicle_model": find(r"MODEL[:\s]*([A-Za-z0-9 ]+)"),
            "vin": find(r"VIN[:\s]*([A-Z0-9]{17})"),
            "estimated_damage": None,
            "description_of_accident": find(
                r"DESCRIPTION OF ACCIDENT[:\s]*([\s\S]*?)(?:\n\n|ESTIMATED|POLICE|$)"
            ),
        }

        # Estimated damage (numeric)
        damage = find(r"ESTIMATED DAMAGE[:\s]*\$?([\d,]+)")
        if damage:
            fields["estimated_damage"] = float(damage.replace(",", ""))

        return fields

    # --------------------------------------------------
    # NORMALIZATION (NO BOOLS!)
    # --------------------------------------------------
    def normalize_fields(self, fields: dict) -> dict:
        normalized = {}
        for k, v in fields.items():
            if isinstance(v, str):
                normalized[k] = v.strip()
            else:
                normalized[k] = v
        return normalized

    # --------------------------------------------------
    # MISSING FIELD CHECK
    # --------------------------------------------------
    def missing_fields(self, fields: dict) -> list:
        required = [
            "policy_number",
            "policyholder_name",
            "date_of_loss",
            "location_of_loss",
            "description_of_accident",
            "estimated_damage",
        ]
        return [f for f in required if not fields.get(f)]

    # --------------------------------------------------
    # CLAIM ROUTING
    # --------------------------------------------------
    def route_claim(self, fields: dict, missing: list):
        if missing:
            return "Manual Review", f"Missing mandatory fields: {', '.join(missing)}"

        description = (fields.get("description_of_accident") or "").lower()

        if "injury" in description:
            return "Specialist Queue", "Injury-related claim detected"

        if fields.get("estimated_damage", 0) < 25000:
            return "Fast-track", "Low damage amount"

        return "Standard Processing", "Standard auto claim"

    # --------------------------------------------------
    # MAIN PIPELINE
    # --------------------------------------------------
    def process(self) -> dict:
        text = self.extract_text_from_pdf()
        raw_fields = self.extract_fields(text)
        normalized = self.normalize_fields(raw_fields)
        missing = self.missing_fields(normalized)
        route, reasoning = self.route_claim(normalized, missing)

        return {
            "extractedFields": normalized,
            "missingFields": missing,
            "recommendedRoute": route,
            "reasoning": reasoning,
        }


# ======================================================
# ENTRY POINT (BUG-FREE)
# ======================================================
def main():
    BASE_DIR = Path(__file__).parent
    pdf_file = BASE_DIR / "sample-claim.pdf"

    if not pdf_file.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_file}")

    output_dir = BASE_DIR / "output"
    output_dir.mkdir(exist_ok=True)

    agent = AcordClaimsAgent(pdf_file)

    print("=" * 60)
    print("ACORD INSURANCE CLAIMS PROCESSING AGENT")
    print("=" * 60)

    result = agent.process()  # ✅ ALWAYS CREATED

    output_file = output_dir / "final_claim_result.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print("✅ Processing complete")
    print("📁 Output saved to:", output_file.resolve())

    print("\nRESULT:")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
