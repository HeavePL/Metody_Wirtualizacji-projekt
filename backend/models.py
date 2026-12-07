from pydantic import BaseModel

class WorkLog(BaseModel):
    first_name: str
    last_name: str
    date: str
    start_hour: str
    end_hour: str
    description: str = ""

    def total_minutes(self):
        start_hour, start_minute = map(int, self.start_hour.split(":"))
        end_hour, end_minute = map(int, self.end_hour.split(":"))
        total_minutes = end_hour * 60 + end_minute - start_hour * 60 - start_minute
        return total_minutes