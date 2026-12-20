from pydantic import BaseModel
from pydantic import ConfigDict
from typing import Literal

# Опишем структуру ответа сервиса
class InfoResponse(BaseModel):
    name: str
    description: str
    model: str

# Опишем признаки, которые принимает модель
class PredictionRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False
    )
    proto: str
    service: str
    state: str

    dur: float
    spkts: float
    dpkts: float
    sbytes: float
    dbytes: float
    rate: float
    sload: float
    dload: float
    sloss: float
    dloss: float
    sinpkt: float
    dinpkt: float
    sjit: float
    djit: float
    swin: float
    stcpb: float
    dtcpb: float
    dwin: float
    tcprtt: float
    synack: float
    ackdat: float
    smean: float
    dmean: float
    trans_depth: float
    response_body_len: float
    ct_src_dport_ltm: float
    ct_dst_sport_ltm: float
    is_ftp_login: float
    ct_ftp_cmd: float
    ct_flw_http_mthd: float
    is_sm_ips_ports: float


# Опишем результат предсказания
class PredictionResponse(BaseModel):
    prediction: Literal[0, 1]
    traffic_type: str
    attack_probability: float
    threshold: float

# Опишем ответ при проверке готовности сервиса
class HealthResponse(BaseModel):
    status: str
