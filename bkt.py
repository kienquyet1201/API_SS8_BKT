from fastapi import FastAPI, HTTPException, Request, status
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Any

app = FastAPI(title="Flight Manager API")

flights_db = [
    {"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled"},
    {"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled"}
]

current_id = 2

class UnifiedResponse(BaseModel):
    statusCode: int
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None
    path: str

class FlightCreateInput(BaseModel):
    flight_number: str = Field(..., min_length=5, max_length=10)
    destination: str = Field(...)
    available_seats: int = Field(..., ge=1)

    @field_validator('flight_number', 'destination')
    @classmethod
    def check_not_empty(cls, v: str) -> str:
        if not v or v.strip() == "":
            raise ValueError("Trường này không được để trống hoặc chỉ chứa khoảng trắng.")
        return v.strip()
@app.get("/flights", response_model=UnifiedResponse)
async def get_flights(request: Request, status: Optional[str] = None):
    filtered_flights = flights_db
    
    if status:
        filtered_flights = [f for f in flights_db if f["status"].lower() == status.lower()]

    return UnifiedResponse(
        statusCode=200,
        message="Lấy danh sách chuyến bay thành công!",
        data=filtered_flights,
        error=None,
        path=str(request.url.path)
    )

@app.post("/flights", response_model=UnifiedResponse, status_code=201)
async def create_flight(request: Request, flight_data: FlightCreateInput):
    global current_id
    
    for flight in flights_db:
        if flight["flight_number"].upper() == flight_data.flight_number.upper():
            return UnifiedResponse(
                statusCode=400,
                message="Lỗi: Số hiệu chuyến bay này đã tồn tại trên hệ thống điều hành!",
                data=None,
                error="ERR-AIR-01: Flight number conflict in current active schedule database.",
                path=str(request.url.path)
            )
            
    current_id += 1
    new_flight = {
        "id": current_id,
        "flight_number": flight_data.flight_number,
        "destination": flight_data.destination,
        "available_seats": flight_data.available_seats,
        "status": "scheduled"
    }
    
    flights_db.append(new_flight)
    
    return UnifiedResponse(
        statusCode=201,
        message="Khởi tạo chuyến bay mới thành công!",
        data=new_flight,
        error=None,
        path=str(request.url.path)
    )

@app.delete("/flights/{flight_id}", response_model=UnifiedResponse)
async def delete_flight(request: Request, flight_id: int):
    target_flight = None
    
    for flight in flights_db:
        if flight["id"] == flight_id:
            target_flight = flight
            break
            
    if target_flight is None:
        return UnifiedResponse(
            statusCode=404,
            message="Lỗi: Không tìm thấy mã chuyến bay yêu cầu để hủy!",
            data=None,
            error="ERR-AIR-02: Target flight ID is missing from system scope.",
            path=str(request.url.path)
        )
        
    flights_db.remove(target_flight)
    
    return UnifiedResponse(
        statusCode=200,
        message="Hủy chuyến bay thành công!",
        data=None,
        error=None,
        path=str(request.url.path)
    )
