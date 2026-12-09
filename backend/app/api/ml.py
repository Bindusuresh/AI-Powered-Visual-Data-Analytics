from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any, Optional
from modules.machine_learning.engine import train, predict, load, STORE, CONFIG
router=APIRouter(prefix='/api/ml',tags=['Machine Learning'])
class TrainRequest(BaseModel):
    task: str
    records: Optional[list[dict[str,Any]]]=None
    target: Optional[str]=None
    features: Optional[list[str]]=None
    date_column: Optional[str]=None
class PredictRequest(BaseModel):
    model_id: str
    records: Optional[list[dict[str,Any]]]=None
    horizon: int=4
@router.get('/tasks')
def tasks(): return CONFIG
@router.post('/train')
def fit(req: TrainRequest):
    try: return train(**req.dict())
    except (ValueError,KeyError,TypeError,FileNotFoundError) as e: raise HTTPException(400,str(e))
@router.post('/predict')
def inference(req: PredictRequest):
    try: return predict(**req.dict())
    except (ValueError,KeyError,TypeError,FileNotFoundError) as e: raise HTTPException(400,str(e))
@router.get('/models')
def models(): return [load(p.stem)['report'] for p in STORE.glob('*.joblib')]
@router.get('/evaluate/{model_id}')
def evaluate(model_id: str):
    try: return load(model_id)['report']
    except (ValueError,FileNotFoundError) as e: raise HTTPException(404,str(e))
