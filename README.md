# ID2223_Project
# Berlin Micro-mobility Rebalancing Map

## 0. Project Information
- **Project Name**: Berlin Micro-mobility Rebalancing Map
- **Group Members**: 
    - Xintong Mao ([xintongm@kth.se](mailto:xintongm@kth.se))
    - Chenyang Shi ([chesh@kth.se](mailto:chesh@kth.se))
- **Course**: ID2223 - Scalable Machine Learning

---

## 1. Dynamic Data Sources
To ensure the system is scalable and real-time, this project strictly avoids static datasets and instead utilizes **Live Streaming Data**:
- **GBFS (General Bikeshare Feed Specification)**: Periodic ingestion of real-time station status, including `num_bikes_available` and `num_docks_available` from Berlin's mobility providers.
- **OpenWeatherMap API**: Real-time meteorological data integration (temperature, rain, and wind) used as high-impact features for bike-sharing demand.
- **Serverless Ingestion**: A **Modal** serverless function acts as the feature pipeline, periodically fetching data and pushing it to the **Hopsworks Feature Store**.

---

## 2. The Prediction Problem
We address the **Supply-Demand Imbalance** (Tidal Effect) in Berlin's shared transportation network.

- **Core Goal**: Forecast station **Scarcity** 30–60 minutes in advance.
- **Technical Definition**: A classification/regression task where the target is to predict if `num_bikes_available < 1` for a specific station.
- **Business Value**: Allows operators to perform proactive rebalancing and provides users with a reliable "early warning" to find alternative stations before a dock becomes empty.

---

## 3. Technology Overview
The project implements a modern, modular ML-system architecture:
- **Hopsworks**: Serves as the backbone for the project, providing:
    - **Feature Store**: For managing historical and online feature groups.
    - **Model Registry**: For versioning and tracking model metadata.
- **XGBoost**: The primary machine learning algorithm used for its efficiency in handling tabular time-series data.
- **Modal**: A serverless computing platform used to host the Feature Pipeline and Inference Pipeline.
- **GitHub Actions**: Used for CI/CD and automated triggering of the inference logic.



---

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



---

## 5. Getting Started

### Prerequisites
Install the required Python environment:
```bash
pip install hopsworks pandas xgboost scikit-learn joblib
