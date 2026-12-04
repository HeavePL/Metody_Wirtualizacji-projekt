from pydantic import BaseModel

class WorkLog(BaseModel):
    first_name: str
    last_name: str
    date: str
    start_hour: str
    end_hour: str
    description: str = ""