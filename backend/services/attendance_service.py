import geocoder
import logging
from datetime import datetime

class AttendanceService:
    def __init__(self):
        pass

    def mark_attendance(self, user_id):
        """
        Records attendance based on current IP location.
        """
        g = geocoder.ip('me')
        location = g.latlng
        city = g.city
        
        logging.info(f"Marking attendance for {user_id} at {city} {location}")
        
        record = {
            "user_id": user_id,
            "timestamp": datetime.utcnow(),
            "location": location,
            "city": city,
            "method": "IP_GEO"
        }
        
        # TODO: Save to MongoDB 'attendance' collection
        # db.attendance.insert_one(record)
        
        return record

attendance_service = AttendanceService()
