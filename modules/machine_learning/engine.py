from pathlib import Path
from uuid import uuid4
import time
import numpy as np
import pandas as pd
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.cluster import KMeans
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, accuracy_score, precision_recall_fscore_support, silhouette_score
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'datasets' / 'milestone3'
STORE = ROOT / 'models' / 'saved_models'
CONFIG = {
 'regression': ('supply_chain_shipments.csv','delay_days',['supplier','carrier','transport_mode','origin','destination','product_category','quantity','weight_kg','distance_km','planned_lead_time_days']),
 'classification': ('finance_transactions.csv','is_flagged',['hour','department','transaction_type','category','amount','budget','payment_mode']),
 'clustering': ('retail_sales.csv',None,['sales','profit','quantity','discount']),
 'forecasting': ('inventory_stock.csv','units_sold',['week_start'])}

FALLBACK_CONFIG = {
 'regression': ('datasets/supply_chain/supply_chain_shipments.csv','Delivery_Days',['Region','Carrier','Transport_Mode','Distance_KM','Quantity','Unit_Cost','Freight_Cost']),
 'classification': ('datasets/finance/financial_transactions.csv','Fraud_Flag',['Transaction_Type','Category','Amount_INR','Payment_Method','Region','Merchant_Risk_Score']),
 'clustering': ('datasets/retail/sample_sales.csv',None,['Sales','Quantity']),
 'forecasting': ('datasets/inventory/inventory_management.csv','Units_Sold',['Date'])}

def default_config(task):
    """Default dataset, target and features for a task.

    datasets/milestone3/ is the original layout. datasets/ is git-ignored apart
    from the four domain folders, so when that folder is absent the committed
    domain dataset for the task is used instead.
    """
    if task not in CONFIG: raise ValueError('Unknown task')
    filename, target, features = CONFIG[task]
    path = DATA / filename
    if path.exists(): return pd.read_csv(path), target, features
    alt = FALLBACK_CONFIG.get(task)
    if not alt: raise FileNotFoundError(f'No default dataset for {task}')
    relative, target, features = alt
    alt_path = ROOT / relative
    if not alt_path.exists(): raise FileNotFoundError(f'No default dataset for {task}: {alt_path}')
    return pd.read_csv(alt_path), target, features

def prep(x):
    nums=x.select_dtypes(include='number').columns.tolist(); cats=[c for c in x if c not in nums]
    return ColumnTransformer([('numeric',Pipeline([('impute',SimpleImputer(strategy='median')),('scale',StandardScaler())]),nums),('categorical',Pipeline([('impute',SimpleImputer(strategy='most_frequent')),('encode',OneHotEncoder(handle_unknown='ignore'))]),cats)])

def errors(y,p):
    return {'mae':float(mean_absolute_error(y,p)), 'mse':float(mean_squared_error(y,p)), 'rmse':float(np.sqrt(mean_squared_error(y,p)))}

def train(task, records=None, target=None, features=None, date_column=None):
    if task not in CONFIG: raise ValueError('Unknown task')
    if records is None: d, default_target, default_features=default_config(task)
    else:
        _, default_target, default_features=CONFIG[task]; d=pd.DataFrame(records)
    d=d.drop_duplicates()
    target=target or default_target; features=features or default_features
    if task!='forecasting' and (not features or target in features or len(set(features))!=len(features)): raise ValueError('Select distinct features excluding target')
    results=[]; candidates=[]; model_id=uuid4().hex
    if task in ('regression','classification'):
        d=d.dropna(subset=[target]); x=d[features]; y=d[target]
        if task=='regression':
            y=pd.to_numeric(y,errors='raise'); algorithms=[LinearRegression(),RandomForestRegressor(n_estimators=80,random_state=42,n_jobs=-1)]
        else: algorithms=[LogisticRegression(max_iter=1000,class_weight='balanced'),RandomForestClassifier(n_estimators=80,class_weight='balanced',random_state=42,n_jobs=-1)]
        a,b,c,e=train_test_split(x,y,test_size=.2,random_state=42,stratify=y if task=='classification' else None)
        for alg in algorithms:
            pipe=Pipeline([('preprocess',prep(a)),('model',alg)]); pipe.fit(a,c); start=time.perf_counter(); p=pipe.predict(b); elapsed=time.perf_counter()-start
            if task=='regression': m=errors(e,p); m['r2']=float(r2_score(e,p)); score=-m['rmse']
            else:
                pr,re,f,_=precision_recall_fscore_support(e,p,average='macro',zero_division=0); m={'accuracy':float(accuracy_score(e,p)),'precision_macro':float(pr),'recall_macro':float(re),'f1_macro':float(f)}; score=float(f)
            results.append({'algorithm':type(alg).__name__,'metrics':m,'prediction_seconds':elapsed}); candidates.append((score,pipe,type(alg).__name__))
        train_rows,test_rows=len(a),len(b)
    elif task=='clustering':
        x=d[features].apply(pd.to_numeric,errors='raise'); a,b=train_test_split(x,test_size=.2,random_state=42)
        for k in range(2,min(6,len(a)-1,len(b)-1)+1):
            pipe=Pipeline([('preprocess',prep(a)),('model',KMeans(n_clusters=k,n_init=10,random_state=42))]); pipe.fit(a); start=time.perf_counter(); labels=pipe.predict(b); elapsed=time.perf_counter()-start
            if not 1<len(set(labels))<len(b): continue
            s=float(silhouette_score(pipe.named_steps['preprocess'].transform(b),labels)); name=f'KMeans-{k}'; results.append({'algorithm':name,'metrics':{'silhouette':s,'inertia_train':float(pipe.named_steps['model'].inertia_)},'prediction_seconds':elapsed}); candidates.append((s,pipe,name))
        train_rows,test_rows=len(a),len(b)
    else:
        date_column=date_column or features[0]; d[date_column]=pd.to_datetime(d[date_column],errors='raise'); d[target]=pd.to_numeric(d[target],errors='raise'); series=d.groupby(date_column)[target].sum(min_count=1).sort_index().dropna(); values=series.to_numpy(dtype=float); cut=int(len(values)*.8)
        if cut<4 or len(values)-cut<2: raise ValueError('Need more historical periods')
        for window in (1,4):
            start=time.perf_counter(); p=[float(np.mean(values[i-window:i])) for i in range(cut,len(values))]; elapsed=time.perf_counter()-start; m=errors(values[cut:],p); mask=values[cut:]!=0; m['mape']=float(np.mean(np.abs((values[cut:][mask]-np.array(p)[mask])/values[cut:][mask]))*100) if mask.any() else None
            name='Naive' if window==1 else 'MovingAverage-4'; results.append({'algorithm':name,'metrics':m,'prediction_seconds':elapsed}); candidates.append((-m['rmse'],{'window':window,'history':values.tolist(),'last_date':str(series.index[-1].date()),'frequency':pd.infer_freq(series.index)},name))
        train_rows,test_rows=cut,len(values)-cut
    if not candidates: raise ValueError('No valid model could be fitted')
    _,model,name=max(candidates,key=lambda item:item[0]); report={'model_id':model_id,'task':task,'best_model':name,'features':features,'target':target,'train_rows':train_rows,'test_rows':test_rows,'comparison':results}; STORE.mkdir(parents=True,exist_ok=True); joblib.dump({'model':model,'report':report},STORE/f'{model_id}.joblib'); return report

def load(model_id):
    if len(model_id)!=32 or any(c not in '0123456789abcdef' for c in model_id): raise ValueError('Invalid model ID')
    return joblib.load(STORE/f'{model_id}.joblib')

def predict(model_id, records=None, horizon=4):
    obj=load(model_id); model=obj['model']; report=obj['report']
    if report['task']=='forecasting':
        if not 1<=horizon<=52: raise ValueError('Horizon must be 1–52')
        history=model['history'].copy(); out=[]
        for _ in range(horizon):
            value=float(np.mean(history[-model['window']:])); history.append(value); out.append(value)
        return {'predictions':out,'last_date':model['last_date'],'frequency':model['frequency']}
    if not records: raise ValueError('Provide prediction records')
    return {'predictions':model.predict(pd.DataFrame(records)[report['features']]).tolist()}
