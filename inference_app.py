import modal
import os
import pandas as pd
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

# Define Environment: Ensure locked versions and include pyarrow
image = modal.Image.debian_slim().pip_install(
    "fastapi", 
    "hopsworks==4.2.10", 
    "pyarrow==14.0.1",
    "xgboost", 
    "joblib", 
    "pandas", 
    "pytz"
)

app = modal.App("berlin-bike-v2-inference", image=image)

web_app = FastAPI()
web_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@web_app.get("/", response_class=HTMLResponse)
def read_root():
    return "<h1>Berlin Bike Inference Server (V2) is Running</h1><p>Data at: <a href='/map-data'>/map-data</a></p>"

@app.cls(secrets=[modal.Secret.from_name("hopsworks-api-key")])
class InferenceService:
    _project = None
    _fs = None
    _model = None
    _fv = None

    def _initialize(self):
        import hopsworks
        import joblib
        
        if InferenceService._project is None:
            print("Initializing Hopsworks connection...")
            InferenceService._project = hopsworks.login()
            InferenceService._fs = InferenceService._project.get_feature_store()
            
            # Use the latest generated version 2, because version 1 is corrupted
            fv_name = "berlin_bike_status_view"
            fv_version = 2 
            
            try:
                InferenceService._fv = InferenceService._fs.get_feature_view(fv_name, fv_version)
            except Exception as e:
                print(f"Failed to get Feature View, trying to downgrade or rebuild: {e}")
                fg = InferenceService._fs.get_feature_group("berlin_bike_status", version=1)
                query = fg.select_all()
                InferenceService._fv = InferenceService._fs.create_feature_view(
                    name=fv_name, query=query, labels=[]
                )
            
            # Load model
            ms = InferenceService._project.get_model_registry()
            model_obj = ms.get_model("berlin_bike_xgboost_model", version=2)
            model_dir = model_obj.download()
            InferenceService._model = joblib.load(os.path.join(model_dir, "model.pkl"))
            
            print("Service initialization successful.")

    @modal.method()
    def get_ui_predictions(self):
        self._initialize()
        
        # 1. Get station list
        fg = InferenceService._fs.get_feature_group("berlin_bike_status", version=1)
        meta_df = fg.select(["id", "latitude", "longitude"]).show(1000) 
        station_ids = meta_df['id'].unique().tolist()

        # 2. Initialize and get online features
        InferenceService._fv.init_serving()
        entry_list = [{"id": s_id} for s_id in station_ids]
        online_features = InferenceService._fv.get_feature_vectors(entry=entry_list)
        
        # 3. Manually specify column names (according to the Feature View's feature order)
        df = pd.DataFrame(online_features, columns=['id', 'free_bikes', 'empty_slots', 'latitude', 'longitude'])
        
        # 4. Construct dynamic time features
        now = datetime.now(timezone.utc)
        df['hour'] = now.hour
        df['day_of_week'] = now.weekday()

        # 5. Execute prediction (feature order must match training)
        features_v2 = ['hour', 'day_of_week', 'free_bikes', 'empty_slots']
        X = df[features_v2]
        preds = InferenceService._model.predict(X)
        
        df['prediction'] = preds

        # 6. Format return
        results = []
        for _, row in df.iterrows():
            results.append({
                "id": row['id'],
                "lat": row['latitude'],
                "lon": row['longitude'],
                "prediction": int(row['prediction'])
            })
        return results

@web_app.get("/map-data")
def map_data():
    return InferenceService().get_ui_predictions.remote()

@app.function()
@modal.asgi_app()
def fastapi_app():
    return web_app