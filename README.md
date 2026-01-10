# ID2223_Project
# Berlin Micro-mobility Rebalancing Map

## 0. Project Information
- **Project Name**: Berlin Micro-mobility Rebalancing Map
- **Group Members**: 
    - Xintong Mao ([xintongm@kth.se](mailto:xintongm@kth.se))
    - Chenyang Shi ([chesh@kth.se](mailto:chesh@kth.se))
- **Course**: ID2223 - Scalable Machine Learning


## 1. Dynamic Data Sources
To ensure the system is scalable and real-time, this project strictly avoids static datasets and instead utilizes **Live Streaming Data**:
- **GBFS (General Bikeshare Feed Specification)**: Periodic ingestion of real-time station status, including `num_bikes_available` and `num_docks_available` from Berlin's mobility providers.
- **OpenWeatherMap API**: Real-time meteorological data integration (temperature, rain, and wind) used as high-impact features for bike-sharing demand.
- **Serverless Ingestion**: A **Modal** serverless function acts as the feature pipeline, periodically fetching data and pushing it to the **Hopsworks Feature Store**.


## 2. The Prediction Problem
We address the **Supply-Demand Imbalance** (Tidal Effect) in Berlin's shared transportation network.

- **Core Goal**: Forecast station **Scarcity** 60 minutes in advance.
- **Technical Definition**: A classification/regression task where the target is to predict if `num_bikes_available < 1` for a specific station.
- **Business Value**: Allows operators to perform proactive rebalancing and provides users with a reliable "early warning" to find alternative stations before a dock becomes empty.


## 3. Technology Overview
The project implements a modern, modular ML-system architecture:
- **Hopsworks**: Serves as the backbone for the project, providing:
    - **Feature Store**: For managing historical and online feature groups.
    - **Model Registry**: For versioning and tracking model metadata.
- **XGBoost**: The primary machine learning algorithm used for its efficiency in handling tabular time-series data.
- **Modal**: A serverless computing platform used to host the Feature Pipeline and Inference Pipeline.
- **GitHub Actions**: Used for CI/CD and automated triggering of the inference logic.




## 4. Technical Workflow & Implementation
1.  **Feature Pipeline**: 
    - Cleans raw GBFS data and merges it with weather features.
    - Syncs processed data into Hopsworks Feature Groups.
2.  **Training Pipeline**: 
    - Retrieves training data via Hopsworks Training Dataset API.
    - Trains an **XGBoost** model with optimized hyperparameters.
    - Registers the model as **V3** in the Model Registry with performance metrics (Acc/F1: 0.97).
3.  **Inference Pipeline**: 
    - Loads the registered V3 model.
    - Generates predictions for the next hour.
    - **Storage Breakthrough**: Uses a dedicated logic via the Hopsworks **Dataset API** to bypass environment-specific write limits, ensuring `predictions.csv` is saved to the `/Resources` folder.




## 5. Getting Started

### Prerequisites
Install the required Python environment:
```bash
pip install hopsworks pandas xgboost scikit-learn joblib

# Berlin Micro-mobility Rebalancing Map

## 0. Project Information
- **Project Name**: Berlin Micro-mobility Rebalancing Map
- **Group Members**: 
    - Xintong Mao ([xintongm@kth.se](mailto:xintongm@kth.se))
    - Chenyang Shi ([chesh@kth.se](mailto:chesh@kth.se))
- **Course**: ID2223 - Scalable Machine Learning


## 1. Dynamic Data Sources
To ensure the system is scalable and real-time, this project strictly avoids static datasets and instead utilizes **Live Streaming Data**:
- **GBFS (General Bikeshare Feed Specification)**: Periodic ingestion of real-time station status, including `num_bikes_available` and `num_docks_available` from Berlin's mobility providers.
- **OpenWeatherMap API**: Real-time meteorological data integration (temperature, rain, and wind) used as high-impact features for bike-sharing demand.
- **Serverless Ingestion**: A **Modal** serverless function acts as the feature pipeline, periodically fetching data and pushing it to the **Hopsworks Feature Store**.


## 2. The Prediction Problem
We address the **Supply-Demand Imbalance** (Tidal Effect) in Berlin's shared transportation network.

- **Core Goal**: Forecast station **Scarcity** 60 minutes in advance.
- **Technical Definition**: A classification/regression task where the target is to predict if `num_bikes_available < 1` for a specific station.
- **Business Value**: Allows operators to perform proactive rebalancing and provides users with a reliable "early warning" to find alternative stations before a dock becomes empty.


The project implements a modern, modular ML-system architecture:
- **Hopsworks**: Serves as the backbone for the project, providing:
    - **Feature Store**: For managing historical and online feature groups.
    - **Model Registry**: For versioning and tracking model metadata.
- **XGBoost**: The primary machine learning algorithm used for its efficiency in handling tabular time-series data.
- **Modal**: A serverless computing platform used to host the Feature Pipeline and Inference Pipeline.
- **FastAPI**: RESTful web framework for the inference API endpoint
- **Leaflet.js**: Interactive mapping library for geospatial visualization
- **GitHub Actions**: Used for CI/CD and automated triggering of the inference logic.

## 3. Interactive Real-Time Prediction Map (UI)

We developed a production-ready web interface (`berlin_bike_map.html`) that visualizes 60-minute bike availability predictions for all Berlin stations in real-time.

**Key UI Features:**

- **Technology Stack**: Built using **Leaflet.js** for high-performance mapping, styled with **CartoDB Dark Matter** tiles for a modern, high-contrast geospatial experience.
- **Geospatial Visualization**: Over 500+ Berlin bike stations are plotted as interactive markers, providing a city-wide overview of micro-mobility health.
- **Color-Coded Predictive Logic**:
  - 🟢 **Green Markers**: Indicate that bikes are predicted to be available in 60 minutes.
  - 🔴 **Red Markers**: Signal that the station is likely to become scarce (empty) within the hour.


- **Real-Time Analytics Dashboard**: A side panel displays live statistics, including:
  - **Total Stations**: The current number of active stations in the network.
  - **Available vs. Scarce**: A breakdown of predicted station states.
  - **Scarcity Rate**: A percentage reflecting the overall system-wide demand pressure.


- **Interactivity & Reliability**:
  - **Detailed Tooltips**: Clicking any marker reveals specific station coordinates, IDs, and the precise 60-minute forecast.
  - **Auto-Refresh System**: The dashboard automatically fetches new predictions every 5 minutes and includes a manual "Refresh" button with a live status indicator.
## 4. Inference Pipeline & Web Application

The inference layer (`inference_app.py`) is a serverless application that bridges the Machine Learning model with the live user interface.

**Technical Implementation:**

- **Serverless Infrastructure**: Hosted on **Modal**, utilizing a custom Debian image pre-configured with `xgboost`, `hopsworks`, and `fastapi`.
- **FastAPI REST Server**: Exposes a `/map-data` endpoint that triggers the inference logic and returns JSON results to the frontend, with full CORS support for cross-origin requests.
- **Dynamic Feature Retrieval**:
  - Initializes a connection to the **Hopsworks Feature Store** to fetch online features (e.g., `free_bikes`, `empty_slots`) from the latest **Feature View (V2)**.
  - Retrieves live station metadata (latitude and longitude) directly from the `berlin_bike_status` feature group.
- **Just-In-Time Feature Engineering**:
  - Computes dynamic time-based features (UTC `hour` and `day_of_week`) at the exact moment of the API request to ensure prediction accuracy.


- **Model Execution**:
  - Loads the **XGBoost (V3)** model from the **Hopsworks Model Registry**.
  - Performs batch inference for all Berlin stations based on real-time features and time-series variables.


- **Storage Breakthrough**: Uses a dedicated logic via the **Hopsworks Dataset API** to bypass environment-specific write limits, ensuring that the final `predictions.csv` is securely archived in the project's `/Resources` folder.

## 5. Technical Workflow & Implementation
1.  **Feature Pipeline**: 
- Multi-Source Data Ingestion:
  - GBFS Live Stream: A serverless Modal function periodically fetches real-time station status, including `num_bikes_available` and `num_docks_available` from Berlin's mobility providers.

  - Weather Integration: Real-time meteorological data (temperature, rain, and wind) is integrated via the OpenWeatherMap API to serve as high-impact features for demand forecasting.
- Hopsworks Feature Store:
  - Processed data is synced into a Feature Group  `berlin_bike_status`.

  - Feature View `berlin_bike_status_view` is established to provide a unified interface for both historical training data and real-time online features.
2.  **Training Pipeline**: 
- Model Selection & Optimization:

  - The system utilizes an **XGBoost** classifier, chosen for its superior efficiency in handling tabular time-series data.

  - Feature Engineering: The model is trained on a combination of real-time station metrics and derived temporal features like `hour` and `day_of_week`.

- Model Registry:

  - The trained model is registered as V3 in the Hopsworks Model Registry.

  - Performance Metrics: The V3 model achieves high predictive accuracy, with an Accuracy/F1 score of 0.97.
  
3.  **Inference Pipeline**: 
- Serverless Inference Service
  - The inference logic is hosted on Modal, exposing a FastAPI REST endpoint ( `/map-data`) for the frontend.
- Dynamic Prediction Logic:
  - Online Feature Retrieval: Upon request, the service fetches the latest feature vectors from the Hopsworks Online Store via the Feature View.
  - Just-In-Time Engineering: The system dynamically calculates UTC-based `hour` and `day_of_week` at the moment of inference to capture peak-hour and holiday effects.
  - Batch Forecasting: The model generates 60-minute "Scarcity" predictions for all 500+ stations simultaneously.
- Data Persistence:
  - To overcome serverless environment write limits, the system uses the Hopsworks Dataset API to archive each round of predictions as `predictions.csv` in the project's `/Resources` directory.
- Automation & CI/CD
  - Orchestration: GitHub Actions handles CI/CD and automated triggering of the inference logic to ensure the model and API stay synchronized.

  - Real-Time Synchronization: The UI automatically polls the `/map-data` endpoint every 5 minutes to refresh the map with the latest predictive insights.
    

Here is the comprehensive English version of the **Getting Started** section for your `README.md`:

---

## 6. Getting Started

### Prerequisites

Before you begin, ensure you have **Python 3.9+** installed and active accounts on the following platforms:

* **Hopsworks**: To manage the Feature Store and Model Registry.
* **Modal**: To deploy serverless inference services and scheduled jobs.
* **OpenWeatherMap**: To retrieve real-time meteorological features.

### Installation

Clone the repository and install the required Python dependencies:

```bash
pip install hopsworks modal pandas xgboost scikit-learn joblib pytz pyarrow

```

*(Note: `pyarrow` is required for Hopsworks compatibility with Modal's environment).*

### Secrets Configuration

This project uses Modal’s security mechanism to manage sensitive credentials. Create a Secret named `hopsworks-api-key` in your Modal dashboard with the following key:

* `HOPSWORKS_API_KEY`: Your personal Hopsworks API token.

*If you are running the feature pipeline locally, ensure your OpenWeatherMap API key is also configured as an environment variable.*

### Running the Pipelines

#### 1. Feature Pipeline

Run the feature pipeline to fetch live GBFS and weather data and push it to the Hopsworks Feature Store:

```bash
modal run feature_pipeline.py

```

#### 2. Training Pipeline

Extract features from Hopsworks and train the XGBoost model (registered as V3):

```bash
python training_pipeline.py

```

#### 3. Inference App Deployment

Deploy the FastAPI-based inference backend to the Modal cloud:

```bash
modal deploy inference_app.py

```

Once deployed, Modal will provide a base URL (e.g., `https://<your-username>--berlin-bike-v2-inference-fastapi-app.modal.run`).

### Launching the UI

1. Open `berlin_bike_map.html` and locate the `API_URL` constant.
2. Update the URL to match your deployed Modal endpoint (specifically the `/map-data` path).
3. Open `berlin_bike_map.html` in any modern web browser to view the real-time Berlin bike availability forecast.

### Project Structure

* `feature_pipeline.py`: Handles data ingestion and feature group synchronization.
* `training_pipeline.py`: Manages model training and V3 registration in the registry.
* `inference_app.py`: The FastAPI backend implementing real-time feature retrieval and prediction.
* `berlin_bike_map.html`: The Leaflet.js frontend for geospatial visualization.