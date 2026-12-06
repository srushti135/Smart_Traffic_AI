from database.db_manager import session_scope
from database.models import Analysis
from modules.nlp_assistant import TrafficAssistant


def test_assistant_uses_database_values():
    with session_scope() as session:
        session.query(Analysis).delete()
        session.add(Analysis(filename="test.mp4", media_type="video", total_vehicles=21,
                             car_count=12, bus_count=3, truck_count=4, motorcycle_count=2,
                             density="Heavy", peak_vehicles=14))
        session.commit()
        answer = TrafficAssistant(session).answer("How many vehicles were detected?")
        assert "21" in answer
        assert "12 cars" in answer
