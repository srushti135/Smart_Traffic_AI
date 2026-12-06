from sqlalchemy import func

from database.models import Analysis, Incident


class TrafficAssistant:
    def __init__(self, session):
        self.session = session

    def answer(self, question: str) -> str:
        text = question.lower()
        analyses = self.session.query(Analysis).order_by(Analysis.created_at.desc()).all()
        if not analyses:
            return "There are no stored analyses yet. Upload and process media to create traffic records."

        latest = analyses[0]
        if any(word in text for word in ("summary", "conditions", "overview")):
            return (
                f"Latest analysis: {latest.filename} contains {latest.total_vehicles} vehicle detections "
                f"with a peak of {latest.peak_vehicles} vehicles. Traffic is classified as "
                f"{latest.density}. Potential incidents stored: "
                f"{self.session.query(Incident).filter_by(analysis_id=latest.id).count()}."
            )
        if "vehicle" in text or "detected" in text:
            return (
                f"In the latest stored analysis, {latest.total_vehicles} vehicles were detected: "
                f"{latest.car_count} cars, {latest.bus_count} buses, "
                f"{latest.truck_count} trucks, and {latest.motorcycle_count} motorcycles."
            )
        if "common" in text or "category" in text:
            categories = {
                "cars": latest.car_count,
                "buses": latest.bus_count,
                "trucks": latest.truck_count,
                "motorcycles": latest.motorcycle_count,
            }
            category = max(categories, key=categories.get)
            return f"The most common category in the latest record is {category} ({categories[category]} detections)."
        if "density" in text or "congestion" in text:
            return f"The latest stored traffic density is {latest.density}, with a peak of {latest.peak_vehicles} vehicles."
        if "incident" in text or "accident" in text:
            count = self.session.query(Incident).filter_by(analysis_id=latest.id).count()
            if count:
                return (
                    f"{count} potential incident record(s) are stored for {latest.filename}. "
                    "These require human review and are not automatically confirmed accidents."
                )
            return f"No potential incident records are stored for {latest.filename}."
        if "compare" in text or "previous" in text or "today" in text:
            if len(analyses) < 2:
                return "Only one analysis is stored, so a historical comparison is not yet available."
            previous = analyses[1]
            difference = latest.total_vehicles - previous.total_vehicles
            direction = "higher" if difference > 0 else "lower" if difference < 0 else "the same"
            return (
                f"The latest record has {abs(difference)} more or fewer detected vehicles than "
                f"{previous.filename}; comparison result: {latest.total_vehicles} versus "
                f"{previous.total_vehicles} ({direction})."
            )
        return (
            "I can answer questions about stored vehicle counts, density, incidents, "
            "vehicle categories, and comparisons. Please include a supported term."
        )
